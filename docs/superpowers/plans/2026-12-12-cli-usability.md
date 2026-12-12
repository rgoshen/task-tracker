# CLI Usability Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Improve CLI help and enum input, show completion dates in consistent six-column task tables, and document installation, usage, and safe uninstallation on one feature branch.

**Architecture:** Keep all parsing and rendering changes in `src/task_tracker/cli.py`; domain timestamp rules and storage remain unchanged. Normalize enum case before argparse validates choices, build a standard-library ASCII table from safely rendered cells, and update the `README.md` product spec without adding runtime dependencies.

**Tech Stack:** Python 3.14, argparse, dataclasses, pytest/pytest-cov, uv, ruff, pyright, pre-commit, Markdown, Super Linter.

**Spec:** `docs/superpowers/specs/2026-12-12-cli-usability-design.md`

## Global Constraints

- Work on one `feature/cli-usability` branch from `develop`; use atomic Conventional Commits and no AI-generation or co-author tags.
- Add a `TODO.md` entry before product implementation and prepend a `SUMMARY.md` entry before every commit.
- Keep runtime dependencies empty and keep `cli.py` as one module; do not change domain, storage, locking, or layer boundaries.
- Priority values are exactly `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`; status values are exactly `TO_DO`, `IN_PROGRESS`, `DONE`, accepting only case variants.
- Store canonical uppercase enum labels. Invalid add/update values exit 2 and create no file or leave the existing file byte-for-byte unchanged.
- Both list forms always show ID, Status, Priority, Due, Completed, Name. Missing dates show `-`; names are never truncated.
- Preserve task ordering, empty-list messages, timestamp rules, error lines, output encoding fallback, closed-stream handling, and broken-pipe behavior.
- Escape unsafe characters using the existing rules and render literal `|` as `\x7c` in table names before measuring cells; do not double-escape on final output.
- Keep total coverage at least 95%, with all new behavior covered by failing-first tests.

## Review Focus

- **Literal `|` in a task name:** it must not create a seventh visual column; Task 2 adds a name-escaping and row-shape test.
- **Invalid mixed-case enum input:** a value outside the enum remains invalid in every casing and never writes data; Task 1 adds add/update rejection tests.
- **Reopening a DONE task:** storage and the visible Completed cell both lose the old timestamp; Task 2 adds the integration test.
- **Unsafe or unencodable names and early-closed pipes:** borders must not weaken existing terminal guarantees; Task 2 updates and runs those regressions.
- **Long/multiword names and empty lists:** names remain intact while empty results stay one-line messages; Task 2 pins both.
- **Uninstall:** users must not infer that their task data is removed; Task 3 checks the command and explicit data-retention note.

---

### Task 1: Clarify name help and accept enum case variants

**Files:**

- Create: `docs/superpowers/specs/2026-12-12-cli-usability-design.md` (approved draft)
- Create: `docs/superpowers/plans/2026-12-12-cli-usability.md` (this plan)
- Modify: `src/task_tracker/cli.py:303-387`
- Modify: `tests/helpers.py` (case-variant helper)
- Modify: `tests/test_cli_add.py`
- Modify: `tests/test_cli_update.py`
- Modify: `TODO.md` (new feature entry)
- Modify: `SUMMARY.md` (new first entry)

**Interfaces:**

- Consumes: existing `Priority`, `Status`, `_PRIORITIES`, and argparse `choices` behavior.
- Produces: `_enum_label(text: str) -> str`, which returns the uppercase label used by add/update priority and update status; no later task calls it directly.

- [ ] **Step 1: Prepare the branch and feature record**

Create or verify `feature/cli-usability` from `develop` in the execution worktree. Add `## [2026-12-12] Feature: CLI help, validation and readable listings` to `TODO.md` with Objective, Approach, Tests, and Risks & Trade-offs covering all three tasks and the single-branch requirement.

- [ ] **Step 2: Write the failing help and parsing tests**

Add `_case_variants(text: str) -> list[str]` to `tests/helpers.py`, returning lowercase, uppercase, capitalized, and alternating-case forms. For every `Priority`, add a test that runs `add` with each form and asserts the stored member is that priority. For every `Priority` and `Status`, add update tests asserting the same normalization.

Add help tests proving both `add --help` and `update --help` contain `double quotes`, a quoted `"Pay rent"` example, and `case-insensitive`. Update the existing update-help expectation from `new name` to `new task name`.

