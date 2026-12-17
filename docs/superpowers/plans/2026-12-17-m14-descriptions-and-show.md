# M14 Task Descriptions and Show Command Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let users set, change, clear, and read unlimited multiline task descriptions, and let them inspect every field of one task with `show ID`.

**Architecture:** Extend the existing `Task.update` domain operation so description changes retain the established validation, timestamp, rollback, and no-op behavior. Wire `add`, `update`, and `done` through the existing argparse namespaces and lock seams. Add a read-only `show` handler in `cli.py` that returns eleven labeled lines to the existing terminal-safety pipeline; keep the six-column `list` renderer unchanged. Treat only an omitted stored `description` as the legacy default `""`, while continuing to reject every other missing field and all unknown fields.

**Tech Stack:** Python 3.14 standard library (argparse, dataclasses, datetime, JSON), pytest/pytest-cov, uv, ruff, pyright, Markdown, GitHub CLI.

**Spec:** GitHub issue #60 and the four owner decisions made on 2026-12-17.

## Global Constraints

- Work on `feature/m14-descriptions-and-show` from current `develop`; no direct commits to `main` or `develop` and no co-author or AI-generation tags.
- Add the M14 `TODO.md` entry before product code. Prepend `SUMMARY.md` before every commit and keep each commit atomic and test-passing.
- Runtime dependencies remain `[]`; commands remain in `src/task_tracker/cli.py`, and the domain → infrastructure → CLI dependency direction remains enforced.
- `--description` and `-m` work on both `add` and `update`. `--clear-description` is long-only and mutually exclusive with both description spellings on `update`.
- Descriptions have no length limit, may be empty or multiline, and retain their text exactly; existing UTF-8 validation still applies. `show` escapes control characters, line breaks, bidi controls, and stream-unencodable characters through `_printable`.
- `list` and `list --all` retain exactly six columns: ID, Status, Priority, Due, Completed, and Name. Descriptions appear through `show`.
- `start` and `stop` remain model-only fields with no setters; `show` displays their stored values because it displays every field.
- `show ID` prints `ID`, `Name`, `Description`, `Created`, `Updated`, `Due`, `Completed`, `Status`, `Priority`, `Start`, and `Stop`, in that order, one `Label: value` line each. Missing `Due` and `Completed` values print `-`; an empty description prints an empty value.
- A missing task for `show` prints exactly `task-tracker: error: No task with ID n` on standard error and exits 1. Other commands retain their lowercase error wording.
- An unchanged description produces `No change to task ID: NAME`, leaves `updated` unchanged, and performs no save. Read commands never save or take the write lock.
- A stored record with no `description` key loads with `description == ""` without rewriting the file. All other fields remain required.
- Work failing-first: observe each new behavior test fail for the expected reason before implementation. Keep total coverage at least 95%.
- Update `README.md`, `docs/user-guide.md`, `docs/implementation-plan.md`, `CLAUDE.md`, `ARCHITECTURE.md`, and issue #60 together. Leave the issue open until the implementation PR merges.

## Review Focus

1. **Sentinel semantics:** `description=None` means “not supplied” to `Task.update`; the CLI clears with `""`. Do not reuse the datetime sentinel or make `None` a stored description.
2. **Namespace completeness:** `done` shares `_update`, so it must default `description=None` and `clear_description=False` or every `done` invocation will fail in `_changes`.
3. **No-op proof:** a no-op test must use nonstandard JSON indentation so an accidental rewrite cannot produce the expected bytes by coincidence.
4. **One-line safety:** returning description text as one element in the handler’s line list lets `_show` and `_say` escape its embedded newline; printing description text directly would bypass that protection.
5. **Legacy-only default:** default only a missing `description`, before the existing missing/unknown field checks. Do not make every missing field optional and do not mutate the caller’s record.
6. **Exact error contract:** `find` intentionally says `no task`; `_show_task` translates only its missing-task exception to issue #60’s capitalized `No task` wording without catching load errors.

