"""Tests for the show command: every field of one task."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

from pathlib import Path

import pytest
from helpers import BAD_ID_CASES, _assert_one_line_error, _stored

from task_tracker import main
from task_tracker.domain.task import Task
from task_tracker.infrastructure.storage import save


def test_show_prints_every_field_with_safe_text(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    task = Task.restore(
        {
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
    )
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
