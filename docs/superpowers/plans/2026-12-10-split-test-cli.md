# Split tests/test_cli.py by Layer — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Split the ~2,350-line `tests/test_cli.py` into one module per command/concern, with every shared fixture, constant, and helper defined once in `tests/conftest.py`.

**Architecture:** Pure move. No production code changes, no new assertions, no deleted tests. `tests/conftest.py` holds what more than one module needs; each new module holds its own private helpers and fixtures next to its tests. Commands stay in `src/task_tracker/cli.py`, so the `task_tracker.cli.load` / `task_tracker.cli.save` / `task_tracker.cli.locked` patch targets stay valid untouched.

**Tech Stack:** Python 3.14, pytest 9 (default import mode `prepend`, no `tests/__init__.py`), pytest-cov, ruff, pyright; CI super-linter adds pylint, isort, black, flake8, mypy, JSCPD.

**Spec:** GitHub issue #32 ("Split tests/test_cli.py by layer"). Acceptance criteria, verbatim:

- Given the shared fixtures and helpers, then they live once in `tests/conftest.py`, and no test module defines its own copy.
- Given each domain function and `list_path`, when the rule is broken on purpose, then a direct unit test fails, and not only a CLI test. **(Already done — `tests/test_task_list.py`, `tests/test_location.py` from the PR #34 review.)**
- Given the split, then the `task_tracker.cli.load` and `task_tracker.cli.save` patch targets still work, because the commands stay in `cli.py`.
- Given the split, then the `# pylint: disable=too-many-lines` at the top of the module is gone, and JSCPD (threshold 0) still finds no clone.
- Given the whole suite, then the count of tests is not lower than before, and coverage is still 100%.

Notes from the issue: not a regression (the tests were one module before M8); do it as a pure move, with no new assertions.

## Global Constraints

- Baseline: **501 tests collected, 501 passed, 100% coverage** (`uv run pytest --cov=task_tracker --cov-report=term -q`). Every task must end here: same total count, `TOTAL ... 100%`.
- Pure move: sections move byte-for-byte (section comments may fold into the new module docstring). No new assertions, no renamed tests, no reordering within a section.
- No changes under `src/`. The patch-target criterion is proven by the delete and concurrency tests passing unchanged.
- Branch: `feature/split-test-cli-32` (already created from `develop`). Conventional Commits, scope `test(cli)`, no co-author or AI-generation tags. Prepend a `SUMMARY.md` entry before every commit (format in `SUMMARY.md` history and global CLAUDE.md §11.6).
- Every new test module and `conftest.py` starts with the existing pattern: a one-line docstring, the comment "Test names state the intent, so per-test docstrings would only repeat them.", then `# pylint: disable=missing-function-docstring`.
- Import order in every module: stdlib, blank line, `pytest`, blank line, first-party (`conftest`, then `task_tracker`), alphabetical within the block.
- Pushing the branch and opening the PR into `develop` wait for the project owner.

## Review Focus

Failure modes the spec implies but no single test proves; each is pinned by the named check in the owning task:

1. **The autouse `home` fixture in `conftest.py` now applies to modules that never had it** (`test_storage.py`, `test_locking.py`, `test_task.py`, `test_task_list.py`, `test_priority.py`, `test_architecture.py`). Expectation: none of them reads `HOME`, so behavior is unchanged. Pinned by: the full-suite run in every task.
2. **`from conftest import ...` is new to this repo's lint stack.** CI isort marks only `task_tracker` as first-party (`.github/linters/.isort.cfg`); `conftest` may land in the wrong block, and mypy/pyright must resolve the module. Pinned by: the CI-version linter run in Task 12. Fallback if isort disagrees: add `conftest` to `known_first_party` in `.github/linters/.isort.cfg` (a one-word config change, noted in the commit's SUMMARY entry).
3. **A helper used by two new modules gets pasted into both** — JSCPD at threshold 0 reports any clone. Pinned by: the shared-vs-private table in Task 2 (it is the decision list) and the JSCPD run in Task 12.
4. **A test is silently dropped or a parametrize id changes during the move**, so the count falls below 501 or coverage dips. Pinned by: the count+coverage check in every task (exact numbers, not "looks fine").
5. **A module loses an import it needs on only some platforms** (`sys` for `skipif`, `io` for `_Terminal`, `stat` for the umask test) and fails on Windows or in a linter, not locally. Pinned by: the suite run in every task plus the CI-version linters (F401/F821 equivalents) in Task 12.

