"""Saving on Windows, which refuses to replace a file another program has open (#50)."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import os
import sys
from pathlib import Path

import pytest

from task_tracker.domain.task import Task
from task_tracker.infrastructure import storage
from task_tracker.infrastructure.storage import load, save


def _refuse_swaps(
    monkeypatch: pytest.MonkeyPatch, platform: str, refusals: int | None
) -> dict[str, int]:
    """Make `os.replace` refuse `refusals` times (always when None), as Windows does.

    The returned counts say how often the swap was tried and how often `save`
    slept between tries; sleeping is replaced so no test waits.
    """
    counts = {"swaps": 0, "naps": 0}
    real_replace = os.replace

    def replace(source: Path, target: Path) -> None:
        counts["swaps"] += 1
        if refusals is None or counts["swaps"] <= refusals:
            raise PermissionError(5, "Access is denied")
        real_replace(source, target)

    def nap(_seconds: float) -> None:
        counts["naps"] += 1

    monkeypatch.setattr(sys, "platform", platform)
    monkeypatch.setattr(os, "replace", replace)
    monkeypatch.setattr(storage.time, "sleep", nap)
    return counts


def test_a_refused_swap_is_tried_again_on_windows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    # #50: one of twenty simultaneous adds failed in about one run in six on
    # Windows, always on this swap, because something else briefly had the file
    # open. The refusal passes, so the save must not fail.
    path = tmp_path / "tasks.json"
    counts = _refuse_swaps(monkeypatch, "win32", refusals=3)

    save([Task(1, "Buy milk")], path)

    assert [task.name for task in load(path)] == ["Buy milk"]
    assert counts == {"swaps": 4, "naps": 3}


def test_a_swap_that_stays_refused_fails_and_keeps_the_old_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    # Waiting is bounded: a file that stays open is an error, not a hang, and the
    # list as it was and no temporary file are what is left behind.
    path = tmp_path / "tasks.json"
    save([Task(1, "Buy milk")], path)
    monkeypatch.setattr(storage, "_SWAP_PATIENCE_SECONDS", 0)
    _refuse_swaps(monkeypatch, "win32", refusals=None)

    with pytest.raises(PermissionError):
        save([Task(1, "Buy oat milk")], path)

    assert [task.name for task in load(path)] == ["Buy milk"]
    assert [entry.name for entry in tmp_path.iterdir()] == ["tasks.json"]


def test_a_refused_swap_is_not_retried_elsewhere(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    # Off Windows a refusal means a directory nobody may write to, which time
    # does not change.
    counts = _refuse_swaps(monkeypatch, "linux", refusals=None)

    with pytest.raises(PermissionError):
        save([Task(1, "Buy milk")], tmp_path / "tasks.json")

    assert counts == {"swaps": 1, "naps": 0}