Change the existing add invalid-priority case `"high"` to `"highly"` so it remains invalid. Add lowercase/mixed-case invalid status and priority cases; assert exit 2, all canonical choices in the error, no file after invalid add, and byte-for-byte preservation after invalid update.

- [ ] **Step 3: Run the focused tests and verify RED**

Run `uv run pytest tests/test_cli_add.py tests/test_cli_update.py -q`.

Expected: new case-variant tests fail because lowercase/mixed-case values are rejected; new help tests fail because name quoting and case-insensitive guidance are absent. Existing behavior tests unrelated to these requirements remain valid.

- [ ] **Step 4: Implement normalization and help text**

In `cli.py`, implement `_enum_label(text: str) -> str` as uppercase normalization and pass it as `type` for add/update priority and update status, retaining canonical `choices`.
Add `help='task name; use double quotes for names with spaces, e.g. "Pay rent"'` to add's positional name and `help='new task name; use double quotes for names with spaces, e.g. "Pay rent"'` to update `--name`.
Add `case-insensitive` to add/update priority and update status help without changing the existing DONE timestamp explanation.

- [ ] **Step 5: Run the focused tests and verify GREEN**

Repeat Step 3. Expected: all add/update tests pass, including every valid case variant and every invalid-value no-write check.

- [ ] **Step 6: Run task verification**

Run `uv run pytest --cov=task_tracker --cov-fail-under=95`, `uv run pyright`, and `uv run pre-commit run --all-files`. Expected: all pass with total coverage at least 95% and no formatter changes left unstaged.

- [ ] **Step 7: Record and commit the slice**

Prepend a `SUMMARY.md` entry with the change, rationale, RED/GREEN evidence, verification results, and reference to the `TODO.md` feature. Commit the source, tests, `TODO.md`, `SUMMARY.md`, approved design, and this plan:

```bash
git add src/task_tracker/cli.py tests/helpers.py tests/test_cli_add.py tests/test_cli_update.py TODO.md SUMMARY.md docs/superpowers/specs/2026-12-12-cli-usability-design.md docs/superpowers/plans/2026-12-12-cli-usability.md
git commit -m "feat(cli): clarify names and enum input"
```

### Task 2: Render six-column tables with completion dates

**Files:**

- Modify: `src/task_tracker/cli.py:130-190`
- Modify: `tests/helpers.py` (table-row parser and `_listed_names`)
- Modify: `tests/test_cli_list.py`
- Modify: `tests/test_cli_printable.py`
- Modify: `tests/test_cli_output.py`
- Modify: `tests/test_cli_update.py` (reopen-to-visible-placeholder integration)
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: `_UNSAFE`, `_escape`, `Task`, and `_printable(line, stream)`; `_printable` keeps its signature.
- Produces: `_table(tasks: list[Task]) -> list[str]`, used by `_list` for non-empty results.
- Produces test interface: `_table_rows(output: str) -> list[list[str]]`, which ignores borders/header and returns six stripped cells per task row; `_listed_names(capsys)` delegates to it.

- [ ] **Step 1: Write the failing table and completion tests**

Replace the old whitespace-based listing assertion with parsed six-cell rows:

```python
assert _table_rows(captured.out) == [
    ["7", "IN_PROGRESS", "HIGH", "2026-11-02T00:00:00", "-", "Pay rent"],
    ["3", "TO_DO", "LOW", "-", "-", "Walk dog"],
]
```

Add an exact `list --all` test for `_stored(1, "x", date_completed=OCT_5)`:

```text
+----+--------+----------+-----+---------------------+------+
| ID | STATUS | PRIORITY | DUE | COMPLETED           | NAME |
+----+--------+----------+-----+---------------------+------+
|  1 | DONE   | LOW      | -   | 2026-10-05T09:00:00 | x    |
+----+--------+----------+-----+---------------------+------+
```

Add tests proving long/multiword names are intact and every row/border has equal width; plain `list` and `list --all` have the same headers; a reopened task has `date_completed is None` and Completed `-`;
a name `a|b` renders as `a\x7cb` in exactly six cells; empty listings print no border.
Update escaping, Unicode, encoding-fallback, and broken-pipe tests to read table rows/borders rather than assuming every line is a task.

- [ ] **Step 2: Run the focused tests and verify RED**

Run `uv run pytest tests/test_cli_list.py tests/test_cli_printable.py tests/test_cli_output.py tests/test_cli_update.py -q`.