---

### Task 1: Support Description Updates and Legacy Stored Records

**Files:**

- Modify: `src/task_tracker/domain/task.py:106-174`
- Modify: `tests/test_task.py:362-385,598-774`
- Modify: `tests/test_storage.py:148-176`
- Modify: `TODO.md`
- Modify: `SUMMARY.md`
- Include this plan in the first commit.

**Interfaces:**

- Consumes: the existing `Task.restore(record: Mapping[str, Any]) -> Self`, `Task.update(...) -> bool`, `load(path: Path) -> list[Task]`, and test helpers `stored`, `original_task`, and `a_record`.
- Produces: `Task.update(description: str | None = None, ...) -> bool`, where omitted/`None` preserves the description and another string replaces it; `Task.restore` accepts exactly one optional legacy key, `description`, defaulting it to `""`.

- [ ] **Step 1: Confirm the branch and milestone record**

Confirm the current branch is `feature/m14-descriptions-and-show` and `TODO.md` starts with `## [2026-12-17] Feature: M14 task descriptions and show command`, containing Objective, Approach, Tests, and Risks & Trade-offs sections. The planning commit has already created the branch, recorded the four owner decisions, legacy-file compatibility, exact `show` output/error contract, and the requirement to update issue #60 and open a draft PR into `develop`.

- [ ] **Step 2: Write failing domain and storage tests**

In `tests/test_task.py`, add these tests beside the existing restore and update tests:

```python
def test_restore_defaults_only_a_missing_description_to_empty():
    record = stored()
    del record["description"]

    task = Task.restore(record)

    assert task.description == ""


@pytest.mark.usefixtures("readings")
def test_update_changes_description_and_stamps_updated():
    task = original_task(description="old")
    before = asdict(task)

    assert task.update(description="First line\nSecond line") is True
    assert asdict(task) == before | {
        "description": "First line\nSecond line",
        "updated": FIRST_READING,
    }


@pytest.mark.usefixtures("readings")
def test_update_with_the_same_description_changes_nothing():
    task = original_task(description="same")
    before = asdict(task)

    assert task.update(description="same") is False
    assert asdict(task) == before
```

Change the existing per-field restore parametrization so `description` is no longer expected to be required, and update its comment to say every field except the legacy description is required:

```python
@pytest.mark.parametrize("field_name", list(stored().keys() - {"description"}))
def test_restore_requires_each_field_in_turn(field_name: str):
```

Remove `"description"` from the existing `test_update_has_no_parameter_for_a_field_the_model_owns` parameter list, leaving `id`, `created`, `updated`, `start`, and `stop`.

In `tests/test_storage.py`, add a real-file compatibility test:

```python
def test_a_record_without_a_description_loads_as_empty_without_a_write(tmp_path: Path):
    path = tmp_path / "tasks.json"
    text = contents(without("description"))
    path.write_text(text, encoding="utf-8")

    loaded = load(path)

    assert loaded[0].description == ""
    assert path.read_text(encoding="utf-8") == text
```

- [ ] **Step 3: Run the focused tests and verify RED**

Run:

```bash
uv run pytest tests/test_task.py tests/test_storage.py -q
```

Expected: `Task.restore` and `load` reject the missing description with `missing field(s): description`; `Task.update(description=...)` raises `TypeError`. Existing missing-field tests for every other field still pass.

- [ ] **Step 4: Implement the narrow legacy default and description update**

At the start of `Task.restore`, before calculating `names` or checking missing fields, add:

```python
if "description" not in record:
    record = {**record, "description": ""}
```

Update the restore docstring to say that a legacy record may omit only `description`, which defaults to empty; every other field remains required and unknown fields remain rejected.

Add `description: str | None = None` immediately after `name` in `Task.update`, and add this assignment beside the existing name assignment:

```python
if description is not None:
    self.description = description
```

