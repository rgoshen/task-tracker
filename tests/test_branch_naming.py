"""The Branch Naming workflow enforces CONTRIBUTING.md's branch convention."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import re
from pathlib import Path

import pytest

_WORKFLOW = Path(__file__).parent.parent / ".github" / "workflows" / "branch-naming.yml"

# The convention CONTRIBUTING.md "Branches and commits" documents, and the
# shapes a wrong guess would ship: an uppercase or empty slug, a prefix outside
# the documented set, and a release name that is not exact semver.
_CONFORMING = [
    "main",
    "develop",
    "feature/62-json-output",
    "feature/m15-filter-and-search",
    "hotfix/m14-plan-close",
    "bugfix/typo-in-readme",
    "release/0.7.0",
    # The branches Dependabot's own app names, allowed as the tool writes them.
    "dependabot/pip/requests-2.32.4",
    "dependabot/github_actions/actions/checkout-6",
]
_NON_CONFORMING = [
    "Feature/upper",
    "feature/",
    "feature/-leading-dash",
    "fix/direct",
    "mainline",
    "release/0.7",
    "release/v0.7.0",
    "release/0.7.0-rc1",
    "hotfix/UPPER",
    "dependabot/",
    "dependabot/-leading",
]


def _pattern() -> str:
    """The one place the convention is written: the workflow's PATTERN line."""
    assert _WORKFLOW.is_file(), "branch-naming.yml is missing"
    text = _WORKFLOW.read_text(encoding="utf-8")
    match = re.search(r"^\s*PATTERN='([^']+)'$", text, re.MULTILINE)
    assert match, "the workflow must define PATTERN='...' on one line"
    return match.group(1)


@pytest.mark.parametrize("name", _CONFORMING)
def test_the_pattern_accepts_the_documented_branches(name: str):
    assert re.fullmatch(_pattern(), name)


@pytest.mark.parametrize("name", _NON_CONFORMING)
def test_the_pattern_rejects_everything_else(name: str):
    assert not re.fullmatch(_pattern(), name)


def test_the_workflow_runs_on_branch_pushes_pull_requests_and_dispatches():
    text = _WORKFLOW.read_text(encoding="utf-8")

    assert "pull_request:" in text
    assert re.search(r"push:\n\s+branches:", text)
    # The Cut Release workflow dispatches this check on the release head:
    # pull_request runs of a GITHUB_TOKEN-created PR are approval-required,
    # dispatch runs never are.
    assert "workflow_dispatch:" in text
