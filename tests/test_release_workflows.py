"""The release workflows must be able to call one another."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import re
from pathlib import Path

_WORKFLOWS = Path(__file__).parent.parent / ".github" / "workflows"


def test_a_reusable_workflow_does_not_group_by_the_callers_name():
    # Inside a called workflow `github.workflow` is the caller's name. A group
    # built from it can equal the caller's own group, and GitHub then cancels
    # the call as a deadlock: v0.3.0 was tagged and got no release.
    reusable = [
        text
        for path in _WORKFLOWS.glob("*.yml")
        if "workflow_call:" in (text := path.read_text(encoding="utf-8"))
    ]
    groups = [
        group
        for text in reusable
        for group in re.findall(r"^\s*group:(.*)$", text, re.MULTILINE)
    ]

    assert groups
    assert not [group for group in groups if "github.workflow" in group]