Update the `Task.update` docstring so `None` means “not given” for description as well as name, priority, and status. Keep the existing snapshot comparison, normalization, rollback, and timestamp logic unchanged.

- [ ] **Step 5: Run focused tests and verify GREEN**

Run:

```bash
uv run pytest tests/test_task.py tests/test_storage.py -q
```

Expected: all pass. The legacy file remains byte-identical after loading, and every non-description missing field is still rejected.

- [ ] **Step 6: Record and commit**

Prepend `SUMMARY.md` with the legacy-default and update-interface decisions plus the RED/GREEN evidence. Commit `feat(task): update descriptions and read legacy records` with the model, focused tests, `TODO.md`, `SUMMARY.md`, and this plan.

### Task 2: Add Description Options to Add and Update

**Files:**

- Modify: `src/task_tracker/cli.py:23-73,447-524`
- Modify: `tests/helpers.py:81-102`
- Modify: `tests/test_cli_add.py`
- Modify: `tests/test_cli_update.py`
- Modify: `tests/test_cli_done.py`
- Modify: `tests/test_cli_errors.py:81-95`
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: Task 1’s `Task(description=...)` constructor field and `Task.update(description=...)`; existing `_add`, `_update`, `_changes`, `_build_parser`, `_stored`, and shared lock/output paths.
- Produces: `add NAME --description TEXT`, `add NAME -m TEXT`, `update ID --description TEXT`, `update ID -m TEXT`, and `update ID --clear-description`; `done` supplies neutral description defaults to the same `_changes` function.

- [ ] **Step 1: Write failing add and update CLI tests**

Extend `_stored` in `tests/helpers.py` so tests can seed descriptions without changing any other defaults:

```python
def _stored(
    task_id: int,
    name: str,
    *,
    description: str = "",
    priority: Priority = Priority.LOW,
    due: datetime | None = None,
    date_completed: datetime | None = None,
) -> Task:
    record = asdict(Task(task_id, name)) | {
        "description": description,
        "created": OCT_1_NINE,
        "updated": OCT_1_NINE,
        "start": OCT_1_NINE,
        "stop": OCT_1_NINE,
        "priority": priority,
        "status": Status.TO_DO if date_completed is None else Status.DONE,
        "due": due,
        "date_completed": date_completed,
    }
    return Task.restore(record)
```

In `tests/test_cli_add.py`, add:

```python
@pytest.mark.usefixtures("fixed_clock")
@pytest.mark.parametrize("option", ["--description", "-m"])
def test_add_stores_a_multiline_description(project: Path, option: str):
    exit_code = main(["add", "Pay rent", option, "First line\nSecond line"])

    assert exit_code == 0
    assert load(project)[0].description == "First line\nSecond line"


def test_add_with_an_invalid_utf8_description_writes_nothing(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    exit_code = main(["add", "Pay rent", "--description", "bad \udcff"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "description must be valid UTF-8 text")
    assert not project.exists()
```

Import `_assert_one_line_error` from `helpers` in that module. Extend the add help test with an assertion that its help text names both `--description` and `-m`.

In `tests/test_cli_update.py`, add the long/short pair `(["--description", "Details"], ["-m", "Details"])` to `test_each_short_option_leaves_the_same_file_as_its_long_form`, and add these focused cases:

```python
@pytest.mark.usefixtures("fixed_clock")
def test_clear_description_removes_it(project: Path):
    save([_stored(1, "Buy milk", description="Details")], project)

    exit_code = main(["update", "1", "--clear-description"])

    assert exit_code == 0
    assert load(project)[0].description == ""


def test_description_and_clear_description_together_exit_2_without_a_write(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk", description="Details")], project)
    before = project.read_bytes()

    with pytest.raises(SystemExit) as exit_info:
        main(["update", "1", "--description", "New", "--clear-description"])

    assert exit_info.value.code == 2
    assert "not allowed with" in capsys.readouterr().err
    assert project.read_bytes() == before


@pytest.mark.usefixtures("fixed_clock")
@pytest.mark.parametrize(
    ("stored_description", "option"),
    [("Same", ["--description", "Same"]), ("", ["--clear-description"])],
    ids=["same-text", "already-clear"],
)
def test_an_unchanged_description_preserves_the_file_byte_for_byte(
    project: Path,
    capsys: pytest.CaptureFixture[str],
    stored_description: str,
    option: list[str],
):
    save([_stored(1, "Buy milk", description=stored_description)], project)
    before = _rewrite_by_hand(project)

    exit_code = main(["update", "1", *option])

    assert exit_code == 0
    assert capsys.readouterr().out == "No change to task 1: Buy milk\n"
    assert project.read_bytes() == before
```

