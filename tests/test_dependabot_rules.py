"""Which dependency updates merge and ship without a human."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import dataclasses
import re
from pathlib import Path

import dependabot_rules as rules
import pytest

_WORKFLOWS = Path(__file__).parent.parent / ".github" / "workflows"
_FILES = ["uv.lock"]
_PYPROJECT = '[build-system]\nrequires = ["uv_build>=0.12.9,<0.13.0"]\n'


def _lock(**packages: str) -> str:
    return "".join(
        f'[[package]]\nname = "{name.replace("_", "-")}"\nversion = "{version}"\n'
        for name, version in packages.items()
    )


def _hold(old: str, new: str, **override) -> str | None:
    arguments = {
        "old_lock": old,
        "new_lock": new,
        "old_pyproject": _PYPROJECT,
        "new_pyproject": _PYPROJECT,
        "files": _FILES,
    } | override
    return rules.update_hold(**arguments)


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        ("4.2.1", "4.3.0", "minor"),
        ("4.2.1", "4.2.2", "patch"),
        ("3.32.5", "4.2.1", "major"),
        ("0.16.6", "0.17.0", "major"),
        ("0.16.6", "0.16.7", "patch"),
        ("9.2", "9.3", "minor"),
        ("1.0.0", "1.0.0rc1", None),
        ("4.3.0", "4.2.1", None),
    ],
)
def test_level(old, new, expected):
    assert rules.level(old, new) == expected


def test_a_minor_direct_and_patch_indirect_update_needs_nobody():
    assert _hold(
        _lock(ruff="1.2.0", six="1.0.0"), _lock(ruff="1.3.0", six="1.0.1")
    ) is (None)


@pytest.mark.parametrize(
    ("old", "new", "named"),
    [
        (_lock(filelock="3.32.5"), _lock(filelock="4.2.1"), "filelock"),
        (_lock(ruff="1.0.0"), _lock(ruff="1.0.0", newdep="1.0.0"), "newdep"),
        (_lock(ruff="1.0.0", gone="1.0.0"), _lock(ruff="1.0.0"), "gone"),
        (_lock(ruff="1.0.0"), _lock(ruff="1.0.0.post1"), "ruff"),
        (_lock(ruff="1.0.0"), _lock(ruff="1.0.0"), "uv.lock"),
    ],
    ids=["indirect major", "added", "removed", "unparsable", "nothing changed"],
)
def test_update_that_needs_a_human(old, new, named):
    reason = _hold(old, new)

    assert reason is not None and named in reason


def test_a_build_system_change_is_held():
    # `uv_build` is pinned outside uv.lock, so no lock comparison can see it.
    reason = _hold(
        _lock(ruff="1.0.0"),
        _lock(ruff="1.0.1"),
        new_pyproject=_PYPROJECT.replace("0.13.0", "0.14.0"),
        files=["pyproject.toml", "uv.lock"],
    )

    assert reason is not None and "build-system" in reason


def test_another_file_is_held():
    reason = _hold(
        _lock(ruff="1.0.0"),
        _lock(ruff="1.0.1"),
        files=["uv.lock", ".github/workflows/tests.yml"],
    )

    assert reason is not None and ".github/workflows/tests.yml" in reason


def test_is_shipped():
    hooks = [rules.Change("pyinstaller-hooks-contrib", "2026.1", "2026.2")]

    assert rules.is_shipped(hooks)
    assert not rules.is_shipped([rules.Change("ruff", "1.0.0", "1.0.1")])


def _checks(**overrides: str) -> list[tuple[str, str, str, str]]:
    return [
        (name, overrides.get(name, "SUCCESS"), "2026-01-01T00:00:00Z", "1")
        for name in rules.EXPECTED_CHECKS
    ]


def _pull_request(**override) -> rules.PullRequest:
    green = rules.PullRequest(
        author="app/dependabot",
        cross_repository=False,
        commit_authors=["dependabot[bot]"],
        checks=_checks(),
    )
    return dataclasses.replace(green, **override)


def test_a_green_dependabot_pull_request_needs_nobody():
    assert rules.pull_request_hold(_pull_request()) is None


@pytest.mark.parametrize(
    "override",
    [
        {"author": "someone"},
        {"cross_repository": True},
        {"commit_authors": ["dependabot[bot]", "someone"]},
        {"commit_authors": []},
        {"checks": []},
        {"checks": _checks(Lint="")},
        {"checks": _checks(Lint="SKIPPED")},
        {"checks": _checks(Lint="FAILURE")},
    ],
    ids=["author", "fork", "human commit", "no commits", "none", "pending", "skipped",
         "failed"],
)  # fmt: skip
def test_pull_request_that_needs_a_human(override):
    assert rules.pull_request_hold(_pull_request(**override)) is not None


@pytest.mark.parametrize("missing", rules.EXPECTED_CHECKS)
def test_each_expected_check_must_be_present(missing):
    checks = [check for check in _checks() if check[0] != missing]

    reason = rules.pull_request_hold(_pull_request(checks=checks))

    assert reason is not None and missing in reason


def test_a_rerun_replaces_the_earlier_result():
    older_failure = ("Lint", "FAILURE", "2025-12-31T00:00:00Z", "1")

    pr = _pull_request(checks=[older_failure, *_checks()])

    assert rules.pull_request_hold(pr) is None


def test_a_red_run_is_not_hidden_by_a_green_one():
    # `push` and `pull_request` each run every check on the same head.
    other_run = ("Lint", "FAILURE", "2025-12-31T00:00:00Z", "2")

    reason = rules.pull_request_hold(_pull_request(checks=[other_run, *_checks()]))

    assert reason is not None and "Lint" in reason


def test_expected_checks_match_the_workflows():
    # A renamed job would otherwise hold every update, silently and for good.
    workflows = "".join(
        path.read_text(encoding="utf-8") for path in _WORKFLOWS.glob("*.yml")
    )
    platforms = re.findall(r"platform: (\S+)", workflows)
    systems = [
        system
        for matrix in re.findall(r"os: \[(.*)\]", workflows)
        for system in matrix.split(", ")
    ]
    names = set(re.findall(r"^\s{4}name: (.+)$", workflows, re.MULTILINE))
    for name in list(names):
        names |= {name.replace("${{ matrix.platform }}", value) for value in platforms}
        names |= {name.replace("${{ matrix.os }}", value) for value in systems}

    assert set(rules.EXPECTED_CHECKS) <= names
