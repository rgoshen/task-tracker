"""Tests for the list command and its ordering rules."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import json
from pathlib import Path

import pytest
from helpers import (
    NOV_1,
    NOV_2,
    NOV_3,
    OCT_1,
    OCT_5,
    OCT_5_EVENING,
    OCT_5_MORNING,
    OCT_10,
    _assert_one_line_error,
    _done,
    _listed_names,
    _stored,
    _table_rows,
)

from task_tracker import main
from task_tracker.domain.priority import Priority
from task_tracker.domain.status import Status
from task_tracker.domain.task import Task
from task_tracker.infrastructure.storage import save

MAIN_CASE_ORDER = ["C", "B", "A", "E", "F", "D"]


def _save_main_case(path: Path) -> None:
    save(
        [
            Task(1, "A", due=NOV_2, priority=Priority.LOW),
            Task(2, "B", due=NOV_1, priority=Priority.LOW),
            Task(3, "C", due=NOV_1, priority=Priority.CRITICAL),
            _done(4, "D", OCT_10),
            Task(5, "E", due=NOV_3, status=Status.IN_PROGRESS),
            _done(6, "F", OCT_5),
        ],
        path,
    )


def test_list_all_shows_current_tasks_then_done_ones_by_date_completed(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    _save_main_case(project)

    exit_code = main(["list", "--all"])

    assert exit_code == 0
    assert _listed_names(capsys) == MAIN_CASE_ORDER


def test_list_all_orders_done_tasks_with_one_date_completed_by_id(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    # Stored higher ID first, so the file order would give the other answer.
    save([_done(2, "second", OCT_5), _done(1, "first", OCT_5)], project)

    main(["list", "--all"])

    assert _listed_names(capsys) == ["first", "second"]


def test_list_all_orders_done_tasks_completed_on_one_day_by_the_time(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    # The lower ID finished later, so the ID tie-break would give the other answer.
    save([_done(1, "late", OCT_5_EVENING), _done(2, "early", OCT_5_MORNING)], project)

    main(["list", "--all"])

    assert _listed_names(capsys) == ["early", "late"]


def test_list_all_reports_a_done_task_without_a_date_completed_as_one_line(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    # `load` refuses such a record, so the broken task is handed over directly. It
    # stands for a rule `Task` breaks one day, and the sort must not hide it.
    broken = Task(7, "broken")
    broken.status = Status.DONE
    monkeypatch.setattr("task_tracker.cli.load", lambda _path: [broken])

    exit_code = main(["list", "--all"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "task 7")


def test_list_without_all_ignores_a_done_task_without_a_date_completed(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    # The same broken task, but only `--all` sorts the done tasks (M8). Plain `list`
    # must neither fail on it nor show it, so the check that raises stays behind
    # `--all` when the ordering rules move out of the CLI.
    ghost = Task(5, "ghost")
    ghost.status = Status.DONE
    monkeypatch.setattr("task_tracker.cli.load", lambda _path: [ghost])

    exit_code = main(["list"])

    shown = capsys.readouterr().out
    assert exit_code == 0
    assert shown.startswith("No current tasks in ")
    assert "ghost" not in shown


def test_list_all_puts_done_task_due_first_after_every_current_task(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_done(1, "done", OCT_5, due=OCT_1), Task(2, "open", due=NOV_1)], project)

    main(["list", "--all"])

    assert _listed_names(capsys) == ["open", "done"]


def test_list_all_lists_only_done_tasks_while_plain_list_says_none_current(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_done(1, "old", OCT_5)], project)

    main(["list"])
    plain = capsys.readouterr().out
    main(["list", "--all"])

    assert f"No current tasks in {project}" in plain
    assert _listed_names(capsys) == ["old"]


@pytest.mark.parametrize("flag", ["-a", "--all"])
def test_list_short_and_long_all_flags_show_the_same_order(
    project: Path, capsys: pytest.CaptureFixture[str], flag: str
):
    _save_main_case(project)

    main(["list", flag])

    assert _listed_names(capsys) == MAIN_CASE_ORDER


@pytest.mark.parametrize("stored", [None, []], ids=["no file", "empty file"])
def test_list_all_with_no_tasks_says_no_tasks_and_names_the_file(
    project: Path, capsys: pytest.CaptureFixture[str], stored: list[Task] | None
):
    if stored is not None:
        save(stored, project)

    exit_code = main(["list", "--all"])

    out = capsys.readouterr().out
    assert exit_code == 0
    assert out == f"No tasks in {project}\n"
    assert "+" not in out


def test_list_shows_current_tasks_by_due_date_then_priority(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    _save_main_case(project)

    exit_code = main(["list"])

    assert exit_code == 0
    assert _listed_names(capsys) == ["C", "B", "A", "E"]


def test_list_puts_the_highest_priority_first_not_the_alphabetical_one(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    # As strings these sort CRITICAL, HIGH, LOW, MEDIUM, and they are stored in
    # the opposite of the order expected.
    save(
        [
            Task(1, "LOW", due=NOV_1, priority=Priority.LOW),
            Task(2, "MEDIUM", due=NOV_1, priority=Priority.MEDIUM),
            Task(3, "HIGH", due=NOV_1, priority=Priority.HIGH),
            Task(4, "CRITICAL", due=NOV_1, priority=Priority.CRITICAL),
        ],
        project,
    )

    main(["list"])

    assert _listed_names(capsys) == ["CRITICAL", "HIGH", "MEDIUM", "LOW"]


def test_list_puts_a_task_with_no_due_date_after_one_that_has_one(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save(
        [
            Task(1, "undated", priority=Priority.MEDIUM),
            Task(2, "dated", due=NOV_1, priority=Priority.LOW),
        ],
        project,
    )

    main(["list"])

    assert _listed_names(capsys) == ["dated", "undated"]


def test_list_orders_tasks_with_no_due_date_by_priority(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save(
        [
            Task(1, "low", priority=Priority.LOW),
            Task(2, "high", priority=Priority.HIGH),
        ],
        project,
    )

    main(["list"])

    assert _listed_names(capsys) == ["high", "low"]


def test_list_orders_equal_tasks_by_id_whatever_order_the_file_holds_them(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save(
        [
            Task(2, "second", due=NOV_1, priority=Priority.HIGH),
            Task(1, "first", due=NOV_1, priority=Priority.HIGH),
        ],
        project,
    )

    main(["list"])

    assert _listed_names(capsys) == ["first", "second"]


def test_list_prints_six_column_rows_with_dates_and_whole_names(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save(
        [
            Task(3, "Walk dog"),
            Task(
                7,
                "Pay rent",
                due=NOV_2,
                priority=Priority.HIGH,
                status=Status.IN_PROGRESS,
            ),
        ],
        project,
    )

    main(["list"])

    captured = capsys.readouterr()
    assert _table_rows(captured.out) == [
        ["7", "IN_PROGRESS", "HIGH", "2026-11-02T00:00:00", "-", "Pay rent"],
        ["3", "TO_DO", "LOW", "-", "-", "Walk dog"],
    ]


def test_list_all_shows_the_completion_date_in_an_exact_table(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "x", date_completed=OCT_5_MORNING)], project)

    exit_code = main(["list", "--all"])

    assert exit_code == 0
    assert capsys.readouterr().out == (
        "+----+--------+----------+-----+---------------------+------+\n"
        "| ID | STATUS | PRIORITY | DUE | COMPLETED           | NAME |\n"
        "+----+--------+----------+-----+---------------------+------+\n"
        "|  1 | DONE   | LOW      | -   | 2026-10-05T09:00:00 | x    |\n"
        "+----+--------+----------+-----+---------------------+------+\n"
    )


def test_list_expands_every_line_for_a_long_multiword_name_without_truncating_it(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([Task(1, "short"), Task(2, "A long multiword name that stays whole")], project)

    main(["list"])

    lines = capsys.readouterr().out.splitlines()
    assert _table_rows("\n".join(lines)) == [
        ["1", "TO_DO", "LOW", "-", "-", "short"],
        ["2", "TO_DO", "LOW", "-", "-", "A long multiword name that stays whole"],
    ]
    assert {len(line) for line in lines} == {len(lines[0])}


def test_plain_list_and_list_all_use_the_same_six_headers(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([Task(1, "open"), _done(2, "done", OCT_5)], project)

    main(["list"])
    plain = capsys.readouterr().out
    main(["list", "--all"])
    everything = capsys.readouterr().out

    plain_lines = plain.splitlines()
    all_lines = everything.splitlines()
    assert len(plain_lines) > 1 and len(all_lines) > 1
    plain_headers = [cell.strip() for cell in plain_lines[1].split("|")[1:-1]]
    all_headers = [cell.strip() for cell in all_lines[1].split("|")[1:-1]]
    assert (
        plain_headers
        == all_headers
        == [
            "ID",
            "STATUS",
            "PRIORITY",
            "DUE",
            "COMPLETED",
            "NAME",
        ]
    )


@pytest.mark.parametrize(
    "stored",
    [[], [Task(1, "done", status=Status.DONE)]],
    ids=["no file", "only done tasks"],
)
def test_list_with_nothing_current_says_so_and_names_the_file_it_read(
    project: Path, capsys: pytest.CaptureFixture[str], stored: list[Task]
):
    # A second list started from a subdirectory explains itself (D2).
    if stored:
        save(stored, project)

    exit_code = main(["list"])

    out = capsys.readouterr().out
    assert exit_code == 0
    assert "No current tasks" in out
    assert str(project) in out
    assert "+" not in out


@pytest.mark.parametrize(
    "argv", [["list"], ["list", "--all"]], ids=["list", "list-all"]
)
def test_list_does_not_show_descriptions(
    project: Path, capsys: pytest.CaptureFixture[str], argv: list[str]
):
    save(
        [
            _stored(1, "Open", description="not in the table"),
            _stored(2, "Closed", description="not in the table", date_completed=OCT_5),
        ],
        project,
    )

    exit_code = main(argv)

    output = capsys.readouterr().out
    header = [cell.strip() for cell in output.splitlines()[1].split("|")[1:-1]]
    assert exit_code == 0
    assert "not in the table" not in output
    assert header == ["ID", "STATUS", "PRIORITY", "DUE", "COMPLETED", "NAME"]
    assert {len(row) for row in _table_rows(output)} == {6}


# --- M16 (#62): the JSON representation of the same selection ---


@pytest.mark.parametrize(
    ("flag", "expected_ids"),
    [
        ([], [3, 2, 1, 5]),
        (["--all"], [3, 2, 1, 5, 6, 4]),
        (["-a"], [3, 2, 1, 5, 6, 4]),
    ],
    ids=["plain", "long-all", "short-all"],
)
def test_list_json_ids_match_the_table_selection(
    project: Path,
    capsys: pytest.CaptureFixture[str],
    flag: list[str],
    expected_ids: list[int],
):
    _save_main_case(project)

    exit_code = main(["list", "--json", *flag])
    json_run = capsys.readouterr()
    main(["list", *flag])
    table_run = capsys.readouterr()

    assert exit_code == 0
    assert json_run.err == ""
    assert [task["id"] for task in json.loads(json_run.out)] == expected_ids
    assert [int(row[0]) for row in _table_rows(table_run.out)] == expected_ids


@pytest.mark.parametrize(
    "stored",
    [None, [], [_done(1, "old", OCT_5)]],
    ids=["no file", "empty file", "only done tasks"],
)
def test_list_json_with_nothing_selected_is_an_empty_array_and_changes_no_file(
    project: Path, capsys: pytest.CaptureFixture[str], stored: list[Task] | None
):
    before: bytes | None = None
    if stored is not None:
        save(stored, project)
        before = project.read_bytes()

    exit_code = main(["list", "--json"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.out == "[]\n"
    assert captured.err == ""
    if stored is None:
        assert not project.exists()
    else:
        assert project.read_bytes() == before


def test_list_json_carries_every_field_with_independently_written_values(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save(
        [
            _stored(
                1,
                "Buy milk",
                description="Two liters, semi-skimmed",
                priority=Priority.HIGH,
                due=NOV_2,
                date_completed=OCT_5_MORNING,
            )
        ],
        project,
    )

    exit_code = main(["list", "--all", "--json"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert json.loads(captured.out) == [
        {
            "id": 1,
            "name": "Buy milk",
            "description": "Two liters, semi-skimmed",
            "created": "2026-10-01T09:00:00",
            "updated": "2026-10-01T09:00:00",
            "due": "2026-11-02T00:00:00",
            "date_completed": "2026-10-05T09:00:00",
            "status": "DONE",
            "priority": "HIGH",
            "start": "2026-10-01T09:00:00",
            "stop": "2026-10-01T09:00:00",
        }
    ]


def test_list_json_supplies_an_empty_description_for_a_legacy_record_without_rewriting(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk")], project)
    records = json.loads(project.read_text(encoding="utf-8"))
    del records[0]["description"]
    project.write_text(json.dumps(records, indent=2), encoding="utf-8")
    before = project.read_bytes()

    exit_code = main(["list", "--json"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert json.loads(captured.out)[0]["description"] == ""
    assert project.read_bytes() == before


def test_list_json_stops_at_a_later_invalid_record_with_the_existing_diagnostic(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "first")], project)
    records = json.loads(project.read_text(encoding="utf-8"))
    records.append({"id": 2, "name": "second"})
    project.write_text(json.dumps(records, indent=2), encoding="utf-8")

    exit_code = main(["list", "--json"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "record 2")


def test_list_json_reports_missing_dates_as_null(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Open"), _done(2, "Done", OCT_5)], project)

    exit_code = main(["list", "--all", "--json"])
    captured = capsys.readouterr()

    assert exit_code == 0
    documents = json.loads(captured.out)
    assert [task["id"] for task in documents] == [1, 2]
    # A missing due date or completion date is the JSON null under a present
    # key — not "" and not an absent key — as README.md promises scripts (#62).
    assert documents[0]["due"] is None
    assert documents[0]["date_completed"] is None
    assert documents[1]["due"] is None
    assert documents[1]["date_completed"] == "2026-10-05T00:00:00"