Update the test-local `NOTHING_TO_UPDATE` expectation to end with `--description, --clear-description`, and extend the update help parameter list with `--description` / `new task description` and `--clear-description` / `remove the description`. Add a `done 1` behavior test that seeds a description and proves completion preserves it; this catches missing namespace defaults through the real shared handler.

- [ ] **Step 2: Run the focused command tests and verify RED**

Run:

```bash
uv run pytest tests/test_cli_add.py tests/test_cli_update.py tests/test_cli_done.py tests/test_cli_errors.py -q
```

Expected: argparse rejects the new description options; the no-option message and help assertions fail. Existing add, update, and done behavior remains green.

- [ ] **Step 3: Implement parser and namespace wiring**

In `_add`, pass `description=args.description` to `Task`. In `_changes`, include `args.description` in the initial `given` dictionary, then add clear handling after the existing due handling:

```python
if args.description is not None:
    changes["description"] = args.description
elif args.clear_description:
    changes["description"] = ""
```

Change `_NOTHING_TO_UPDATE` to:

```python
_NOTHING_TO_UPDATE = (
    "nothing to update: give at least one of --name, --priority, --status, --due, "
    "--clear-due, --description, --clear-description"
)
```

In `_build_parser`, add to `add`:

```python
add.add_argument(
    "--description",
    "-m",
    default="",
    help="task description; may contain line breaks",
)
```

Add a second mutually exclusive group to `update`, independently of the due group:

```python
description = update.add_mutually_exclusive_group()
description.add_argument(
    "--description",
    "-m",
    help="new task description; may contain line breaks",
)
description.add_argument(
    "--clear-description",
    action="store_true",
    help="remove the description (cannot be used with --description)",
)
```

Add `description=None` and `clear_description=False` to `done.set_defaults`. Do not change `_update`, its lock scope, or the save/no-op branches.

- [ ] **Step 4: Run focused tests and verify GREEN**

Repeat Step 2, then run:

```bash
uv run pytest tests/test_cli_concurrency.py tests/test_cli_location.py -q
```

Expected: all pass. Both description spellings store identical files, clear writes `""`, contradictory options exit 2 before reading or writing, no-op bytes remain unchanged, and done preserves descriptions under its existing lock behavior.

- [ ] **Step 5: Record and commit**

Prepend `SUMMARY.md` with RED/GREEN evidence and the namespace/default reasoning. Commit `feat(cli): set and clear task descriptions` with every file named in this task and `SUMMARY.md`.

### Task 3: Add the Read-Only Show Command

**Files:**

- Modify: `src/task_tracker/cli.py:109-175,475-528`
- Create: `tests/test_cli_show.py`
- Modify: `tests/test_cli_list.py`
- Modify: `tests/test_cli_location.py:460-496`
- Modify: `tests/test_cli_errors.py:19-45,98-111`
- Modify: `tests/test_cli_output.py:95-146`
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: `find(tasks, id)`, `load(path)`, `_task_id`, `_show(lines, prog)`, `_printable`, and the `_stored` description support from Task 2.
- Produces: `_show_task(args: argparse.Namespace, path: Path) -> list[str]` and `show ID`, returning eleven labeled lines without saving or locking.