## File Structure

| File                                     | Responsibility                                                                                      | What lands there (from `tests/test_cli.py`)                                                                                                                                                                                                                                                                                                                         |
| ---------------------------------------- | --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tests/conftest.py` (create)             | Fixtures, clock constants, and helpers shared by more than one module                               | Fixtures `project`, `home` (autouse), `_plain_help` (autouse), `fixed_clock`; constants `CLOCK`, `NOV_1`, `NOV_2`, `NOV_3`, `NOV_2_TIMED`, `OCT_1`, `OCT_5`, `OCT_5_MORNING`, `OCT_5_EVENING`, `OCT_10`, `OCT_1_NINE`, `DEC_1`; helpers `_listed_names`, `_stored`, `_done`, `_assert_one_line_error`, `_answer_with`, `_run_in_a_new_process`; list `BAD_ID_CASES` |
| `tests/test_cli_add.py` (create)         | `add` command, bare invocation, top-level help                                                      | First test through `test_short_flags_store_the_same_task_as_the_long_flags`                                                                                                                                                                                                                                                                                         |
| `tests/test_cli_list.py` (create)        | `list` command and its ordering                                                                     | `MAIN_CASE_ORDER`, `_save_main_case`, `test_list_all_shows_current_tasks...` through `test_list_with_nothing_current_says_so_and_names_the_file_it_read`                                                                                                                                                                                                            |
| `tests/test_cli_errors.py` (create)      | The one-line error contract: corrupt file, injected key, closed stderr, bad name, directory-as-list | The parametrized block after `_assert_one_line_error` through `test_a_directory_where_the_list_should_be_gives_a_one_line_error`                                                                                                                                                                                                                                    |
| `tests/test_cli_output.py` (create)      | PR #26 review: failures while writing the output                                                    | `# --- review of PR #26: failures while writing the output ---` section, including the private `stdout_file` fixture and `_become_stdout`                                                                                                                                                                                                                           |
| `tests/test_cli_printable.py` (create)   | PR #26 review: what a name can do to the terminal (`_printable`)                                    | `# --- review of PR #26: what a name can do to the terminal ---` section                                                                                                                                                                                                                                                                                            |
| `tests/test_cli_update.py` (create)      | M5: `update`                                                                                        | `# --- M5: update ---` section                                                                                                                                                                                                                                                                                                                                      |
| `tests/test_cli_delete.py` (create)      | M6: `delete` and its prompt                                                                         | `# --- M6: delete ---` section, including private `_save_three`, `_records`, `_never_asked`, `_Terminal`, `_make_corrupt`, `_make_a_directory`, `_snapshot`                                                                                                                                                                                                         |
| `tests/test_cli_location.py` (create)    | M7: `--global` / `--dir` and the chosen-list tests                                                  | `# --- M7: --global and --dir ---` through `test_delete_removes_the_task_from_the_chosen_list_only`, including private `_global_list`, `_directory_argument`, `existing_list` and `chosen` fixtures                                                                                                                                                                 |
| `tests/test_cli_concurrency.py` (create) | Issue #27: concurrent commands                                                                      | `# --- #27: concurrent commands ---` section, including private `_commands_at_once`                                                                                                                                                                                                                                                                                 |
| `tests/test_cli.py` (delete)             | —                                                                                                   | Empty after Task 11; removed in Task 12, which is also where `# pylint: disable=too-many-lines` disappears                                                                                                                                                                                                                                                          |
| `tests/test_location.py` (modify)        | infrastructure-level `list_path` tests                                                              | Delete its local `home` fixture (lines 13–18); its two tests that request `home` by name receive the conftest autouse fixture                                                                                                                                                                                                                                       |

Deviation from the issue's helper list, deliberate: the issue names `_snapshot` among the shared helpers, but it is used only inside the delete section (definition at its current line ~1585, uses at ~1607 and ~1617). The acceptance criterion is "shared ... live once in conftest.py"; a delete-only helper stays in `test_cli_delete.py`. Same rule keeps `_save_three`, `_records`, `_never_asked`, `_Terminal`, `_make_corrupt`, `_make_a_directory`, `MAIN_CASE_ORDER`, `_save_main_case`, `stdout_file`, `_become_stdout`, `_global_list`, `_directory_argument`, `existing_list`, `chosen`, and `_commands_at_once` module-private. Note this in the Task 12 SUMMARY entry so the issue reviewer sees it was a decision, not an oversight.

