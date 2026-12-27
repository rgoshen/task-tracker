"""Which dependency updates may merge and ship without a human.

Pure functions, so they can be tested without GitHub. `dependabot_sweep.py`
gathers the inputs.
"""

import re
import tomllib
from dataclasses import dataclass, field
from datetime import datetime, timedelta

DEPENDABOT = "dependabot[bot]"
SHIPPED = frozenset({"pyinstaller", "pyinstaller-hooks-contrib"})

# A check that is not listed cannot be missed; a listed one that never ran holds
# the update.
EXPECTED_CHECKS = (
    "Run pytest (ubuntu-latest)",
    "Run pytest (ubuntu-24.04-arm)",
    "Run pytest (macos-latest)",
    "Run pytest (windows-latest)",
    "Lint",
    "Run locked ruff",
    "Validate package and contributor install",
    "Install the packages (linux-x64)",
    "Install the packages (linux-arm64)",
    "Install the packages (macos-arm64)",
    "Build the Windows executable",
    "Branch Naming",
)

_UPDATABLE = frozenset({"pyproject.toml", "uv.lock"})
# The wait `cooldown` in dependabot.yml gives the package being updated. It does
# not reach the others `uv` moves along with it.
MINIMUM_AGE = timedelta(days=7)
# The repository is public, so only these may hold an update with a review.
_REVIEWERS = frozenset({"OWNER", "MEMBER", "COLLABORATOR"})


@dataclass(frozen=True)
class Change:
    """A package whose locked version differs. None means no single version."""

    name: str
    old: str | None
    new: str | None


@dataclass(frozen=True)
class PullRequest:
    """What decides whether a pull request can merge unattended."""

    author: str
    cross_repository: bool
    commit_authors: list[str]
    # (check name, conclusion, start time, workflow run); an unfinished check has
    # no conclusion.
    checks: list[tuple[str, str, str, str]]
    # (reviewer, association, state), oldest first.
    reviews: list[tuple[str, str, str]] = field(default_factory=list)


def _release(version: str) -> list[int] | None:
    """The numbers of a plain dotted version, padded to three."""
    if not re.fullmatch(r"\d+(\.\d+)*", version):
        return None
    parts = [int(part) for part in version.split(".")]
    return parts + [0] * (3 - len(parts))


def level(old: str, new: str) -> str | None:
    """The size of the step from `old` to `new`, or None if it cannot be told."""
    before, after = _release(old), _release(new)
    if before is None or after is None or after <= before:
        return None
    if after[0] != before[0]:
        return "major"
    # Only a major step waits for a human, so a 0.x minor is a minor one, although
    # it may break. The checks are what hold a breaking one.
    if after[1] != before[1]:
        return "minor"
    return "patch"


def _versions(lock: str) -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for package in tomllib.loads(lock).get("package", []):
        if "version" in package:
            found.setdefault(package["name"], set()).add(package["version"])
    return found


def changes(old_lock: str, new_lock: str) -> list[Change]:
    """Every package whose locked versions differ, sorted by name."""
    old, new = _versions(old_lock), _versions(new_lock)
    found = []
    for name in sorted(old.keys() | new.keys()):
        before, after = old.get(name, set()), new.get(name, set())
        if before == after:
            continue
        single = len(before) == 1 and len(after) == 1
        found.append(
            Change(
                name,
                min(before) if single else None,
                min(after) if single else None,
            )
        )
    return found


def is_shipped(found: list[Change]) -> bool:
    """Whether the change alters what users download."""
    return any(change.name in SHIPPED for change in found)


def update_hold(
    old_lock: str,
    new_lock: str,
    old_pyproject: str,
    new_pyproject: str,
    files: list[str],
) -> str | None:
    """Why this difference needs a human, or None."""
    others = sorted(set(files) - _UPDATABLE)
    if others:
        return f"changes {', '.join(others)}"
    old_build = tomllib.loads(old_pyproject).get("build-system")
    if old_build != tomllib.loads(new_pyproject).get("build-system"):
        return "changes [build-system] in pyproject.toml, which uv.lock does not pin"
    found = changes(old_lock, new_lock)
    if not found:
        return "changes no version in uv.lock"
    for change in found:
        if change.old is None or change.new is None:
            return f"adds, removes or forks the package {change.name}"
        step = level(change.old, change.new)
        if step not in ("patch", "minor"):
            kind = "a major step" if step == "major" else "an unreadable step"
            return f"{change.name} {change.old} to {change.new} is {kind}"
    return None


def young_hold(old_lock: str, new_lock: str, now: datetime) -> str | None:
    """Why a changed version is too new to merge unattended, or None."""
    new = {
        (change.name, change.new)
        for change in changes(old_lock, new_lock)
        if change.new is not None
    }
    for package in tomllib.loads(new_lock).get("package", []):
        name, version = package.get("name"), package.get("version")
        if (name, version) not in new:
            continue
        files = [package.get("sdist", {}), *package.get("wheels", [])]
        uploaded = [
            datetime.fromisoformat(file["upload-time"])
            for file in files
            if "upload-time" in file
        ]
        if not uploaded:
            return f"{name} {version} has no upload date in uv.lock"
        if now - max(uploaded) < MINIMUM_AGE:
            return f"{name} {version} is younger than {MINIMUM_AGE.days} days"
    return None


def pull_request_hold(pr: PullRequest) -> str | None:
    """Why this pull request cannot merge unattended, or None."""
    if pr.author not in (DEPENDABOT, "app/dependabot"):
        return f"opened by {pr.author}"
    if pr.cross_repository:
        return "comes from another repository"
    if not pr.commit_authors or set(pr.commit_authors) != {DEPENDABOT}:
        return "has commits that are not Dependabot's"
    # Neither ruleset requires a review, so GitHub would merge over this.
    decisions = {
        who: state
        for who, association, state in pr.reviews
        if association in _REVIEWERS
        and state in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED")
    }
    for who, state in decisions.items():
        if state == "CHANGES_REQUESTED":
            return f"{who} requested changes"
    # A re-run replaces its own result. Separate runs of one check, such as the
    # `push` and `pull_request` ones, must each pass.
    latest: dict[tuple[str, str], str] = {}
    for name, conclusion, _, run in sorted(pr.checks, key=lambda check: check[2]):
        latest[name, run] = conclusion
    for name in EXPECTED_CHECKS:
        found = [result for (check, _), result in latest.items() if check == name]
        if not found or set(found) != {"SUCCESS"}:
            return f"check {name!r} has not succeeded"
    return None
