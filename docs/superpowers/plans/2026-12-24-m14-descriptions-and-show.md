# M14 Task Descriptions and Show Command Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
>
> **Revised 2026-12-24:** Gaps G1–G3 closed.

**Goal:** Let users set, change, clear, and read unlimited multiline task descriptions, and inspect every field of one task with `show ID`.

**Architecture:** Extend `Task.update` so description changes use the existing validation, rollback, timestamp, and no-op machinery. Wire `add`, `update`, and the shared `done` namespace through `cli.py`, and add a read-only `show` handler whose lines pass through the existing terminal-safety pipeline. Keep storage and the six-column `list` renderer unchanged except for a narrow legacy-record default in `Task.restore`.

**Tech Stack:** Python 3.14 standard library (argparse, dataclasses, datetime, JSON), pytest/pytest-cov, uv, ruff, pyright, Markdown, GitHub issue and pull-request workflows.

**Spec:** [GitHub issue #60](https://github.com/rgoshen/task-tracker/issues/60), with the four decisions recorded during the earlier M14 planning session on 2026-12-17 carried forward below.

## Global Constraints

- Work on `feature/m14-task-descriptions-show`, branched from `develop` at `a7f54d8`; do not modify or reuse the existing `feature/m14-descriptions-and-show` worktree. No direct commits to `main` or `develop`, and no co-author or AI-generation tags.
- Add the M14 `TODO.md` entry before test or product code. Prepend `SUMMARY.md` before every commit and keep commits atomic and test-passing.
- Runtime dependencies remain `[]`; commands remain in `src/task_tracker/cli.py`, and the domain → infrastructure → CLI dependency direction remains enforced.
- `--description` and `-m` work on both `add` and `update`. `--clear-description` is long-only and mutually exclusive with either description spelling on `update`.
- Descriptions have no length limit, may be empty or multiline, and retain their text exactly, including surrounding whitespace. Existing UTF-8 validation still applies.
- `list` and `list --all` retain exactly six columns: ID, Status, Priority, Due, Completed, and Name. Descriptions appear through `show`, not in the table.
- `start` and `stop` remain model-only fields with no setters; `show` displays their stored values because it displays every field.
- `show ID` prints `ID`, `Name`, `Description`, `Created`, `Updated`, `Due`, `Completed`, `Status`, `Priority`, `Start`, and `Stop`, in that order, one `Label: value` line each. Missing `Due` and `Completed` values print `-`; an empty description prints `Description: `.
- All `show` values use the same `_printable` escaping as other output: embedded line breaks, control characters, bidirectional controls, and stream-unencodable characters become escapes. A multiline description therefore remains one output line.
- A missing task for `show` prints exactly `task-tracker: error: No task with ID n` on standard error and exits 1. Other commands retain their existing lowercase `no task` wording.
- An unchanged description, including clearing an already empty description, produces `No change to task ID: NAME`, leaves `updated` unchanged, and performs no save.
- A stored record with no `description` key loads with `description == ""` without rewriting the file. Every other field remains required, and unknown fields remain rejected.
- Read commands never save or take the write lock. Write commands retain the existing `locked(path)` load-to-save window.
- Work failing-first: observe each new behavior test fail for the expected reason before implementation. Keep total coverage at least 95%.
- Update `README.md`, `docs/user-guide.md`, `docs/implementation-plan.md`, `CLAUDE.md`, `ARCHITECTURE.md`, and issue #60 together. Leave the issue open until the implementation pull request merges.

## Review Focus

1. **Legacy records:** defaulting every absent field would hide corrupt files, and mutating the input mapping could surprise callers. Task 1 pins a description-only default, all other required fields, unknown-field rejection, caller-record immutability, and a byte-identical file after `load`.
2. **Description text:** trimming, truncating, raw newlines, terminal escapes, or ASCII output could corrupt or misrepresent user text. Tasks 1–3 pin exact multiline/long-text storage, invalid UTF-8 rollback, escaped `show` output, and ordinary Unicode preservation.
3. **Shared update namespace:** `done` calls `_update` without description options, so omitted defaults would break every completion. Task 2 pins neutral parser defaults and proves `done` preserves an existing description.
4. **False no-op success:** rewriting an unchanged task can move timestamps or destroy hand formatting. Tasks 1 and 2 pin `False` from the domain operation and byte-identical files for identical text and already-empty clears.
5. **Read-command contract:** an invalid ID, missing task, corrupt file, chosen list, absent lock, or failed output stream must behave like the established command contracts. Task 3 covers each case and the exact capitalized missing-task error.

---

### Task 1: Update Descriptions and Read Legacy Records

**Files:**

- Modify: `src/task_tracker/domain/task.py:106-174`
- Modify: `tests/test_task.py:362-385,580-783`
- Modify: `tests/test_storage.py:148-230`
- Modify: `TODO.md`
- Modify: `SUMMARY.md`
- Include this plan in the first commit.

**Interfaces:**

- Consumes: existing `Task.restore(record: Mapping[str, Any]) -> Self`, `Task.update(...) -> bool`, `load(path: Path) -> list[Task]`, and test helpers `stored`, `original_task`, `a_record`, `without`, and `contents`.
- Produces: `Task.update(*, name: str | None = None, description: str | None = None, priority: Priority | None = None, status: Status | None = None, due: datetime | None = _UNSET) -> bool`; omitted/`None` description preserves the current value, while any string, including `""`, replaces it. `Task.restore` defaults only an omitted `description` key to `""`.

- [ ] **Step 1: Record the milestone before coding**

Confirm `git branch --show-current` prints `feature/m14-task-descriptions-show`. Prepend `TODO.md` with `## [2026-12-24] Feature: M14 task descriptions and show command` and the required Objective, Approach, Tests, and Risks & Trade-offs sections. Record the four carried-forward decisions, legacy compatibility, exact `show` output/error contract, documentation synchronization, and the decision not to add `start`/`stop` setters.

- [ ] **Step 2: Write failing domain and real-file compatibility tests**

In `tests/test_task.py`, add:

```python
def test_restore_defaults_only_a_missing_description_without_mutating_the_record():
    record = stored()
    del record["description"]

    task = Task.restore(record)

    assert task.description == ""
    assert "description" not in record


@pytest.mark.usefixtures("readings")
def test_update_changes_description_exactly_and_stamps_updated():
    task = original_task(description="old")
    before = asdict(task)
    description = " First line\nSecond line "

    assert task.update(description=description) is True
    assert asdict(task) == before | {
        "description": description,
        "updated": FIRST_READING,
    }


@pytest.mark.usefixtures("readings")
def test_update_with_the_same_description_changes_nothing():
    task = original_task(description="same")
    before = asdict(task)

    assert task.update(description="same") is False
    assert asdict(task) == before


@pytest.mark.usefixtures("readings")
def test_invalid_utf8_description_rolls_back_the_whole_update():
    task = original_task(description="old")
    before = asdict(task)

    with pytest.raises(ValueError, match="description must be valid UTF-8 text"):
        task.update(description="bad \udcff", priority=Priority.HIGH)

    assert asdict(task) == before
```

Change `test_restore_requires_each_field_in_turn` to parametrize over `list(stored().keys() - {"description"})` and update its comment: every field except the legacy description is required. Keep the unknown-field and non-string/null-description tests unchanged. Remove `"description"` from `test_update_has_no_parameter_for_a_field_the_model_owns`, leaving `id`, `created`, `updated`, `start`, and `stop`.

In `tests/test_storage.py`, add `test_a_record_without_a_description_loads_as_empty_without_a_write`: write `contents(without("description"))` to `tmp_path / "tasks.json"`, capture `before = path.read_bytes()`, call `load`, assert the first task's description is `""`, and assert `path.read_bytes() == before` afterward.

- [ ] **Step 3: Run focused tests and verify RED**

Run:

```bash
uv run pytest tests/test_task.py tests/test_storage.py -q
```

Expected: restore and load fail with `missing field(s): description`; description updates raise `TypeError` for the unexpected keyword. Tests for every other missing field, unknown fields, and invalid description values still pass.

- [ ] **Step 4: Implement the narrow restore default and update parameter**

At the start of `Task.restore`, before the missing/unknown-field checks, copy the mapping only when necessary:

```python
if "description" not in record:
    record = {**record, "description": ""}
```

Update the restore docstring to distinguish the legacy default from the other required fields. Add `description: str | None = None` immediately after `name` in `Task.update`, assign `self.description = description` when it is not `None`, and document that `None` means omitted while `""` clears. Leave snapshot comparison, normalization, rollback, date completion, and timestamp logic unchanged. No `storage.py` change is needed because `load` already delegates record validation to `Task.restore`.

- [ ] **Step 5: Run focused tests and verify GREEN**

Repeat Step 3. Expected: all tests pass; multiline and surrounding whitespace survive exactly, an invalid update restores every field, and legacy loading performs no write.

- [ ] **Step 6: Record and commit**

Prepend `SUMMARY.md` with the interface, legacy-default, and RED/GREEN evidence. Commit `feat(task): update descriptions and read legacy records` with the model, focused tests, `TODO.md`, `SUMMARY.md`, and this plan.

### Task 2: Add Description Options to Add and Update

**Files:**

- Modify: `src/task_tracker/cli.py:23-73,447-524`
- Modify: `tests/helpers.py:81-102`
- Modify: `tests/test_cli_add.py`
- Modify: `tests/test_cli_update.py`
- Modify: `tests/test_cli_done.py`
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: Task 1's `Task(description=...)` constructor field and `Task.update(description=...)`; existing `_add`, `_changes`, `_update`, `_build_parser`, `_stored`, and lock/output paths.
- Produces: `add NAME --description TEXT`, `add NAME -m TEXT`, `update ID --description TEXT`, `update ID -m TEXT`, and `update ID --clear-description`; `done` supplies neutral description defaults to `_changes`.

- [ ] **Step 1: Write failing command tests**

Add keyword-only `description: str = ""` to `_stored` in `tests/helpers.py` and override the `asdict(Task(...))` record with that value before `Task.restore`, so command tests can seed descriptions without changing other defaults.

In `tests/test_cli_add.py`, add a test parametrized over `--description` and `-m`: set `description = f" First line\n{'x' * 10_000}\nLast line "`, run `main(["add", "Pay rent", option, description])`, and assert exit 0 and exact stored equality. Add `test_add_with_an_invalid_utf8_description_writes_nothing`, asserting exit 1, one error line containing `description must be valid UTF-8 text`, and no task file. Add a help test that captures `add --help` with `COLUMNS=200` and asserts both description spellings and `may contain line breaks` appear. Extend the existing long-versus-short add comparison so both forms include the same description.

In `tests/test_cli_update.py`:

- Add `(["--description", "Details"], ["-m", "Details"])` to the long/short equivalence parametrization.
- Add `test_clear_description_removes_it`: seed `_stored(1, "Buy milk", description="Details")`, run `update 1 --clear-description`, and assert exit 0 and stored `""`.
- Parametrize a mutual-exclusion test over `--description` and `-m`: combine either with `--clear-description`, assert argparse exit 2 with `not allowed with`, and assert unchanged bytes.
- Parametrize a no-op test over the explicit `(stored_description, argv)` pairs `("Same", ["--description", "Same"])` and `("", ["--clear-description"])`. [G2] Seed `_stored(1, "Buy milk", description=stored_description)`, use `_rewrite_by_hand(project)` before invocation, and assert exit 0, exact `No change to task 1: Buy milk\n`, and unchanged bytes.
- Add an invalid UTF-8 update test that asserts exit 1, the description validation message, and unchanged hand-formatted bytes.
- Update `NOTHING_TO_UPDATE` to end with `--description, --clear-description`, and extend the update-help parametrization with `--description` / `new task description` and `--clear-description` / `remove the description`.

In `tests/test_cli_done.py`, extend the parser-default test with `args.description is None` and `args.clear_description is False`. Add a real `done 1` test seeded with `_stored(..., description="Keep me")` that asserts completion preserves the description.

- [ ] **Step 2: Run focused tests and verify RED**

Run:

```bash
uv run pytest tests/test_cli_add.py tests/test_cli_update.py tests/test_cli_done.py -q
```

Expected: argparse rejects the new options; new help and no-option-message assertions fail; the new `done` namespace assertions fail. Existing behavior stays green, and no new test fails because of a missing import or fixture.

- [ ] **Step 3: Implement parser and namespace wiring**

In `_add`, pass `description=args.description` to `Task`. In `_changes`, add `"description": args.description` to the initial `given` dictionary; after the existing due handling, add `changes["description"] = ""` when `args.clear_description` is true. Extend `_NOTHING_TO_UPDATE` with both new long options.

In `_build_parser`, add to `add`:

```python
add.add_argument(
    "--description",
    "-m",
    default="",
    help="task description; may contain line breaks",
)
```

Add a second, independent mutually exclusive group to `update`:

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

Add `description=None` and `clear_description=False` to `done.set_defaults`. Do not change `_update`, its lock scope, or its save/no-op branches.

- [ ] **Step 4: Run focused and neighboring tests and verify GREEN**

Repeat Step 2, then run:

```bash
uv run pytest tests/test_cli_concurrency.py tests/test_cli_location.py tests/test_cli_errors.py -q
```

Expected: all pass. Both spellings store identical descriptions, clear writes `""`, contradictory options exit 2 before a write, no-op bytes stay unchanged, and `done` preserves descriptions under its existing lock behavior.

- [ ] **Step 5: Record and commit**

Prepend `SUMMARY.md` with RED/GREEN evidence and the namespace/default reasoning. Commit `feat(cli): set and clear task descriptions` with every file named in this task and `SUMMARY.md`.

### Task 3: Add the Read-Only Show Command

**Files:**

- Modify: `src/task_tracker/cli.py:109-175,465-528`
- Create: `tests/test_cli_show.py`
- Modify: `tests/test_cli_list.py`
- Modify: `tests/test_cli_location.py:437-496`
- Modify: `tests/test_cli_concurrency.py:134-143`
- Modify: `tests/test_cli_errors.py`
- Modify: `tests/test_cli_output.py:95-146`
- Modify: `tests/test_cli_printable.py:135-178`
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: `find(tasks, id)`, `load(path)`, `_task_id`, `_show(lines, prog)`, `_printable`, and `_stored(..., description=...)`.
- Produces: `_show_task(args: argparse.Namespace, path: Path) -> list[str]` and `show ID`, returning eleven labeled lines without saving or locking.

- [ ] **Step 1: Write failing show and integration tests**

Create `tests/test_cli_show.py` following the imports and `pylint` header of neighboring command test modules. Add:

```python
def test_show_prints_every_field_with_safe_text(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save(
        [
            _stored(
                1,
                "Pay\nrent\u202e",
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
        "Name: Pay\\nrent\\u202e\n"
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
    captured = capsys.readouterr()

    assert exit_code == 1
    assert captured.out == ""
    assert captured.err == "task-tracker: error: No task with ID 99\n"
    assert project.read_bytes() == before
```

The missing-ID test captures standard output and standard error in one `capsys.readouterr()` call; a second call would drain the capture and erase the error being asserted. [G1]

Also in that module, parametrize bad IDs over `BAD_ID_CASES`, asserting argparse exit 2, `whole number`, and unchanged bytes; add a help test asserting `ID of the task to show`; and add a missing-file test asserting the exact capitalized error, exit 1, and no file creation.

Extend integration coverage:

- In `test_cli_list.py`, seed descriptions such as `not in the table` and assert they are absent from both `list` and `list --all`, while the six existing headers and row cell counts remain exact.
- In `test_cli_location.py`, use the `chosen` fixture to run `[ *options, "show", "1" ]`; assert exit 0 and `Name: Chosen`, and assert `Name: Project` is absent.
- Parametrize the no-lock test in `test_cli_concurrency.py` over `["list"]` and `["show", "1"]`, rename it to cover read commands, and retain the assertion that `.tasks.json.lock` is absent.
- Add `["show", "1"]` to the corrupt-file and directory-at-list-path parametrizations in `test_cli_errors.py`, with a `show` ID in each ID list.
- Add `(["show", "1"], ["first"])` to `_BOTH_COMMANDS` in `test_cli_output.py`, pinning read-only-descriptor and closed-standard-output behavior.
- In `test_cli_printable.py`, add an ASCII-stdout `show` test with `Task(1, "Zoë ☕", description="Café ☕")`; assert exit 0 and escaped `Name: Zo\xeb \u2615` and `Description: Caf\xe9 \u2615` lines. Add a normal-UTF-8 assertion that a zero-width joiner and wide space in a description remain literal.

- [ ] **Step 2: Run show and integration tests and verify RED**

Run:

```bash
uv run pytest tests/test_cli_show.py tests/test_cli_list.py tests/test_cli_location.py tests/test_cli_concurrency.py tests/test_cli_errors.py tests/test_cli_output.py tests/test_cli_printable.py -q
```

Expected: new `show` cases fail because argparse rejects the command; the list-description assertions pass immediately and act as regression guards. No missing-import or fixture error is an acceptable RED.

- [ ] **Step 3: Implement the renderer and parser entry**

Add `_show_task` beside the other command handlers. It calls `tasks = load(path)`, catches `ValueError` only around `find(tasks, args.id)` and rethrows `ValueError(f"No task with ID {args.id}") from None`, then returns these eleven strings without pre-escaping them:

```python
[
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

Register after `list` and before `update`:

```python
show = commands.add_parser("show", help="show every field of one task")
show.add_argument("id", type=_task_id, help="ID of the task to show")
show.set_defaults(run=_show_task)
```

Do not add `locked` or `save`; `main` already sends the returned lines through `_show`, `_say`, and `_printable`.

- [ ] **Step 4: Run focused tests and verify GREEN**

Repeat Step 2. Expected: all pass, including exact eleven-line output, literal escape sequences, capitalized missing-task error, six-column list output without descriptions, chosen-list reads, no lockfile, and existing output-failure behavior.

- [ ] **Step 5: Record and commit**

Prepend `SUMMARY.md` with renderer/error decisions and RED/GREEN evidence. Commit `feat(cli): show every field of one task` with every file named in this task and `SUMMARY.md`.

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
- Produces: synchronized user/reference/milestone documentation, an updated issue with resolved decisions and verified acceptance boxes, a pushed feature branch, and a draft pull request targeting `develop`.

- [ ] **Step 1: Run failing documentation checks**

Run:

```bash
grep -nF 'task-tracker show 1' README.md
grep -nF -- '--clear-description' README.md
grep -nF 'task-tracker show 1' docs/user-guide.md
grep -nF '### M14.' docs/implementation-plan.md
grep -nF -- '--description' README.md
```

Expected before edits: each check fails or finds only stale text that does not describe the implemented behavior.

- [ ] **Step 2: Update all user and project records**

In `README.md`:

- Add description examples to the quick start and command reference: `task-tracker add "Pay rent" --description "Due from the shared account"`, `task-tracker update 1 -m "New details"`, `task-tracker update 1 --clear-description`, and `task-tracker show 1`.
- Document empty defaults, no length limit, exact multiline storage, and escaped printing. State that `list` retains six columns and `show` is where descriptions appear.
- Document all eleven `show` labels in order, `-` for absent Due/Completed values, exact `No task with ID n` error and exit 1, read-only/no-lock behavior, and shared `_task_id` validation.
- Update the update field list, no-option error list, exit-code lists, command count, concurrency wording, and options table. Add `--description` / `-m`; add `--clear-description` with `-` in the short-form column and change “Every option has a long and a short form” to name that exception. Remove the stale claim that update cannot change descriptions.
- State that legacy records missing `description` load as empty and are not rewritten by reads.

In `docs/user-guide.md`, add a description to the add flow, a `show 1` walkthrough, update/clear examples, and a plain-language explanation that multiline text is shown with `\n` escapes. Extend common errors with description/clear mutual exclusion and the show missing-ID behavior.

Append `### M14. Task descriptions and a show command (#60)` to `docs/implementation-plan.md`, linking this plan and issue #60. Tick only acceptance criteria proven by Tasks 1–4. Record the four decisions, eleven-line output order, capitalized error, long-only clear option, legacy default, and unchanged no-op/lock architecture. Update the global options constraint with `--description`/`-m` and the long-only exception without rewriting historical M3/M5 decisions.

Update `CLAUDE.md` project state through M14 and issue #60. Update `ARCHITECTURE.md` to name `show` among CLI commands and `list`/`show` among read-only commands that take no lock; no layer boundaries change.

- [ ] **Step 3: Verify documentation and real CLI behavior**

Re-run Step 1 and expect all checks to succeed. Check relative Markdown links and scan changed documentation for stale statements that descriptions cannot be changed or every option has a short form.

From the repository root, exercise the real entry point in a fresh directory:

```bash
repo=$PWD
scratch=$(mktemp -d)
cd "$scratch"
uv run --project "$repo" task-tracker add "Pay rent" -m $'First line\nSecond line'
uv run --project "$repo" task-tracker show 1
uv run --project "$repo" task-tracker list
cp tasks.json before.json
uv run --project "$repo" task-tracker update 1 --description $'First line\nSecond line'
cmp tasks.json before.json
uv run --project "$repo" task-tracker update 1 --clear-description
uv run --project "$repo" task-tracker show 1
uv run --project "$repo" python -c 'import json; from pathlib import Path; p = Path("tasks.json"); records = json.loads(p.read_text(encoding="utf-8")); del records[0]["description"]; p.write_text(json.dumps(records), encoding="utf-8")'
cp tasks.json legacy-before.json
uv run --project "$repo" task-tracker show 1
cmp tasks.json legacy-before.json
cp tasks.json conflict-before.json
uv run --project "$repo" task-tracker update 1 --description x --clear-description
cmp tasks.json conflict-before.json
uv run --project "$repo" task-tracker show 99
```

Expected: add returns 0; show prints `Description: First line\nSecond line` as one escaped line followed by every other field; list has six columns and no description; the unchanged-description command prints `No change` and leaves bytes unchanged; clear prints `Updated`, followed by `Description: `. The Python command removes only the stored description key; the next `show` prints an empty description and both `cmp` calls prove reads and the conflicting update wrote nothing. [G3] The conflicting update exits 2, and missing show prints exactly the capitalized error and returns 1.

- [ ] **Step 4: Run the complete local quality gate**

Return to the repository root and run:

```bash
cd "$repo"
uv run pytest --cov=task_tracker --cov-fail-under=95
uv run ruff check .
uv run ruff format . --check
uv run pyright
uv run pre-commit run --all-files
uvx ruff==0.15.17 format --config .github/linters/.ruff.toml --check
```

Expected: every command passes and total coverage remains at least 95%. Run super-linter's remaining Python and Markdown checks at CI-pinned versions, using `git ls-files -co --exclude-standard '*.py'` for Python. Include black, flake8, isort, pylint, mypy, markdownlint, Prettier, textlint, codespell, and jscpd; resolve findings introduced by this branch without weakening linter configuration.

- [ ] **Step 5: Synchronize the issue and commit the records**

Edit issue #60 to replace the four open questions with the decisions in Global Constraints and link this plan. Tick only acceptance criteria met by the automated tests and real CLI exercise. Keep `start`/`stop` setters explicitly out of scope and leave the issue open pending pull-request merge.

Prepend `SUMMARY.md` with documentation, real-command, and quality-gate evidence. Commit `docs(cli): document descriptions and show` with every file named in this task and `SUMMARY.md`.

- [ ] **Step 6: Push and open the draft pull request**

Confirm `git status --short` is clean and `git log origin/develop..HEAD --oneline` contains the atomic feature and documentation commits. Run `git push -u origin feature/m14-task-descriptions-show`, then open a draft pull request with base `develop` and head `feature/m14-task-descriptions-show`.

Use title `feat(cli): add task descriptions and show command`. The body must link #60, summarize add/update/clear/show and legacy compatibility, list the full verification commands and real CLI scenario, and note that `list` remains six columns and `start`/`stop` setters remain separate. Return the draft pull-request URL and any checks that could not be run locally.

## Revision changelog

| Gap | Summary | Where closed |
| --- | --- | --- |
| G1 | The exact missing-ID assertion now captures standard output and standard error once. | Task 3, Step 1 |
| G2 | The no-op test now pairs each stored description with its exact argv. | Task 2, Step 1 |
| G3 | The real CLI walkthrough now removes the legacy key, compares bytes, checks the conflicting update, and returns to the repository root explicitly. | Task 4, Steps 3–4 |