**How `from conftest import ...` works here:** pytest's default import mode is `prepend` and `tests/` has no `__init__.py`, so pytest puts `tests/` on `sys.path` and imports `conftest.py` as the top-level module `conftest`; test modules can then `from conftest import _stored`. ruff and mypy/pyright resolve the same-directory module the same way. Only the CI isort classification is in question (Review Focus 2).

**Shared-vs-private decision list** (the table above is normative; when in doubt during a move, a name goes to `conftest.py` only if two or more of the new modules use it):

- `_stored`, `_done`: used by list, update, delete, concurrency → conftest.
- `_listed_names`: list + location → conftest.
- `_assert_one_line_error`: errors + location (+ any other module that reaches for it) → conftest.
- `_answer_with`: delete + location (`test_delete_removes_the_task_from_the_chosen_list_only`) + concurrency → conftest.
- `_run_in_a_new_process`: output + delete → conftest.
- `BAD_ID_CASES`: update + delete (`test_delete_with_a_bad_id_exits_2_and_never_asks`) → conftest. Its defining comment ("Shared by `update` and `delete`...") moves with it.
- The twelve datetime constants: used across list, update, delete, concurrency, and by `_stored` itself (`OCT_1_NINE`) → conftest, with the existing "D6 chose naive local time" comment and per-line `# noqa: DTZ001`.

## The move procedure (Tasks 3–11 follow it verbatim)

Each move task runs the same eight steps. The per-task blocks below fill in the brackets; nothing else varies.

1. **Count the section's tests first**, so the check in step 5 has a number: `uv run pytest tests/test_cli.py -q --collect-only` and note the total (501 at the start; it only ever stays 501).
2. **Create the new module.** Docstring, the `missing-function-docstring` comment pair, then the imports the moved code references: stdlib names it uses, `pytest`, `from conftest import ...` for the shared names it uses, `from task_tracker...` for what it uses. Then paste the section's code byte-for-byte, including its decorators, parametrize ids, and inline comments. Section-header comments (`# --- M5: update ---` and friends) may become part of the module docstring or stay as the first line of the body — either is fine, pick one per module and be consistent.
3. **Delete the moved section from `tests/test_cli.py`**, along with anything now unused there. Then run `uv run ruff check --fix tests/test_cli.py tests/<new_module>.py` — F401 removes imports that became unused; it adds nothing.
4. **Run the new module alone:** `uv run pytest tests/<new_module>.py -q`. Expected: all of its tests pass, count equal to the tests the section held.
5. **Run the whole suite with coverage:** `uv run pytest --cov=task_tracker --cov-report=term -q`. Expected: `501 passed` (until Task 12; see per-task notes), `TOTAL ... 100%`. A count below 501 means a test was dropped or a decorator was lost — fix before committing.
6. **Lint the changed files with local tools:** `uv run ruff check tests/` and `uv run ruff format --check tests/` (run `uv run ruff format tests/` if the check fails, then re-run the suite from step 5). CI-version linters run once, in Task 12.
7. **Prepend the `SUMMARY.md` entry** (Change Type: Test; scope; what moved and why; the counts from steps 4–5).
8. **Commit** with the message given in the task block. `git add` exactly the files the task touched.

---

### Task 1: Paper

**Files:**

- Modify: `TODO.md` (new entry after the `[2026-12-08] Fix: Concurrency lock (#27)` entry, before the link-reference block at the bottom)

- [ ] **Step 1: Add the TODO.md entry**

Follow the §11.6 template and the M8 entry's style (`## [2026-12-10] Feature: Split tests/test_cli.py`):

- **Objective:** split `tests/test_cli.py` (2,357 lines, 501 tests) per issue #32; pure move, no new assertions.
- **Approach:** the eleven tasks of this plan; branch `feature/split-test-cli-32` from `develop`; one atomic commit per module, each with a SUMMARY entry.
- **Tests:** no new tests. The gate is unchanged: 501 collected, 501 passed, 100% coverage after every commit; JSCPD threshold 0 reports 0 clones; the CI-version linters are clean; `# pylint: disable=too-many-lines` is gone with the module.
- **Risks & Tradeoffs:** the autouse `home` fixture reaches modules that never had it (none reads `HOME`); `from conftest import ...` is new to the lint stack (isort classification is the open question, fallback in Review Focus 2); `_snapshot` stays delete-private although the issue lists it as shared (decision recorded in the table above).

