"""Tests for the add command, the bare invocation, and the top-level help."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest
from helpers import (
    CLOCK,
    NOV_2,
    NOV_2_TIMED,
    _assert_name_and_enum_help,
    _assert_one_line_error,
    _case_variants,
)

from task_tracker import main
from task_tracker.domain.priority import Priority
from task_tracker.domain.task import Task
from task_tracker.infrastructure.storage import load, save


@pytest.fixture(autouse=True)
def _fixed_today(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("task_tracker.cli.datetime", SimpleNamespace(now=lambda: CLOCK))


def test_add_stores_a_first_task_with_id_1_and_prints_the_id(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    exit_code = main(["add", "Buy milk"])

    stored = load(project)
    assert exit_code == 0
    assert [(task.id, task.name, task.due) for task in stored] == [
        (1, "Buy milk", None)
    ]
    assert "Added task 1: Buy milk" in capsys.readouterr().out


def test_add_numbers_the_new_task_one_above_the_highest_id(project: Path):
    # Stored IDs 1 and 5: a count would give 3, a highest + 1 gives 6 (D5).
    save([Task(1, "first"), Task(5, "fifth")], project)

    main(["add", "third"])

    assert [task.id for task in load(project)] == [1, 5, 6]


@pytest.mark.parametrize("priority", list(Priority))
def test_add_normalizes_each_priority_case_variant(project: Path, priority: Priority):
    for label in _case_variants(priority.value):
        exit_code = main(["add", "Pay rent", "--priority", label])

        assert exit_code == 0
        assert load(project)[-1].priority is priority


@pytest.mark.parametrize("priority", ["URGENT", "urgent", "uRgEnT", "highly", "hIgHlY"])
def test_add_with_an_unknown_priority_exits_2_and_says_what_is_valid(
    project: Path, capsys: pytest.CaptureFixture[str], priority: str
):
    # Case normalization must not turn near-matches into valid enum labels.
    with pytest.raises(SystemExit) as exit_info:
        main(["add", "Pay rent", "--priority", priority])

    # The usage line above it already lists the names, so check the error itself.
    error_line = capsys.readouterr().err.splitlines()[-1]
    assert exit_info.value.code == 2
    assert "--priority" in error_line
    for name in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
        assert name in error_line
    assert not project.exists()


@pytest.mark.parametrize(
    "due",
    ["2026-13-45", "tomorrow", "2026-11-02T10:00:00Z", "2026-11-02T10:00:00+02:00"],
    ids=["no-such-date", "not-a-date", "utc-offset-z", "utc-offset-numeric"],
)
def test_add_with_a_bad_due_date_exits_2_naming_the_flag_and_the_format(
    project: Path, capsys: pytest.CaptureFixture[str], due: str
):
    # A UTC offset parses, but D6 stores local time only, so it is a bad value too.
    with pytest.raises(SystemExit) as exit_info:
        main(["add", "Pay rent", "--due", due])

    error = capsys.readouterr().err
    assert exit_info.value.code == 2
    error_line = error.splitlines()[-1]
    assert "--due" in error_line
    assert due in error_line
    assert "YYYY-MM-DDTHH:MM:SS" in error_line
    # Not the name of the function that did the parsing.
    assert "fromisoformat" not in error
    assert "Traceback" not in error
    assert not project.exists()


@pytest.mark.parametrize("due", ["2026-10-30", "2026-10-30T23:59:59"])
def test_add_with_a_past_due_date_exits_2_and_creates_no_file(
    project: Path, capsys: pytest.CaptureFixture[str], due: str
):
    with pytest.raises(SystemExit) as exit_info:
        main(["add", "Pay rent", "--due", due])

    error_line = capsys.readouterr().err.splitlines()[-1]
    assert exit_info.value.code == 2
    assert "today (2026-10-31)" in error_line
    assert repr(due) in error_line
    assert not project.exists()


def test_add_with_a_due_date_of_today_is_accepted(project: Path):
    exit_code = main(["add", "Pay rent", "--due", "2026-10-31T00:00:00"])

    assert exit_code == 0
    assert load(project)[0].due == datetime(2026, 10, 31)  # noqa: DTZ001


def test_add_with_a_time_of_day_keeps_the_time(project: Path):
    # Every other --due test passes a bare date, which is midnight.
    main(["add", "Pay rent", "--due", "2026-11-02T10:30:45"])

    assert load(project)[0].due == NOV_2_TIMED


@pytest.mark.parametrize("option", ["--description", "-m"])
def test_add_stores_the_description_exactly_as_given(project: Path, option: str):
    description = f"  First line\n{'x' * 10_000}\nLast line  "

    exit_code = main(["add", "Pay rent", option, description])

    assert exit_code == 0
    assert load(project)[0].description == description


def test_add_with_an_invalid_utf8_description_writes_nothing(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    # An undecodable command-line byte reaches Python as a lone surrogate.
    exit_code = main(["add", "Pay rent", "--description", "bad \udcff"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "description must be valid UTF-8 text")
    assert not project.exists()


def test_add_help_explains_the_description_option(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("COLUMNS", "200")

    with pytest.raises(SystemExit) as exit_info:
        main(["add", "--help"])

    help_text = capsys.readouterr().out
    assert exit_info.value.code == 0
    assert "--description" in help_text
    assert " -m " in help_text
    assert "may contain line breaks" in help_text


def test_a_bare_command_exits_2_and_asks_for_a_command(
    capsys: pytest.CaptureFixture[str],
):
    with pytest.raises(SystemExit) as exit_info:
        main([])

    assert exit_info.value.code == 2
    assert "command" in capsys.readouterr().err.splitlines()[-1]


def test_add_help_explains_name_quoting_and_case_insensitive_priorities(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    _assert_name_and_enum_help(capsys, monkeypatch, ["add", "--help"])


def test_the_top_level_help_says_list_can_show_every_task(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    # A wide terminal, so argparse does not wrap the line being checked.
    monkeypatch.setenv("COLUMNS", "200")

    with pytest.raises(SystemExit) as exit_info:
        main(["--help"])

    list_line = next(
        line for line in capsys.readouterr().out.splitlines() if " list " in line
    )
    assert exit_info.value.code == 0
    assert "--all" in list_line


@pytest.mark.usefixtures("fixed_clock")
def test_short_flags_store_the_same_task_as_the_long_flags(project: Path):
    main(
        ["add", "Pay rent", "--priority", "HIGH", "--due", "2026-11-02"]
        + ["--description", "Details"]
    )
    long_form = load(project)
    project.unlink()

    main(["add", "Pay rent", "-p", "HIGH", "-D", "2026-11-02", "-m", "Details"])

    # Two runs that both dropped an option, or stored nothing, would also be
    # equal, so pin what the long form stored.
    assert len(long_form) == 1
    assert long_form[0].priority is Priority.HIGH
    assert long_form[0].due == NOV_2
    assert long_form[0].description == "Details"
    assert load(project) == long_form
