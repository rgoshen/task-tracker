"""Tests for the update command (M5)."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

from datetime import datetime, timedelta
from itertools import takewhile
from pathlib import Path

import pytest
from helpers import (
    BAD_ID_CASES,
    CLOCK,
    DEC_1,
    NOV_1,
    OCT_1_NINE,
    OCT_5,
    _assert_name_and_enum_help,
    _assert_one_line_error,
    _case_variants,
    _done,
    _rewrite_by_hand,
    _stored,
    _table_rows,
)

from task_tracker import main
from task_tracker.domain.priority import Priority
from task_tracker.domain.status import Status
from task_tracker.domain.task import Task
from task_tracker.infrastructure.storage import load, save

# --- M5: update ---


@pytest.mark.usefixtures("fixed_clock")
def test_update_changes_the_name_and_priority_of_the_given_task_only(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save(
        [_stored(1, "Buy milk"), _stored(2, "Walk dog", priority=Priority.HIGH)],
        project,
    )
    other_before = load(project)[1]

    exit_code = main(["update", "1", "--name", "Buy oat milk", "--priority", "HIGH"])

    changed, other = load(project)
    assert exit_code == 0
    assert capsys.readouterr().out == "Updated task 1: Buy oat milk\n"
    assert (changed.name, changed.priority) == ("Buy oat milk", Priority.HIGH)
    assert (changed.created, changed.updated) == (OCT_1_NINE, CLOCK)
    assert other == other_before


@pytest.mark.usefixtures("fixed_clock")
@pytest.mark.parametrize("priority", list(Priority))
def test_update_normalizes_each_priority_case_variant(
    project: Path, priority: Priority
):
    for label in _case_variants(priority.value):
        save([_stored(1, "Buy milk")], project)

        exit_code = main(["update", "1", "--priority", label])

        assert exit_code == 0
        assert load(project)[0].priority is priority


@pytest.mark.usefixtures("fixed_clock")
@pytest.mark.parametrize("status", list(Status))
def test_update_normalizes_each_status_case_variant(project: Path, status: Status):
    for label in _case_variants(status.value):
        save([_stored(1, "Buy milk")], project)

        exit_code = main(["update", "1", "--status", label])

        assert exit_code == 0
        assert load(project)[0].status is status


@pytest.mark.usefixtures("fixed_clock")
def test_update_to_done_sets_date_completed_to_the_clock(project: Path):
    save([_stored(1, "Buy milk")], project)

    main(["update", "1", "--status", "DONE"])

    stored = load(project)[0]
    assert (stored.status, stored.date_completed) == (Status.DONE, CLOCK)


@pytest.mark.usefixtures("fixed_clock")
@pytest.mark.parametrize("status", ["TO_DO", "IN_PROGRESS"])
def test_update_away_from_done_clears_date_completed(project: Path, status: str):
    save([_done(1, "Buy milk", OCT_5)], project)

    exit_code = main(["update", "1", "--status", status])

    stored = load(project)[0]
    assert exit_code == 0
    assert (stored.status, stored.date_completed) == (Status(status), None)
    assert stored.updated == CLOCK


@pytest.mark.usefixtures("fixed_clock")
def test_reopening_a_done_task_clears_its_visible_completed_date(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_done(1, "Buy milk", OCT_5)], project)
    main(["update", "1", "--status", "TO_DO"])
    capsys.readouterr()

    stored = load(project)[0]
    main(["list"])

    assert stored.date_completed is None
    assert _table_rows(capsys.readouterr().out) == [
        ["1", "TO_DO", "LOW", "-", "-", "Buy milk"]
    ]


@pytest.mark.usefixtures("fixed_clock")
@pytest.mark.parametrize(
    ("long_form", "short_form"),
    [
        (["--name", "Buy oat milk"], ["-n", "Buy oat milk"]),
        (["--priority", "HIGH"], ["-p", "HIGH"]),
        (["--status", "IN_PROGRESS"], ["-s", "IN_PROGRESS"]),
        (["--due", "2026-12-01"], ["-D", "2026-12-01"]),
        (["--clear-due"], ["-C"]),
        (["--description", "Details"], ["-m", "Details"]),
    ],
    ids=["name", "priority", "status", "due", "clear-due", "description"],
)
def test_each_short_option_leaves_the_same_file_as_its_long_form(
    project: Path, long_form: list[str], short_form: list[str]
):
    seed = [_stored(1, "Buy milk", due=NOV_1)]
    save(seed, project)
    seeded = project.read_bytes()

    main(["update", "1", *long_form])
    from_long = project.read_bytes()
    save(seed, project)
    main(["update", "1", *short_form])

    assert from_long != seeded  # else two runs that did nothing would match
    assert project.read_bytes() == from_long


@pytest.mark.usefixtures("fixed_clock")
@pytest.mark.parametrize(
    ("argv", "due"),
    [(["--due", "2026-12-01"], DEC_1), (["--clear-due"], None)],
    ids=["sets-midnight", "clears"],
)
def test_due_sets_the_given_date_at_midnight_or_clears_it(
    project: Path, argv: list[str], due: datetime | None
):
    save([_stored(1, "Buy milk", due=NOV_1)], project)

    main(["update", "1", *argv])

    assert load(project)[0].due == due


@pytest.mark.usefixtures("fixed_clock")
def test_update_with_a_past_due_date_is_accepted(project: Path):
    save([_stored(1, "Buy milk", due=NOV_1)], project)

    exit_code = main(["update", "1", "--due", "2026-10-30"])

    assert exit_code == 0
    assert load(project)[0].due == datetime(2026, 10, 30)  # noqa: DTZ001


def test_due_and_clear_due_together_exit_2_and_leave_the_file_unchanged(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk", due=NOV_1)], project)
    before = project.read_bytes()

    with pytest.raises(SystemExit) as exit_info:
        main(["update", "1", "--due", "2026-12-01", "--clear-due"])

    assert exit_info.value.code == 2
    assert "not allowed with" in capsys.readouterr().err
    assert project.read_bytes() == before


@pytest.mark.usefixtures("fixed_clock")
def test_clear_description_removes_it(project: Path):
    save([_stored(1, "Buy milk", description="Details")], project)

    exit_code = main(["update", "1", "--clear-description"])

    assert exit_code == 0
    assert load(project)[0].description == ""


@pytest.mark.parametrize("option", ["--description", "-m"])
def test_description_and_clear_description_together_exit_2_and_write_nothing(
    project: Path, capsys: pytest.CaptureFixture[str], option: str
):
    save([_stored(1, "Buy milk", description="Details")], project)
    before = project.read_bytes()

    with pytest.raises(SystemExit) as exit_info:
        main(["update", "1", option, "Other", "--clear-description"])

    assert exit_info.value.code == 2
    assert "not allowed with" in capsys.readouterr().err
    assert project.read_bytes() == before


@pytest.mark.usefixtures("fixed_clock")
@pytest.mark.parametrize(
    ("stored_description", "argv"),
    [("Same", ["--description", "Same"]), ("", ["--clear-description"])],
    ids=["same-description", "clear-empty"],
)
def test_a_description_a_task_already_has_leaves_the_file_unchanged(
    project: Path,
    capsys: pytest.CaptureFixture[str],
    stored_description: str,
    argv: list[str],
):
    save([_stored(1, "Buy milk", description=stored_description)], project)
    before = _rewrite_by_hand(project)

    exit_code = main(["update", "1", *argv])

    assert exit_code == 0
    assert capsys.readouterr().out == "No change to task 1: Buy milk\n"
    assert project.read_bytes() == before


def test_an_invalid_utf8_description_exits_1_and_leaves_the_file_unchanged(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk")], project)
    before = _rewrite_by_hand(project)

    exit_code = main(["update", "1", "--description", "bad \udcff"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "description must be valid UTF-8 text")
    assert project.read_bytes() == before


@pytest.mark.parametrize(
    ("option", "value", "canonical_choices"),
    [
        ("--status", "DOING", ("TO_DO", "IN_PROGRESS", "DONE")),
        ("--status", "doing", ("TO_DO", "IN_PROGRESS", "DONE")),
        ("--status", "DoInG", ("TO_DO", "IN_PROGRESS", "DONE")),
        ("--priority", "URGENT", ("CRITICAL", "HIGH", "MEDIUM", "LOW")),
        ("--priority", "urgent", ("CRITICAL", "HIGH", "MEDIUM", "LOW")),
        ("--priority", "UrGeNt", ("CRITICAL", "HIGH", "MEDIUM", "LOW")),
    ],
)
def test_an_invalid_enum_case_variant_exits_2_and_leaves_the_file_unchanged(
    project: Path,
    capsys: pytest.CaptureFixture[str],
    option: str,
    value: str,
    canonical_choices: tuple[str, ...],
):
    save([_stored(1, "Buy milk")], project)
    before = project.read_bytes()

    with pytest.raises(SystemExit) as exit_info:
        main(["update", "1", option, value])

    error_line = capsys.readouterr().err.splitlines()[-1]
    assert exit_info.value.code == 2
    assert option in error_line
    for choice in canonical_choices:
        assert choice in error_line
    assert project.read_bytes() == before


@pytest.mark.parametrize(
    ("argv", "mention"),
    [
        (["1", "--due", "tomorrow"], "--due"),
        *[([text, "--name", "x"], "whole number") for _, text in BAD_ID_CASES],
    ],
    ids=[
        "due-not-a-date",
        *[name for name, _ in BAD_ID_CASES],
    ],
)
def test_a_bad_option_value_exits_2_naming_it_and_leaves_the_file_unchanged(
    project: Path, capsys: pytest.CaptureFixture[str], argv: list[str], mention: str
):
    save([_stored(1, "Buy milk")], project)
    before = project.read_bytes()

    with pytest.raises(SystemExit) as exit_info:
        main(["update", *argv])

    assert exit_info.value.code == 2
    assert mention in capsys.readouterr().err.splitlines()[-1]
    assert project.read_bytes() == before


@pytest.mark.parametrize(
    "argv", [["--name", "Landed"], ["--status", "DONE"]], ids=["rename", "done"]
)
def test_update_works_when_the_clock_is_behind_the_stored_time(
    project: Path, monkeypatch: pytest.MonkeyPatch, argv: list[str]
):
    # A time zone change can put the clock hours behind the task's own stamps.
    later = CLOCK + timedelta(hours=13)
    monkeypatch.setattr("task_tracker.domain.task._now", lambda: later)
    save([Task(1, "Fly home")], project)
    monkeypatch.setattr("task_tracker.domain.task._now", lambda: CLOCK)

    exit_code = main(["update", "1", *argv])

    assert exit_code == 0
    assert load(project)[0].updated == later


@pytest.mark.usefixtures("fixed_clock")
def test_a_blank_name_exits_1_with_one_error_line_and_leaves_the_file_unchanged(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk")], project)
    before = project.read_bytes()

    exit_code = main(["update", "1", "--name", "   "])

    assert exit_code == 1
    _assert_one_line_error(capsys, "name must not be blank")
    assert project.read_bytes() == before


@pytest.mark.usefixtures("fixed_clock")
def test_values_a_task_already_has_leave_the_file_unchanged(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk")], project)
    before = _rewrite_by_hand(project)

    exit_code = main(["update", "1", "--name", "Buy milk", "--priority", "LOW"])

    assert exit_code == 0
    assert capsys.readouterr().out == "No change to task 1: Buy milk\n"
    assert project.read_bytes() == before


NOTHING_TO_UPDATE = (
    "nothing to update: give at least one of --name, --priority, --status, --due, "
    "--clear-due, --description, --clear-description"
)


def test_update_of_a_missing_id_exits_1_naming_it_and_leaves_the_file_unchanged(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk")], project)
    before = project.read_bytes()

    exit_code = main(["update", "99", "--name", "x"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "no task with ID 99")
    assert project.read_bytes() == before


def test_update_with_no_tasks_file_exits_1_and_creates_no_file(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    exit_code = main(["update", "1", "--name", "x"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "no task with ID 1")
    assert not project.exists()


@pytest.mark.parametrize("id_text", ["1", "99"])
def test_update_with_no_option_exits_1_naming_the_options_and_leaves_the_file_alone(
    project: Path, capsys: pytest.CaptureFixture[str], id_text: str
):
    # The option check comes first, so an ID that does not exist is not reported.
    save([_stored(1, "Buy milk")], project)
    before = project.read_bytes()

    exit_code = main(["update", id_text])

    assert exit_code == 1
    _assert_one_line_error(capsys, NOTHING_TO_UPDATE)
    assert project.read_bytes() == before


def test_update_help_explains_name_quoting_and_case_insensitive_enums(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    _assert_name_and_enum_help(capsys, monkeypatch, ["update", "--help"])


@pytest.mark.parametrize(
    ("argument", "explanation"),
    [
        ("id", "ID of the task to change"),
        ("--name", "new task name"),
        ("--priority", "new priority"),
        ("--status", "new status"),
        ("--due", "YYYY-MM-DD"),
        ("--clear-due", "remove the due date"),
        ("--description", "new task description"),
        ("--clear-description", "remove the description"),
    ],
)
def test_update_help_explains_each_argument(
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    argument: str,
    explanation: str,
):
    # A wide terminal keeps the explanations on one line. argparse still moves the
    # text of a long option such as `--priority {CRITICAL,...}` to the next line, so
    # the row is read together with the lines indented under it.
    monkeypatch.setenv("COLUMNS", "200")

    with pytest.raises(SystemExit) as exit_info:
        main(["update", "--help"])

    lines = capsys.readouterr().out.splitlines()
    # The rows come after the usage block, which wraps onto lines that can start
    # with an argument's name too.
    start = next(
        n
        for n in range(lines.index(""), len(lines))
        if lines[n].lstrip().startswith(argument)
    )
    row = [lines[start]]
    row += list(takewhile(lambda line: line.startswith(" " * 10), lines[start + 1 :]))
    assert exit_info.value.code == 0
    assert explanation in " ".join(" ".join(row).split())