- [ ] **Step 2: Commit**

```bash
git add TODO.md
git commit -m "docs(plan): plan the split of tests/test_cli.py"
```

(Prepend the SUMMARY.md entry first, per Global Constraints.)

---

### Task 2: conftest.py — the shared core

**Files:**

- Create: `tests/conftest.py`
- Modify: `tests/test_cli.py` (remove the shared definitions; add the `from conftest import ...` lines)
- Modify: `tests/test_location.py` (remove the local `home` fixture, lines 13–18)

**Interfaces:**

- Produces (every later task imports from here): fixtures `project`, `home`, `fixed_clock` (and autouse `_plain_help`); constants `CLOCK`, `NOV_1`, `NOV_2`, `NOV_3`, `NOV_2_TIMED`, `OCT_1`, `OCT_5`, `OCT_5_MORNING`, `OCT_5_EVENING`, `OCT_10`, `OCT_1_NINE`, `DEC_1`; functions `_listed_names(capsys) -> list[str]`, `_stored(task_id: int, name: str, *, priority: Priority = ..., due: datetime | None = None, date_completed: datetime | None = None) -> Task`, `_done(task_id: int, name: str, completed: datetime, due: datetime | None = None) -> Task`, `_assert_one_line_error(capsys, mention: str) -> str`, `_answer_with(monkeypatch, reply: str) -> list[str]`, `_run_in_a_new_process(...)` (move the definition and its docstring verbatim); list `BAD_ID_CASES: list[tuple[str, str]]`. Signatures and bodies are unchanged — this task moves code, it does not write it.

- [ ] **Step 1: Create `tests/conftest.py`**

Header pattern per Global Constraints, docstring: `"""Fixtures, clock constants, and helpers shared by the command test modules."""`. Then, in this order, moved verbatim from `tests/test_cli.py`:

1. The twelve datetime constants block (current lines 32–44, including the D6 comment and every `# noqa: DTZ001`).
2. The four fixtures (current lines 47–83): `project`, `home` (keep `autouse=True` and its docstring), `_plain_help` (keep `autouse=True`), `fixed_clock`.
3. `_listed_names`, `_stored`, `_done` (current lines 199–233).
4. `_assert_one_line_error` (current lines 489–497).
5. `_answer_with` (current lines 1218–1228) and `_run_in_a_new_process` (current lines 601–634), with their docstrings.
6. `BAD_ID_CASES` with its defining comment (current lines 1043–1054).

Imports for the moved code: `from dataclasses import asdict`, `from datetime import datetime`, `from pathlib import Path`, plus whatever `_answer_with`/`_run_in_a_new_process` reference (`builtins`? `subprocess`, `sys` — read the two definitions and copy exactly their needs), `import pytest`, `from task_tracker.domain.priority import Priority`, `from task_tracker.domain.status import Status`, `from task_tracker.domain.task import Task`.

- [ ] **Step 2: Strip `tests/test_cli.py` down to what is still section-private**

Delete the moved definitions (constants block, four fixtures, `_listed_names`, `_stored`, `_done`, `_assert_one_line_error`, `_answer_with`, `_run_in_a_new_process`, `BAD_ID_CASES`). Add, in the first-party block:

```python
from conftest import (
    BAD_ID_CASES,
    CLOCK,
    DEC_1,
    NOV_1,
    ...
    _run_in_a_new_process,
    _stored,
)
```

Listing every name the remaining sections still reference — fixtures need no import. Then `uv run ruff check --fix tests/test_cli.py` drops any name listed that turned out unused. Keep the module docstring, the two pylint comments (including `too-many-lines` — the file is still long at this point), and all section code untouched.

- [ ] **Step 3: Strip `tests/test_location.py`**

Delete the local `home` fixture (lines 13–18) and the now-unused imports it held (`Path` may still be needed by the tests; let `uv run ruff check --fix tests/test_location.py` decide). The two tests that take `home: Path` keep the parameter — pytest serves an autouse fixture by name. Nothing else changes.

- [ ] **Step 4: Verify the suite is untouched**

