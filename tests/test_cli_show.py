"""Tests for the show command: every field of one task."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import json
from pathlib import Path

import pytest
from helpers import (
    BAD_ID_CASES,
    _assert_one_line_error,
    _rewrite_by_hand,
    _stored,
)

from task_tracker import main
from task_tracker.domain.task import Task
from task_tracker.infrastructure.storage import save

# The fully populated DONE task the show tests share: every field present, text
# a terminal must not receive raw, and stamps that fill the timeline. Hand-
# written, so the JSON tests can assert the record against these values.
_FULL_TASK_RECORD = {
    "id": 1,
    "name": "Pay\nrent\u202e",
    "description": "First line\nSecond \x1b[2J \u202e",
    "created": "2026-10-01T09:00:00",
    "updated": "2026-10-06T12:00:00",
    "due": "2026-11-01T00:00:00",
    "date_completed": "2026-10-05T00:00:00",
    "status": "DONE",
    "priority": "HIGH",
    "start": "2026-10-02T10:00:00",
    "stop": "2026-10-03T11:00:00",
}


def test_show_prints_every_field_with_safe_text(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    task = Task.restore(dict(_FULL_TASK_RECORD))
    save([task], project)

    exit_code = main(["show", "1"])

    assert exit_code == 0
    assert capsys.readouterr().out == (
        "ID: 1\n"
        "Name: Pay\\nrent\\u202e\n"
        "Description: First line\\nSecond \\x1b[2J \\u202e\n"
        "Created: 2026-10-01T09:00:00\n"
        "Updated: 2026-10-06T12:00:00\n"
        "Due: 2026-11-01T00:00:00\n"
        "Completed: 2026-10-05T00:00:00\n"
        "Status: DONE\n"
        "Priority: HIGH\n"
        "Start: 2026-10-02T10:00:00\n"
        "Stop: 2026-10-03T11:00:00\n"
    )


def test_show_prints_empty_description_and_missing_dates(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk")], project)

    exit_code = main(["show", "1"])

    lines = capsys.readouterr().out.splitlines()
    assert exit_code == 0
    assert len(lines) == 11
    assert lines[2] == "Description: "
    assert lines[5] == "Due: -"
    assert lines[6] == "Completed: -"


def test_show_of_a_missing_id_uses_the_exact_capitalized_error(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk")], project)
    before = project.read_bytes()

    exit_code = main(["show", "99"])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert captured.out == ""
    assert captured.err == "task-tracker: error: No task with ID 99\n"
    assert project.read_bytes() == before


@pytest.mark.parametrize(
    "text", [text for _, text in BAD_ID_CASES], ids=[name for name, _ in BAD_ID_CASES]
)
def test_show_rejects_an_id_that_is_not_a_positive_whole_number(
    project: Path, capsys: pytest.CaptureFixture[str], text: str
):
    save([_stored(1, "Buy milk")], project)
    before = project.read_bytes()

    with pytest.raises(SystemExit) as exit_info:
        main(["show", text])

    assert exit_info.value.code == 2
    assert "whole number" in capsys.readouterr().err
    assert project.read_bytes() == before


def test_show_help_describes_the_id(capsys: pytest.CaptureFixture[str]):
    with pytest.raises(SystemExit) as exit_info:
        main(["show", "--help"])

    assert exit_info.value.code == 0
    assert "ID of the task to show" in capsys.readouterr().out


def test_show_with_no_list_file_gives_the_error_and_creates_nothing(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    exit_code = main(["show", "1"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "No task with ID 1")
    assert not project.exists()


# --- M16 (#62): the JSON representation of one task ---


def test_show_json_returns_the_record_list_json_reports_for_the_same_task(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([Task.restore(dict(_FULL_TASK_RECORD))], project)
    hand_formatted = _rewrite_by_hand(project)

    exit_code = main(["show", "1", "--json"])
    shown = capsys.readouterr()
    main(["list", "-a", "--json"])
    listed = capsys.readouterr()

    assert exit_code == 0
    assert shown.err == ""
    # A bare object, one line plus its newline — not an array, not a table.
    assert shown.out.startswith("{")
    assert shown.out.endswith("}\n")
    record = json.loads(shown.out)
    assert record == _FULL_TASK_RECORD
    assert record["due"] == "2026-11-01T00:00:00"
    assert record["date_completed"] == "2026-10-05T00:00:00"
    documents = json.loads(listed.out)
    assert isinstance(documents, list)
    assert documents == [record]
    # Both commands read only: the hand-formatted bytes survive both.
    assert project.read_bytes() == hand_formatted


def test_show_json_of_a_missing_id_gives_the_exact_capitalized_error(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk")], project)
    before = project.read_bytes()

    exit_code = main(["show", "99", "--json"])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert captured.out == ""
    assert captured.err == "task-tracker: error: No task with ID 99\n"
    assert project.read_bytes() == before


@pytest.mark.parametrize(
    "text", [text for _, text in BAD_ID_CASES], ids=[name for name, _ in BAD_ID_CASES]
)
def test_show_json_rejects_an_id_that_is_not_a_positive_whole_number(
    project: Path, capsys: pytest.CaptureFixture[str], text: str
):
    save([_stored(1, "Buy milk")], project)
    before = project.read_bytes()

    with pytest.raises(SystemExit) as exit_info:
        main(["show", text, "--json"])

    captured = capsys.readouterr()
    assert exit_info.value.code == 2
    assert "whole number" in captured.err
    assert captured.out == ""
    assert project.read_bytes() == before


def test_add_does_not_take_the_json_flag(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk")], project)
    before = project.read_bytes()

    with pytest.raises(SystemExit) as exit_info:
        main(["add", "New task", "--json"])

    captured = capsys.readouterr()
    assert exit_info.value.code == 2
    assert "unrecognized arguments: --json" in captured.err
    assert captured.out == ""
    # The command never ran: nothing was added, and the file is untouched.
    assert project.read_bytes() == before


def test_list_and_show_help_advertise_the_json_flag(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("COLUMNS", "200")

    for argv in (["list", "--help"], ["show", "--help"]):
        with pytest.raises(SystemExit) as exit_info:
            main(argv)

        assert exit_info.value.code == 0
        assert "--json" in capsys.readouterr().out
