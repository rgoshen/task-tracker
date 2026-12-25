"""Tests for the done shortcut (#59): one ID, routed through the update path,
so completion, locking, timestamps, output, and no-ops cannot diverge."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

from pathlib import Path

import pytest
from helpers import (
    BAD_ID_CASES,
    CLOCK,
    OCT_5,
    _assert_one_line_error,
    _done,
    _rewrite_by_hand,
    _stored,
)

from task_tracker import main
from task_tracker.cli import _build_parser, _update
from task_tracker.domain.status import Status
from task_tracker.infrastructure.storage import load, save


@pytest.mark.usefixtures("fixed_clock")
def test_done_marks_the_task_done_with_update_output(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk")], project)

    exit_code = main(["done", "1"])

    stored = load(project)[0]
    assert exit_code == 0
    assert capsys.readouterr().out == "Updated task 1: Buy milk\n"
    assert stored.status is Status.DONE
    assert stored.updated == stored.date_completed == CLOCK


def test_done_is_the_update_handler_with_only_status_supplied():
    args = _build_parser().parse_args(["done", "1"])

    assert args.run is _update
    assert args.id == 1
    assert args.status == "DONE"
    # Neutral update fields: `done` gives `_changes` nothing but the status.
    assert args.name is None
    assert args.priority is None
    assert args.due is None
    assert args.clear_due is False
    assert args.description is None
    assert args.clear_description is False


@pytest.mark.usefixtures("fixed_clock")
def test_done_preserves_the_description(project: Path):
    save([_stored(1, "Buy milk", description="Keep me")], project)

    exit_code = main(["done", "1"])

    stored = load(project)[0]
    assert exit_code == 0
    assert (stored.status, stored.description) == (Status.DONE, "Keep me")


@pytest.mark.usefixtures("fixed_clock")
def test_done_when_already_done_preserves_the_file_byte_for_byte(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_done(1, "Buy milk", OCT_5)], project)
    before = _rewrite_by_hand(project)

    exit_code = main(["done", "1"])

    assert exit_code == 0
    assert capsys.readouterr().out == "No change to task 1: Buy milk\n"
    assert project.read_bytes() == before


@pytest.mark.parametrize(
    "text", [text for _, text in BAD_ID_CASES], ids=[name for name, _ in BAD_ID_CASES]
)
def test_a_bad_id_exits_2_naming_whole_number_and_leaves_the_file_unchanged(
    project: Path, capsys: pytest.CaptureFixture[str], text: str
):
    save([_stored(1, "Buy milk"), _stored(2, "File taxes")], project)
    before = project.read_bytes()

    with pytest.raises(SystemExit) as exit_info:
        main(["done", text])

    assert exit_info.value.code == 2
    assert "whole number" in capsys.readouterr().err.splitlines()[-1]
    assert project.read_bytes() == before


@pytest.mark.usefixtures("fixed_clock")
def test_done_with_two_ids_exits_2_and_updates_neither_task(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    # The single-ID decision (#59): a second ID is an argparse error, not a
    # batch request, and no task is touched.
    save([_stored(1, "Buy milk"), _stored(2, "File taxes")], project)
    before = project.read_bytes()

    with pytest.raises(SystemExit) as exit_info:
        main(["done", "1", "2"])

    assert exit_info.value.code == 2
    assert "unrecognized arguments" in capsys.readouterr().err
    assert project.read_bytes() == before


def test_done_of_a_missing_id_exits_1_naming_it_and_leaves_the_file_unchanged(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    # The persistent lockfile stays: M10 leaves it behind on purpose.
    save([_stored(1, "Buy milk")], project)
    before = project.read_bytes()

    exit_code = main(["done", "99"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "no task with ID 99")
    assert project.read_bytes() == before


def test_done_with_no_tasks_file_exits_1_and_creates_no_file(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    exit_code = main(["done", "1"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "no task with ID 1")
    assert not project.exists()


def test_done_help_explains_the_id(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("COLUMNS", "200")

    with pytest.raises(SystemExit) as exit_info:
        main(["done", "--help"])

    help_text = " ".join(capsys.readouterr().out.split())
    assert exit_info.value.code == 0
    assert "ID of the task to mark done" in help_text