Run: `uv run pytest -q` → Expected: `501 passed`.
Run: `uv run pytest tests/test_location.py -q` → Expected: all pass (the two `home` tests now use the conftest fixture; their assertions are against the fixture's return value, so they hold).
Run: `uv run pytest --cov=task_tracker --cov-report=term -q | tail -3` → Expected: `TOTAL 493 0 100%`.

- [ ] **Step 5: Lint**

Run: `uv run ruff check tests/ && uv run ruff format --check tests/` → Expected: clean (fix with `uv run ruff format tests/` and re-run Step 4 if not).

- [ ] **Step 6: SUMMARY.md entry, then commit**

```bash
git add tests/conftest.py tests/test_cli.py tests/test_location.py SUMMARY.md
git commit -m "test(cli): move the shared fixtures and helpers into conftest.py"
```

---

### Task 3: test_cli_add.py

**Files:**

- Create: `tests/test_cli_add.py`
- Modify: `tests/test_cli.py`

**Source:** everything from `test_add_stores_a_first_task_with_id_1_and_prints_the_id` through the end of `test_short_flags_store_the_same_task_as_the_long_flags` (the add command, the bare-command test, and the top-level help test).
**Module-private helpers:** none.
**Likely conftest/task_tracker imports:** `from task_tracker import main`; constants and helpers only if the section references them (check after the paste — ruff F401 prunes).
**Docstring:** `"""Tests for the add command, the bare invocation, and the top-level help."""`

Run the move procedure. Step 5 expects `501 passed`. Commit: `test(cli): move the add tests into test_cli_add.py`.

---

### Task 4: test_cli_list.py

**Files:**

- Create: `tests/test_cli_list.py`
- Modify: `tests/test_cli.py`

**Source:** `MAIN_CASE_ORDER` + `_save_main_case` (they sit between `_done` and the first list test) and everything from `test_list_all_shows_current_tasks_then_done_ones_by_date_completed` through `test_list_with_nothing_current_says_so_and_names_the_file_it_read`.
**Module-private helpers:** `MAIN_CASE_ORDER`, `_save_main_case`.
**Likely conftest imports:** `_done`, `_listed_names`, `_stored`, and the `NOV_*`/`OCT_*` constants the section names.
**Patch sites:** the section holds two `monkeypatch.setattr("task_tracker.cli.load", ...)` sites (the done-task-without-a-date-completed tests); they move verbatim — part of acceptance criterion 3.
**Docstring:** `"""Tests for the list command and its ordering rules."""`

Run the move procedure. Step 5 expects `501 passed`. Commit: `test(cli): move the list tests into test_cli_list.py`.

---

### Task 5: test_cli_errors.py

**Files:**

- Create: `tests/test_cli_errors.py`
- Modify: `tests/test_cli.py`

**Source:** the block from the first `@pytest.mark.parametrize` after `_assert_one_line_error` (the corrupt-file test group) through the end of `test_a_directory_where_the_list_should_be_gives_a_one_line_error` — i.e. everything before the `# --- review of PR #26: failures while writing the output ---` comment.
**Module-private helpers:** none.
**Likely conftest imports:** `_assert_one_line_error` — check each name after the paste; `_snapshot` does not belong here (delete-only).
**Docstring:** `"""Tests for the one-line error contract: corrupt files, hostile keys, closed stderr, bad names, and a directory where the list belongs."""`

Run the move procedure. Step 5 expects `501 passed`. Commit: `test(cli): move the error tests into test_cli_errors.py`.

---

### Task 6: test_cli_output.py

**Files:**

- Create: `tests/test_cli_output.py`
- Modify: `tests/test_cli.py`

**Source:** the whole `# --- review of PR #26: failures while writing the output ---` section: the early-reader, closed-pipe, and prompt tests; `test_a_write_that_fails_ends_with_one_error_line_and_exit_1` and `test_a_closed_standard_output_is_not_an_error` (both `skipif` on win32 — keep the `sys` import); the private `stdout_file` fixture and `_become_stdout`; the two `_discard_stdout` tests.
**Module-private helpers:** `stdout_file` fixture, `_become_stdout`. `_run_in_a_new_process` comes from conftest (Task 2).
**Likely imports:** `io`, `os`, `stat`, `subprocess`, `sys`, `from task_tracker import main`, `from task_tracker.cli import _discard_stdout`.
**Docstring:** `"""Tests for failures while writing the output (review of PR #26)."""`

Run the move procedure. Step 5 expects `501 passed`. Commit: `test(cli): move the output-failure tests into test_cli_output.py`.

---

### Task 7: test_cli_printable.py

**Files:**

- Create: `tests/test_cli_printable.py`
- Modify: `tests/test_cli.py`

**Source:** the whole `# --- review of PR #26: what a name can do to the terminal ---` section, through `test_text_that_standard_output_cannot_encode_is_shown_as_escapes`.
**Module-private helpers:** none.
**Likely imports:** `io`, `from task_tracker import main`, `from task_tracker.cli import _printable`.
**Docstring:** `"""Tests for what a task name can do to the terminal (review of PR #26)."""`

Run the move procedure. Step 5 expects `501 passed`. Commit: `test(cli): move the printable tests into test_cli_printable.py`.

---

### Task 8: test_cli_update.py

**Files:**

- Create: `tests/test_cli_update.py`
- Modify: `tests/test_cli.py`

**Source:** the whole `# --- M5: update ---` section, through `test_update_help_explains_each_argument`. `BAD_ID_CASES` is already in conftest — import it, do not copy it (JSCPD, Review Focus 3).
**Module-private helpers:** none.
**Likely conftest imports:** `_done`, `_stored`, `CLOCK`? (check), `BAD_ID_CASES`, `OCT_5`, `NOV_1`, `DEC_1`? — whatever the section references.
**Likely imports:** `from task_tracker import main`, `json`? — check.
**Docstring:** `"""Tests for the update command (M5)."""`

Run the move procedure. Step 5 expects `501 passed`. Commit: `test(cli): move the update tests into test_cli_update.py`.

---

### Task 9: test_cli_delete.py

**Files:**

- Create: `tests/test_cli_delete.py`
- Modify: `tests/test_cli.py`

**Source:** the whole `# --- M6: delete ---` section, through `test_delete_with_standard_output_closed_gives_one_error_line`.
**Module-private helpers:** `_save_three`, `_records`, `_never_asked`, `_Terminal`, `_make_corrupt`, `_make_a_directory`, `_snapshot`. `_answer_with`, `_run_in_a_new_process`, `BAD_ID_CASES` come from conftest.
**Likely conftest imports:** `_answer_with`, `_assert_one_line_error`?, `_run_in_a_new_process`, `_stored`, `BAD_ID_CASES` — check each after the paste.
**Likely imports:** `io`, `json`, `subprocess`, `sys`, `from contextlib import contextmanager`?, `from task_tracker import main`, `from task_tracker.domain.task import Task`, `from task_tracker.infrastructure.storage import load, save`. This module keeps one `task_tracker.cli.*` patch site (`task_tracker.cli.save` in `test_a_save_that_fails_leaves_the_list_as_it_was_and_gives_one_error_line`); the patch string moves verbatim — part of acceptance criterion 3.
**Docstring:** `"""Tests for the delete command and its confirmation prompt (M6)."""`

Run the move procedure. Step 5 expects `501 passed`. Commit: `test(cli): move the delete tests into test_cli_delete.py`.

---

### Task 10: test_cli_location.py

**Files:**

- Create: `tests/test_cli_location.py`
- Modify: `tests/test_cli.py`

**Source:** from `# --- M7: --global and --dir ---` through the end of `test_delete_removes_the_task_from_the_chosen_list_only` (the PR #31 review block included), i.e. everything before `# --- #27: concurrent commands ---`.
**Module-private helpers:** `_global_list`, `_directory_argument`, `existing_list` fixture, `chosen` fixture.
**Likely conftest imports:** `_answer_with`, `_assert_one_line_error`, `_listed_names`, `home`/`project` fixtures by name.
**Likely imports:** `os`?, `stat`, `sys`, `from task_tracker import main`, `from task_tracker.domain.task import Task`, `from task_tracker.infrastructure.storage import load, save`.
**Docstring:** `"""Tests for --global and --dir: which list a command works on (M7 and the PR #31 review)."""`

Run the move procedure. Step 5 expects `501 passed`. Commit: `test(cli): move the location tests into test_cli_location.py`.

---

### Task 11: test_cli_concurrency.py

**Files:**

- Create: `tests/test_cli_concurrency.py`
- Modify: `tests/test_cli.py`

**Source:** the whole `# --- #27: concurrent commands ---` section, to the end of the file.
**Module-private helpers:** `_commands_at_once`.
**Likely conftest imports:** `_answer_with`, `_stored`.
**Likely imports:** `io`, `subprocess`, `sys`, `from collections.abc import Iterator`, `from contextlib import contextmanager`, `from task_tracker import main`, `from task_tracker.domain.task import Task`, `from task_tracker.infrastructure.locking import locked`, `from task_tracker.infrastructure.storage import load, save`. This module holds the other three `task_tracker.cli.load` / `save` / `locked` patch sites — they move verbatim; the criterion "the patch targets still work" is proven when this module's tests pass.
**Docstring:** `"""Tests for concurrent commands (issue #27)."""`

Run the move procedure. Step 5 expects `501 passed`. After this task `tests/test_cli.py` should hold only its docstring, pylint comments, and imports — verify with `cat tests/test_cli.py`; if any test remains, it was missed by an earlier task: move it now into the module its section belongs to. Commit: `test(cli): move the concurrency tests into test_cli_concurrency.py`.

---

### Task 12: Remove test_cli.py and run the full gate

**Files:**

- Delete: `tests/test_cli.py` (its `# pylint: disable=too-many-lines` goes with it — acceptance criterion 4)
- Modify: `SUMMARY.md`, `TODO.md` (mark the entry done), issue #32 (comment + tick the boxes)

- [ ] **Step 1: Remove the empty module**

Confirm `tests/test_cli.py` holds no test (Task 11's check), then:

```bash
git rm tests/test_cli.py
```

- [ ] **Step 2: The suite gate**

Run: `uv run pytest --cov=task_tracker --cov-report=term -q`
Expected: `501 passed`, `TOTAL 493 0 100%`. The count is not lower than before (criterion 5) and coverage is 100% (criterion 5).

- [ ] **Step 3: The patch-target proof (criterion 3)**

Run: `grep -rn "task_tracker.cli.load\|task_tracker.cli.save\|task_tracker.cli.locked" tests/`
Expected: the same six sites as before the split — two in `tests/test_cli_list.py` (`task_tracker.cli.load`), one in `tests/test_cli_delete.py` (`task_tracker.cli.save`), three in `tests/test_cli_concurrency.py` (`load`, `save`, `locked`) — and the suite passes in Step 2, which is the real proof the targets still resolve.

- [ ] **Step 4: The clone gate (criterion 4)**

Run JSCPD the way the M8 verification did (`jscpd` 5.0.10 with super-linter's config, threshold 0 — see `SUMMARY.md` around the PR #25 lint fix; if Docker is available, `act` the Lint workflow as CLAUDE.md documents).
Expected: `No clones found` / 0 clones.

- [ ] **Step 5: The linter gate**

Local: `uv run ruff check . && uv run ruff format --check . && uv run pyright && uv run pre-commit run --all-files`.
CI versions over the recursive file set (`git ls-files -co --exclude-standard '*.py'`, per AGENTS.md): pylint, isort, black, flake8, mypy at the versions in the CI log, plus `uvx ruff==0.15.17 format --config .github/linters/.ruff.toml --check`. This is where Review Focus 2 is settled: if CI isort rejects the `conftest` import block, add `conftest` to `known_first_party` in `.github/linters/.isort.cfg`, re-run, and say so in the SUMMARY entry.
Expected: all clean.

- [ ] **Step 6: codespell**

Run: `codespell $(git ls-files)` (or the project's recorded invocation). Expected: clean.

- [ ] **Step 7: Paper**

Prepend the SUMMARY.md entry (what was removed, the gate numbers, the `_snapshot` deviation note). In `TODO.md`, tick the entry's boxes. Comment on issue #32 with the results and tick its four open checkboxes.

- [ ] **Step 8: Commit**

```bash
git add -A
git commit -m "test(cli): remove test_cli.py after the split"
```

Pushing and the PR into `develop` wait for the project owner (Global Constraints).

---

## Out of scope

- No changes under `src/` (the issue's patch-target criterion depends on that).
- No new tests, no renamed or re-parametrized tests, no coverage of `tests/` itself.
- `docs/implementation-plan.md` needs no change: this is not a milestone or decision change, it closes issue #32.