Expected: exact table and completion-display tests fail because output is still borderless and hides completion dates. Record the expected failures without changing the test expectations to match old output.

- [ ] **Step 3: Implement the standard-library table renderer**

Implement `_table(tasks: list[Task]) -> list[str]` and make `_list` return it for non-empty results.
Use headers `ID`, `STATUS`, `PRIORITY`, `DUE`, `COMPLETED`, `NAME`; right-align only ID; left-align other cells; use ISO timestamps or `-` for Due/Completed.
Compute each width as the maximum of header and rendered cells. Return top border, header, header separator, task rows, and bottom border using `+`, `-`, and `|`.

Before width calculation, apply `_UNSAFE.sub(_escape, ...)` to the name and replace every literal `|` with `\x7c`. Keep `_printable` responsible for stream-encoding fallback without introducing double escaping. Preserve ordering, empty-list branches, and `_show` behavior.

- [ ] **Step 4: Run the focused tests and verify GREEN**

Repeat Step 2. Expected: all table, completion, escaping, Unicode, encoding, empty-list, update, and output-failure tests pass.

- [ ] **Step 5: Run task verification**

Run `uv run pytest --cov=task_tracker --cov-fail-under=95`, `uv run pyright`, and `uv run pre-commit run --all-files`. Expected: all pass with total coverage at least 95%.

- [ ] **Step 6: Record and commit the slice**

Prepend `SUMMARY.md` with the table/completion changes, escaping decision, RED/GREEN evidence, and verification results. Commit:

```bash
git add src/task_tracker/cli.py tests/helpers.py tests/test_cli_list.py tests/test_cli_printable.py tests/test_cli_output.py tests/test_cli_update.py SUMMARY.md
git commit -m "feat(cli): show tasks in six-column tables"
```

### Task 3: Document usage and safe uninstallation

**Files:**

- Modify: `README.md` (Usage and command/output descriptions)
- Modify: `TODO.md` (mark this slice's completed approach items without closing unrelated work)
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: Task 1's case-insensitive CLI behavior and Task 2's six-column output.
- Produces: user-facing install, command-example, output, completion-reset, and uninstall documentation; no code interface changes.

- [ ] **Step 1: Run documentation checks and verify RED**

```bash
grep -n '^## Usage' README.md
grep -nF 'uv tool uninstall task-tracker' README.md
grep -ni 'case-insensitive' README.md
```

Expected: each exits 1. Confirm the obsolete statement `the date completed is not shown` is currently present.

- [ ] **Step 2: Update README.md**

Add `## Usage` before `## Commands` with:

- `uv tool install .` from the checkout root.
- Examples for `add`, `list`, `list --all`, `update`, and `delete`, including quoted multiword names and mixed-case priority/status values.
- Existing `--global` and `--dir` examples using the installed `task-tracker` executable rather than only `uv run`.
- `uv tool uninstall task-tracker` and an explicit note that uninstalling does not remove project or global task files.

Update command details to say priority/status are case-insensitive but restricted to canonical choices, describe the six-column table and Completed timestamp/placeholder, and remove the statement that completion dates are hidden. Preserve all unrelated product requirements.

- [ ] **Step 3: Run documentation checks and verify GREEN**

Repeat Step 1. Expected: one Usage heading, the uninstall command, and case-insensitive guidance are present. Also verify `the date completed is not shown` is absent and `README.md` names all six columns.

- [ ] **Step 4: Run full project verification**

Run `uv run pytest --cov=task_tracker --cov-fail-under=95`, `uv run pyright`, and `uv run pre-commit run --all-files`. Then run:

```bash
act push -j build --container-architecture linux/amd64 --env RUN_LOCAL=true --env DEFAULT_BRANCH=main
```

If `act` is unavailable, use the portable direct pinned Super Linter Docker fallback documented in `docs/superpowers/plans/2026-12-12-versioned-changelog.md` Step 10. Expected: tests and hooks pass, and Act or the fallback exits 0 with every committed file and eligible Markdown file covered.

- [ ] **Step 5: Record and commit the documentation**

Update the `TODO.md` approach items that are actually complete, prepend a `SUMMARY.md` entry with documentation RED/GREEN and full verification results, and commit:

```bash
git add README.md TODO.md SUMMARY.md
git commit -m "docs: add CLI usage and uninstall guidance"
```

Do not mark GitHub issue #13 or any release acceptance criterion complete as part of this task; its local installation verification and issue bookkeeping are outside this branch's scope.
