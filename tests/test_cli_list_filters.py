"""Tests for the list command's filters: --priority, --status, --due-before,
and --search, combined with AND (M15, issue #61)."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import json
from datetime import datetime
from pathlib import Path

import pytest
from helpers import (
    NOV_1,
    NOV_2,
    OCT_1,
    OCT_5,
    OCT_10,
    _done,
    _listed_names,
    _stored,
    _table_rows,
    _top_level_subcommand_line,
)

from task_tracker import main
from task_tracker.domain.priority import Priority
from task_tracker.domain.status import Status
from task_tracker.domain.task import Task
from task_tracker.infrastructure.storage import save

# D6 chose naive local time on purpose, so DTZ001 does not apply to these values.
NOV_1_MORNING = datetime(2026, 11, 1, 9, 0)  # noqa: DTZ001


def _save_filter_case(path: Path) -> None:
    # `_done` takes no priority, so the done HIGH task is built with `_stored`.
    save(
        [
            Task(1, "Buy milk", due=NOV_1, priority=Priority.HIGH),
            Task(2, "Pay rent", due=NOV_2, description="weekly transfer"),
            Task(
                3,
                "Buy bread",
                due=NOV_1,
                priority=Priority.CRITICAL,
                status=Status.IN_PROGRESS,
            ),
            _done(4, "File taxes", OCT_5, due=OCT_1),
            _stored(5, "Renew passport", date_completed=OCT_10, priority=Priority.HIGH),
        ],
        path,
    )


# The usual order of the fixture: Buy bread, Buy milk, Pay rent current and
# File taxes, Renew passport done.


def _list_filter_case(
    project: Path,
    capsys: pytest.CaptureFixture[str],
    argv: list[str],
    expected: list[str],
) -> None:
    # Seed the fixture, run `list` with `argv`, and check exit 0 and the names.
    _save_filter_case(project)

    exit_code = main(["list", *argv])

    assert exit_code == 0
    assert _listed_names(capsys) == expected


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["--priority", "HIGH"], ["Buy milk"]),
        (["--priority", "HIGH", "--all"], ["Buy milk", "Renew passport"]),
        (["--priority", "CRITICAL"], ["Buy bread"]),
    ],
    ids=["high", "high-all", "critical"],
)
def test_list_priority_filter_keeps_the_usual_order(
    project: Path,
    capsys: pytest.CaptureFixture[str],
    argv: list[str],
    expected: list[str],
):
    _list_filter_case(project, capsys, argv, expected)


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["--status", "DONE"], ["File taxes", "Renew passport"]),
        (["--status", "IN_PROGRESS"], ["Buy bread"]),
        (["--status", "TO_DO", "--all"], ["Buy milk", "Pay rent"]),
    ],
    ids=["done-implies-all", "in-progress", "to-do-all-excludes-done"],
)
def test_list_status_done_implies_all(
    project: Path,
    capsys: pytest.CaptureFixture[str],
    argv: list[str],
    expected: list[str],
):
    _list_filter_case(project, capsys, argv, expected)


def test_list_due_before_is_strict_at_date_and_time_precision(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save(
        [
            Task(1, "midnight", due=NOV_1),
            Task(2, "morning", due=NOV_1_MORNING),
            Task(3, "undated"),
        ],
        project,
    )

    main(["list", "--due-before", "2026-11-01"])
    assert capsys.readouterr().out == f"No matching tasks in {project}\n"

    main(["list", "--due-before", "2026-11-01T00:00:01"])
    assert _listed_names(capsys) == ["midnight"]

    main(["list", "--due-before", "2026-11-01T10:00:00"])
    assert _listed_names(capsys) == ["midnight", "morning"]

    # On the fixture the bound applies to the done half too, and the undated
    # done task stays out.
    _save_filter_case(project)

    main(["list", "--due-before", "2026-11-02", "--all"])
    assert _listed_names(capsys) == ["Buy bread", "Buy milk", "File taxes"]


def test_list_due_before_accepts_past_dates(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    # The `add`-only today rule must not leak into the filter.
    save([_stored(1, "Overdue", due=OCT_5)], project)

    exit_code = main(["list", "--due-before", "2026-11-01"])

    assert exit_code == 0
    assert _listed_names(capsys) == ["Overdue"]


def test_list_search_ignores_case_and_matches_descriptions(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    _save_filter_case(project)

    main(["list", "--search", "BUY"])
    assert _listed_names(capsys) == ["Buy bread", "Buy milk"]

    main(["list", "--search", "transfer"])
    assert _listed_names(capsys) == ["Pay rent"]

    # A done-only hit: the filter matched, but the plain scope hides the done
    # task, so the line names that scope (#61 asks for "a clear line such as").
    main(["list", "--search", "taxes"])
    assert capsys.readouterr().out == f"No matching current tasks in {project}\n"

    main(["list", "--search", "taxes", "--all"])
    assert _listed_names(capsys) == ["File taxes"]


def test_list_search_casefolds_sharp_s(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    # `lower()` leaves "straße" unfolded, so a lower-only match fails here.
    save([Task(1, "Straße")], project)

    exit_code = main(["list", "--search", "STRASSE"])

    assert exit_code == 0
    assert _listed_names(capsys) == ["Straße"]


def test_list_search_is_a_substring_and_empty_matches_all(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    _save_filter_case(project)

    main(["list", "--search", "uy mil"])
    assert _listed_names(capsys) == ["Buy milk"]

    main(["list", "--search", ""])
    empty_search = _listed_names(capsys)

    main(["list"])
    assert empty_search == _listed_names(capsys)


def test_list_filters_combine_with_and(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    _save_filter_case(project)

    main(
        [
            "list",
            "--search",
            "buy",
            "--priority",
            "HIGH",
            "--due-before",
            "2026-11-02",
        ]
    )
    assert _listed_names(capsys) == ["Buy milk"]

    main(
        [
            "list",
            "--search",
            "buy",
            "--priority",
            "HIGH",
            "--due-before",
            "2026-11-02",
            "--status",
            "IN_PROGRESS",
        ]
    )
    assert capsys.readouterr().out == f"No matching tasks in {project}\n"


@pytest.mark.parametrize(
    "argv",
    [["--search", "zzz"], ["--priority", "CRITICAL", "--status", "DONE"]],
    ids=["search-no-hit", "conflicting-filters"],
)
def test_list_with_no_match_prints_no_matching_tasks_and_exits_zero(
    project: Path, capsys: pytest.CaptureFixture[str], argv: list[str]
):
    _save_filter_case(project)
    before = project.read_bytes()

    exit_code = main(["list", *argv])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert captured.out == f"No matching tasks in {project}\n"
    assert captured.err == ""
    assert project.read_bytes() == before


@pytest.mark.parametrize("stored", [None, []], ids=["no file", "empty file"])
def test_list_filters_on_a_missing_or_empty_file_name_the_file_and_create_nothing(
    project: Path, capsys: pytest.CaptureFixture[str], stored: list[Task] | None
):
    # Empty means `save([], project)`: a 0-byte file is corrupt JSON (exit 1)
    # and belongs to the corrupt-file tests, not here.
    if stored is not None:
        save(stored, project)

    exit_code = main(["list", "--search", "milk"])

    assert exit_code == 0
    assert capsys.readouterr().out == f"No matching tasks in {project}\n"
    if stored is None:
        assert not project.exists()

    if stored is not None:
        # A filter was given, even though it matches everything.
        exit_code = main(["list", "--search", ""])

        assert exit_code == 0
        assert capsys.readouterr().out == f"No matching tasks in {project}\n"


@pytest.mark.parametrize(
    ("argv", "reason"),
    [
        (["--priority", "URGENT"], "invalid choice"),
        (["--status", "BAD"], "invalid choice"),
        (
            ["--due-before", "2026-13-45"],
            "expected YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS",
        ),
        (
            ["--due-before", "2026-11-01T00:00:00Z"],
            "expected YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS",
        ),
        (
            ["--due-before", "yesterday"],
            "expected YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS",
        ),
    ],
    ids=["bad-priority", "bad-status", "bad-month", "utc-offset", "not-a-date"],
)
def test_list_bad_filter_values_exit_two(
    project: Path, capsys: pytest.CaptureFixture[str], argv: list[str], reason: str
):
    # The reason text is what makes these fail before implementation: today the
    # same argv exits 2 with `unrecognized arguments`, which must not satisfy.
    _save_filter_case(project)
    before = project.read_bytes()

    with pytest.raises(SystemExit) as exit_info:
        main(["list", *argv])

    error = capsys.readouterr().err
    assert exit_info.value.code == 2
    assert argv[0] in error
    assert reason in error
    assert "Traceback" not in error
    assert project.read_bytes() == before


def test_list_bad_value_exits_two_even_on_a_corrupt_file(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    # Parsing precedes any file access: the bad value exits 2, not the exit 1
    # a corrupt file alone gives.
    project.write_text("not json", encoding="utf-8")

    with pytest.raises(SystemExit) as exit_info:
        main(["list", "--priority", "URGENT"])

    error = capsys.readouterr().err
    assert exit_info.value.code == 2
    assert "invalid choice" in error
    assert project.read_text(encoding="utf-8") == "not json"


def test_list_filter_labels_are_case_insensitive(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    _save_filter_case(project)

    main(["list", "--priority", "hIgH"])
    mixed_priority = capsys.readouterr().out

    main(["list", "--priority", "HIGH"])
    assert mixed_priority == capsys.readouterr().out

    main(["list", "--status", "dOnE"])
    mixed_status = capsys.readouterr().out

    main(["list", "--status", "DONE"])
    assert mixed_status == capsys.readouterr().out


@pytest.mark.parametrize(
    "argv",
    [
        ["--priority", "HIGH", "--priority", "LOW"],
        ["--status", "TO_DO", "--status", "DONE"],
        ["--due-before", "2026-11-01", "--due-before", "2026-11-02"],
        ["--search", "buy", "--search", "milk"],
        ["--priority", "HIGH", "--priority", "HIGH"],
        ["--search", "", "--search", ""],
    ],
    ids=[
        "priority",
        "status",
        "due-before",
        "search",
        "same-priority",
        "same-empty-search",
    ],
)
def test_list_filter_options_cannot_repeat(
    project: Path, capsys: pytest.CaptureFixture[str], argv: list[str]
):
    # A repeated option is a bad value even when both values are identical.
    _save_filter_case(project)

    with pytest.raises(SystemExit) as exit_info:
        main(["list", *argv])

    assert exit_info.value.code == 2
    assert "only once" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("long_form", "short_form", "value"),
    [
        ("--priority", "-p", "HIGH"),
        ("--status", "-s", "DONE"),
        ("--due-before", "-D", "2026-11-02"),
        ("--search", "-S", "buy"),
    ],
    ids=["priority", "status", "due-before", "search"],
)
def test_list_short_and_long_filter_forms_match(
    project: Path,
    capsys: pytest.CaptureFixture[str],
    long_form: str,
    short_form: str,
    value: str,
):
    _save_filter_case(project)

    main(["list", long_form, value])
    long_output = capsys.readouterr().out

    main(["list", short_form, value])
    assert long_output == capsys.readouterr().out


def test_list_due_abbreviates_due_before(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    # argparse's default abbreviation: on `list`, `--due` uniquely abbreviates
    # `--due-before`, and that is accepted (documented, not special-cased).
    _save_filter_case(project)

    main(["list", "--due", "2026-11-02"])
    abbreviated = capsys.readouterr().out

    main(["list", "--due-before", "2026-11-02"])
    assert abbreviated == capsys.readouterr().out


def test_list_ambiguous_abbreviation_exits_two(capsys: pytest.CaptureFixture[str]):
    # `--s` could match `--status` or `--search`: argparse refuses it, exit 2.
    # Parsing precedes any file access, so no list file is needed here.
    with pytest.raises(SystemExit) as exit_info:
        main(["list", "--s", "x"])

    assert exit_info.value.code == 2
    assert "ambiguous" in capsys.readouterr().err


def test_list_help_lists_the_four_filter_options(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    # A wide terminal keeps the explanations on one line. The rows come after
    # the usage block, which wraps onto lines that can start with an option's
    # name too, so only the body after it is searched.
    monkeypatch.setenv("COLUMNS", "200")

    with pytest.raises(SystemExit) as exit_info:
        main(["list", "--help"])

    lines = capsys.readouterr().out.splitlines()
    body = " ".join(" ".join(lines[lines.index("") + 1 :]).split())
    assert exit_info.value.code == 0
    for option in ["--priority", "--status", "--due-before", "--search"]:
        assert option in body


def test_the_top_level_help_says_list_can_be_narrowed(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    # The one-line description the top-level help prints is the first thing a
    # reader sees, so it names the filters as it names --all (the M4 precedent).
    list_line = _top_level_subcommand_line(capsys, monkeypatch, "list")

    assert "filters" in list_line


# --- #61/#62 parity: the filters and `--json` through the combined parser ---


@pytest.mark.parametrize(
    "argv",
    [
        ["--search", "buy", "--all"],
        ["--status", "DONE"],
        ["--search", "taxes"],
        ["--search", "taxes", "--all"],
        ["--search", "transfer"],
    ],
    ids=[
        "filter-all",
        "done-selection",
        "done-only-hidden",
        "done-only-all",
        "description-hit",
    ],
)
def test_list_filter_json_reports_the_same_selection_as_the_table(
    project: Path, capsys: pytest.CaptureFixture[str], argv: list[str]
):
    # The M16 plan deferred this check until #61's filters landed on develop;
    # they landed with PR #73, and the combined parser gets the parity run:
    # the same argv through `--json` and through the table must report the
    # same IDs in the same order, the done-only scopes included.
    _save_filter_case(project)

    exit_code = main(["list", *argv, "--json"])
    json_run = capsys.readouterr()
    main(["list", *argv])
    table_run = capsys.readouterr()

    assert exit_code == 0
    assert json_run.err == ""
    assert table_run.err == ""
    json_ids = [task["id"] for task in json.loads(json_run.out)]
    table_ids = [int(row[0]) for row in _table_rows(table_run.out)]
    assert json_ids == table_ids


def test_list_filter_with_no_match_reports_an_empty_json_array(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    # A no-match query parses as `[]` for scripts, while the human line names
    # the filter (#62: an empty result is `[]`, not a sentence).
    _save_filter_case(project)

    exit_code = main(["list", "--search", "zzz", "--json"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.out == "[]\n"
    assert captured.err == ""
