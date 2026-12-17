"""Tests for the top-level version option: every form, its exact output, and the
promise that it needs no command and touches no files."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import tomllib
from importlib.metadata import PackageNotFoundError
from pathlib import Path

import pytest
from helpers import _stored

from task_tracker import main
from task_tracker.infrastructure.storage import save

# The expected version comes from the one source, `pyproject.toml`, so the test
# never duplicates a version literal that could drift from it.
with (Path(__file__).parent.parent / "pyproject.toml").open("rb") as pyproject:
    DECLARED_VERSION: str = tomllib.load(pyproject)["project"]["version"]


@pytest.mark.parametrize("option", ["--version", "-V", "-v"])
def test_version_option_needs_no_command_and_touches_no_files(
    option: str, project: Path, capsys: pytest.CaptureFixture[str]
):
    with pytest.raises(SystemExit) as exit_info:
        main([option])

    captured = capsys.readouterr()
    assert exit_info.value.code == 0
    assert captured.out == f"task-tracker {DECLARED_VERSION}\n"
    assert captured.err == ""
    assert not project.exists()
    assert not project.with_name(".tasks.json.lock").exists()


def test_top_level_help_lists_every_version_form(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    # A wide terminal, so argparse does not wrap the row being checked.
    monkeypatch.setenv("COLUMNS", "200")

    with pytest.raises(SystemExit) as exit_info:
        main(["--help"])

    rows = [
        line
        for line in capsys.readouterr().out.splitlines()
        if "--version" in line
        and "-V" in line
        # `"-v"` alone is a substring of `"--version"`, so the row is checked
        # with that form removed (PR #63 review): a help that lost `-v` fails.
        and "-v" in line.replace("--version", "")
    ]
    assert exit_info.value.code == 0
    # One option row names all three forms and says what the option does.
    assert len(rows) == 1
    assert "show the installed version" in rows[0]


def _no_metadata(name: str) -> str:
    raise PackageNotFoundError(name)


def test_missing_distribution_metadata_breaks_only_the_version_command(
    project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    # The frozen-build failure mode of #59, closed at the design level: a
    # distribution whose metadata is missing must not stop the commands that
    # never ask for the version, and the version command reports one error
    # line — the contract says never a traceback.
    monkeypatch.setattr("task_tracker.cli.distribution_version", _no_metadata)
    save([_stored(1, "Buy milk")], project)

    exit_code = main(["list"])

    assert exit_code == 0
    assert "Buy milk" in capsys.readouterr().out

    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])

    captured = capsys.readouterr()
    assert exit_info.value.code == 1
    assert captured.out == ""
    assert captured.err.startswith("task-tracker: error: ")
    assert len(captured.err.splitlines()) == 1