- [ ] **Step 1: Write failing show behavior and integration tests**

Create `tests/test_cli_show.py` with imports matching the other command modules and these tests:

```python
"""Tests for the show command (M14)."""

# pylint: disable=missing-function-docstring

from pathlib import Path

import pytest
from helpers import (
    BAD_ID_CASES,
    NOV_1,
    OCT_5,
    _stored,
)

from task_tracker import main
from task_tracker.domain.priority import Priority
from task_tracker.infrastructure.storage import save


def test_show_prints_every_field_and_escapes_description_text(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save(
        [
            _stored(
                1,
                "Pay rent",
                description="First line\nSecond \x1b[2J \u202e",
                priority=Priority.HIGH,
                due=NOV_1,
                date_completed=OCT_5,
            )
        ],
        project,
    )

    exit_code = main(["show", "1"])

    assert exit_code == 0
    assert capsys.readouterr().out == (
        "ID: 1\n"
        "Name: Pay rent\n"
        "Description: First line\\nSecond \\x1b[2J \\u202e\n"
        "Created: 2026-10-01T09:00:00\n"
        "Updated: 2026-10-01T09:00:00\n"
        "Due: 2026-11-01T00:00:00\n"
        "Completed: 2026-10-05T00:00:00\n"
        "Status: DONE\n"
        "Priority: HIGH\n"
        "Start: 2026-10-01T09:00:00\n"
        "Stop: 2026-10-01T09:00:00\n"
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

    assert exit_code == 1
    assert capsys.readouterr().out == ""
    assert capsys.readouterr().err == "task-tracker: error: No task with ID 99\n"
    assert project.read_bytes() == before


@pytest.mark.parametrize(
    "id_text",
    [text for _, text in BAD_ID_CASES],
    ids=[name for name, _ in BAD_ID_CASES],
)
def test_show_rejects_a_bad_id_without_a_write(
    project: Path, capsys: pytest.CaptureFixture[str], id_text: str
):
    save([_stored(1, "Buy milk")], project)
    before = project.read_bytes()

    with pytest.raises(SystemExit) as exit_info:
        main(["show", id_text])

    assert exit_info.value.code == 2
    assert "whole number" in capsys.readouterr().err.splitlines()[-1]
    assert project.read_bytes() == before


def test_show_help_explains_the_id(capsys: pytest.CaptureFixture[str]):
    with pytest.raises(SystemExit) as exit_info:
        main(["show", "--help"])

    assert exit_info.value.code == 0
    assert "ID of the task to show" in capsys.readouterr().out
```

Add `["show", "1"]` to the corrupt-file and directory-at-list-path parameter lists in `test_cli_errors.py`. Add a chosen-list test that runs `[ *options, "show", "1" ]`, asserts exit 0 and `Name: Chosen`, and asserts `Name: Project` is absent. Add `(["show", "1"], ["first"])` to the read-only-descriptor and closed-standard-output parameter list in `test_cli_output.py`; show must have the same output-failure behavior as list. In `test_cli_list.py`, seed a task with `description="not in the table"` and assert that text is absent while the six existing headers remain exact.

- [ ] **Step 2: Run show and integration tests and verify RED**

Run:

```bash
uv run pytest tests/test_cli_show.py tests/test_cli_list.py tests/test_cli_location.py tests/test_cli_errors.py tests/test_cli_output.py -q
```

Expected: argparse rejects `show` as an invalid command, so the new command cases fail; existing list/output cases remain valid. No missing-import or fixture error is an acceptable RED.

- [ ] **Step 3: Implement the renderer and parser entry**

Add this handler beside the other command handlers in `cli.py`:

```python
def _show_task(args: argparse.Namespace, path: Path) -> list[str]:
    """Return every stored field of one task, one labeled line per field."""
    tasks = load(path)
    try:
        task = find(tasks, args.id)
    except ValueError:
        raise ValueError(f"No task with ID {args.id}") from None
    return [
        f"ID: {task.id}",
        f"Name: {task.name}",
        f"Description: {task.description}",
        f"Created: {task.created.isoformat()}",
        f"Updated: {task.updated.isoformat()}",
        f"Due: {task.due.isoformat() if task.due else '-'}",
        f"Completed: {task.date_completed.isoformat() if task.date_completed else '-'}",
        f"Status: {task.status.value}",
        f"Priority: {task.priority.value}",
        f"Start: {task.start.isoformat()}",
        f"Stop: {task.stop.isoformat()}",
    ]
```

Register the command after `list` and before `update`:

```python
show = commands.add_parser("show", help="show every field of one task")
show.add_argument("id", type=_task_id, help="ID of the task to show")
show.set_defaults(run=_show_task)
```

Do not pre-escape fields in `_show_task`: `main` already returns its lines through `_show`, which applies `_printable` to each line and owns stream failures. Do not add `locked` or `save` to this handler.

- [ ] **Step 4: Run focused tests and verify GREEN**

Repeat Step 2. Expected: all pass, including exact eleven-line output, literal `\\n` / `\\x1b` / `\\u202e` description escapes, capitalized missing-task error, six-column list output without descriptions, chosen-list reads, and existing output-failure behavior.

- [ ] **Step 5: Record and commit**

Prepend `SUMMARY.md` with the renderer/error decisions and RED/GREEN evidence. Commit `feat(cli): show every field of one task` with every file named in this task and `SUMMARY.md`.

### Task 4: Document, Exercise, and Publish the Feature

**Files:**

- Modify: `README.md`
- Modify: `docs/user-guide.md`
- Modify: `docs/implementation-plan.md`
- Modify: `CLAUDE.md:5-22`
- Modify: `ARCHITECTURE.md:28-40,54-61`
- Modify: `SUMMARY.md`
- Update: GitHub issue #60

**Interfaces:**

- Consumes: all behavior from Tasks 1–3 and their passing tests.
- Produces: synchronized user/reference/milestone documentation, an updated issue with resolved decisions and verified acceptance boxes, a pushed feature branch, and a draft PR targeting `develop`.

- [ ] **Step 1: Run failing documentation checks**

Run:

```bash
grep -nF 'task-tracker show 1' README.md
grep -nF -- '--clear-description' README.md
grep -nF 'task-tracker show 1' docs/user-guide.md
grep -nF '### M14.' docs/implementation-plan.md
grep -nF -- '--description' README.md
```

Expected before edits: each new command/section check fails or finds only stale text that does not document the implemented behavior. Add or adjust checks until each missing documentation requirement has a failing-first result.

- [ ] **Step 2: Update all user and project records**

In `README.md`:

- Add description examples to quick start and command reference: `task-tracker add "Pay rent" --description "Due from the shared account"`, `task-tracker update 1 -m "New details"`, `task-tracker update 1 --clear-description`, and `task-tracker show 1`.
- Document that descriptions default to empty, have no length limit, allow line breaks, and are escaped when printed. State that `list` retains six columns and `show` is where descriptions appear.
- Document all eleven `show` labels in order, `-` for absent Due/Completed values, exact `No task with ID n` error and exit 1, read-only/no-lock behavior, and the shared `_task_id` validation.
- Update the update field list, no-option error list, exit-code lists, command count, concurrency wording, and options table. Add `--description` / `-m`; add `--clear-description` with `-` in the short-form column and change “Every option has a long and a short form” to name that exception. Remove the stale claim that update cannot change descriptions.
- State that legacy records missing `description` load as empty and are not rewritten by reads.

In `docs/user-guide.md`, add a description to the add flow, a `show 1` walkthrough, update/clear examples, and a plain-language explanation that multiline text is shown with `\n` escapes. Extend common errors with description/clear mutual exclusion and the show missing-ID behavior.

Append `### M14. Task descriptions and a show command (#60)` to `docs/implementation-plan.md`, linking this plan and issue #60. Tick only acceptance criteria proven by Tasks 1–4 and record the four owner decisions, eleven-line output order, capitalized error, long-only clear option, legacy default, and unchanged no-op/lock architecture. Update the global options constraint to include `--description`/`-m` and the long-only clear exception without rewriting historical M3/M5 decision records.

Update `CLAUDE.md` project state through M14 and issue #60. Update `ARCHITECTURE.md` to name `show` among CLI commands and among read-only commands that take no lock; no layer boundaries change.

- [ ] **Step 3: Verify documentation and real CLI behavior**

Re-run Step 1 and expect all checks to succeed. Check relative Markdown links and scan changed documentation for stale statements that descriptions cannot be changed or that every option has a short form.

In a fresh temporary directory, run the installed-from-checkout entry point through real calls:

```bash
scratch=$(mktemp -d)
cd "$scratch"
uv run --project /Users/rickgoshen/workspaces/python_workspace/task-tracker task-tracker add "Pay rent" -m $'First line\nSecond line'
uv run --project /Users/rickgoshen/workspaces/python_workspace/task-tracker task-tracker show 1
uv run --project /Users/rickgoshen/workspaces/python_workspace/task-tracker task-tracker list
cp tasks.json before.json
uv run --project /Users/rickgoshen/workspaces/python_workspace/task-tracker task-tracker update 1 --description $'First line\nSecond line'
cmp tasks.json before.json
uv run --project /Users/rickgoshen/workspaces/python_workspace/task-tracker task-tracker update 1 --clear-description
uv run --project /Users/rickgoshen/workspaces/python_workspace/task-tracker task-tracker show 1
uv run --project /Users/rickgoshen/workspaces/python_workspace/task-tracker task-tracker show 99
```

Expected: add returns 0; show prints `Description: First line\nSecond line` as one escaped line followed by every other field; list has six columns and no description; the unchanged-description command prints `No change` and leaves bytes unchanged; clear prints `Updated`, followed by `Description: `; missing show prints exactly the capitalized error and returns 1. Also exercise `update 1 --description x --clear-description` and expect argparse exit 2 with no write.

- [ ] **Step 4: Run the complete local quality gate**

From the repository root, run:

```bash
uv run pytest --cov=task_tracker --cov-fail-under=95
uv run ruff check .
uv run ruff format . --check
uv run pyright
uv run pre-commit run --all-files
uvx ruff==0.15.17 format --config .github/linters/.ruff.toml --check
```

Expected: every command passes and total coverage remains at least 95%. Run super-linter’s remaining Python and Markdown checks at CI-pinned versions, using `git ls-files -co --exclude-standard '*.py'` for Python. Include black, flake8, isort, pylint, mypy, markdownlint, Prettier, textlint, codespell, and jscpd; resolve findings introduced by this branch without weakening linter configuration.

- [ ] **Step 5: Synchronize the issue and commit the records**

Edit issue #60 to replace the four open questions with the decisions in Global Constraints, link this plan, and tick only acceptance criteria met by the tests and real CLI exercise. Keep `start`/`stop` setters explicitly out of scope and leave the issue open pending PR merge.

Prepend `SUMMARY.md` with documentation, real-command, and quality-gate evidence. Commit `docs(cli): document descriptions and show` with every file named in this task and `SUMMARY.md`.

- [ ] **Step 6: Push and open the draft PR**

Confirm `git status --short` is clean and `git log origin/develop..HEAD --oneline` contains the planning commit and atomic feature/documentation commits. Run `git push -u origin feature/m14-descriptions-and-show`, then open a draft PR with base `develop` and head `feature/m14-descriptions-and-show`.

Use title `feat(cli): add task descriptions and show command`. The body must link #60, summarize add/update/clear/show and legacy compatibility, list the full verification commands and real CLI scenario, and note that `list` remains six columns and `start`/`stop` setters remain separate. Return the draft PR URL and any checks that could not be run locally.
