# M15 Filter and Search in List Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
>
> **Revised 2026-12-24:** spec-gap audit gaps G1–G9 closed (see the revision changelog at the end).

**Goal:** Let a person narrow a long list with `list --priority P`, `list --status S`, `list --due-before DATE`, and `list --search TEXT`, combined with AND, in the usual order.

**Architecture:** Add one pure rule, `filter_tasks`, to `domain/task_list.py`: it keeps the tasks matching every given filter, in input order, and never sorts.
`cli.py` gains the four options on the existing `list` subparser, a small argparse action that refuses a repeated option, and the wiring in `_list`: filter first,
then split and order with the unchanged `current_tasks`/`done_tasks`, then choose the empty-list message. Storage, locking, the six-column table, and the
terminal-safety pipeline are untouched; `list` stays read-only.

**Tech Stack:** Python 3.14 standard library (argparse, datetime, enum), pytest/pytest-cov, uv, ruff, pyright, Markdown, GitHub issue and pull-request workflows.

**Spec:** [GitHub issue #61](https://github.com/rgoshen/task-tracker/issues/61) (M15: Filter and search in list), with `README.md` sections Requirements, Features, and Command reference as the standing product spec. The issue's four open questions are answered by its own proposals, adopted below; the search-scope proposal's condition ("once #60 exists") is met — M14 shipped in `v0.6.0`.

## Global Constraints

- Work on `feature/m15-filter-and-search`, branched from `develop`. No direct commits to `main` or `develop`; no co-author or AI-generation tags. Conventional Commits with lowercase scopes matching `[a-z0-9_-]+`.
- This plan and the M15 `TODO.md` entry are committed before implementation starts (the planning commit). Prepend `SUMMARY.md` before every commit; keep commits atomic and test-passing.
- Runtime dependencies remain `[]`. The domain → infrastructure → CLI direction remains enforced by `tests/test_architecture.py`; the filter rule lives in `domain/task_list.py`, option parsing and message choice stay in `cli.py`. Keep `load`, `save`, and `locked` imported at module level in `cli.py` (the tests patch those seams).
- Exit codes stay: 0 on success and on a filter that matches nothing; 2 for a bad option value (argparse); 1 for everything else, with one `task-tracker: error:` line and never a traceback.
- The four filters, each taking one value, combined with AND, applied before the current/done split so the usual order is unchanged (current: due date, priority rank, ID; done: date completed, ID):
  - `--priority P` (`-p`): exact priority match; input case-insensitive via the existing `_enum_label` + canonical `choices`, as on `add`/`update`.
  - `--status S` (`-s`): exact status match, same case handling. `--status DONE` implies `--all` (issue proposal), so it searches the done half instead of silently matching nothing.
  - `--due-before DATE` (`-D`): strictly before — a task due exactly at the given instant does not match, and a task with no due date never matches. Accepts `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SS` in local time through the existing `_due` converter (past dates allowed, unlike `add --due`; a UTC offset or malformed value exits 2). No `--due-after` (issue: only if asked).
  - `--search TEXT` (`-S`): case-insensitive substring match on the name **and the description** (issue proposal, adopted because #60 shipped). Case folding uses `str.casefold`, so `STRASSE` matches `Straße`. The text is used as given — no stripping, no word boundaries, no regular expression. An empty `--search ""` matches every task.
- A filter option given twice is a bad value: exit 2, even when both values are identical. `--all` keeps its harmless `store_true` repetition.
- With at least one filter given and nothing shown, print exactly `No matching tasks in <path>` and exit 0. With no filter, the existing messages stay byte for byte: `No current tasks in <path>` (plain `list`) and `No tasks in <path>` (`list --all`).
- `list` keeps exactly six columns, takes no lock, and never saves, with or without filters.
- argparse abbreviation stays at its default: on `list`, `--due` uniquely abbreviates `--due-before` and is accepted; `--s` is ambiguous (`--status`/`--search`) and exits 2. Documented, not special-cased.
- Work failing-first: observe each new test fail for the expected reason before the code that passes it. Total coverage stays at least 95% (it is 100% now); `[tool.coverage.run] patch = ["subprocess"]` stays.
- Update `README.md`, `docs/user-guide.md`, `docs/implementation-plan.md`, `CLAUDE.md`, `ARCHITECTURE.md`, `AGENTS.md`, and issue #61 together (Task 3). Leave the issue open until the implementation pull request merges.

## Review Focus

1. **Silent wrong scope:** `--status DONE` on the plain current-task scope would match nothing and read as "no done tasks exist"; `--status TO_DO --all` must still exclude done tasks. Task 2 pins DONE-implies-`--all` and the TO_DO/IN_PROGRESS scopes.
2. **Due-date boundary:** an inclusive `<=`, a midnight off-by-one, or matching undated tasks would silently show the wrong set. Tasks 1–2 pin strict `<` at date and datetime precision, past dates, and `due is None` exclusion.
3. **Caseless and description search:** a `lower()`-only match fails on `ß`; a name-only match misses description hits now that #60 shipped; trimmed or word-boundary matching would reject intended substrings. Tasks 1–2 pin `casefold`, description hits, substring semantics, and empty search.
4. **Combination and order:** OR-ing filters, or filtering after the current/done split, would widen results or drop the done half under `--all`. Tasks 1–2 pin AND across all four filters and the unchanged two-half order.
5. **Loud failures, quiet emptiness:** a bad value or repeated option must exit 2 before any file access; a corrupt file must still exit 1 and never be reported as "no matching tasks"; the no-filter empty messages must not drift. Task 2 pins each, and the existing `test_cli_list.py` stays green as the regression guard.

---

### Task 1: The Domain Filter Rule

**Files:**

- Modify: `src/task_tracker/domain/task_list.py`
- Modify: `tests/test_task_list.py`
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: `Task` (fields `name`, `description`, `priority`, `status`, `due`), the `Priority` and `Status` `StrEnum`s, and the module's existing `NOV_1`, `NOV_2`, `OCT_5`, `OCT_10` constants and `_done`/`_names` helpers.
- Produces: `filter_tasks(tasks: Sequence[Task], *, priority: Priority | None = None, status: Status | None = None, due_before: datetime | None = None, search: str | None = None) -> list[Task]` — matching tasks in input order, no sorting; `None` means the filter is absent. Task 2 calls it with exactly these keywords.

- [ ] **Step 1: Confirm the milestone record and the planning commit**

Confirm `git branch --show-current` prints `feature/m15-filter-and-search` and that this plan and the M15 `TODO.md` entry are committed:
`git log origin/develop..HEAD --oneline` shows the planning commit. If they are not — the plan was handed over uncommitted — prepend `SUMMARY.md` and commit
them as `docs(plan): plan M15 filter and search` before any test or product code. [G1] If the audit changed a decision, update the `TODO.md` entry first.

- [ ] **Step 2: Write the failing domain tests**

In `tests/test_task_list.py`, import `filter_tasks` and `timedelta`, and add:

- `test_filter_tasks_with_no_filters_keeps_every_task_in_input_order`: `[Task(3, "third"), _done(1, OCT_5), Task(2, "second")]` comes back equal, in that order, as a new list (`result is not tasks`).
- `test_filter_tasks_by_priority_keeps_only_that_priority_including_done_tasks`: `[Task(1, "open", priority=Priority.HIGH), Task(2, "low"), done-high]` where `done-high` is `_done(3, OCT_5)` (named `"done 3"`) with `priority` assigned `Priority.HIGH`; `priority=Priority.HIGH` yields `["open", "done 3"]` — the filter is scope-agnostic; scope stays with `current_tasks`/`done_tasks`.
- `test_filter_tasks_by_status_keeps_only_that_status`: `[Task(1, "open"), Task(2, "doing", status=Status.IN_PROGRESS), _done(3, OCT_5)]`; `status=Status.DONE` yields only the done task, `status=Status.TO_DO` only `"open"`.
- `test_filter_tasks_due_before_is_strict_and_skips_undated_tasks`: tasks due `NOV_1`, due `NOV_1 - timedelta(seconds=1)`, and with no due date; `due_before=NOV_1` yields only the one second before.
- `test_filter_tasks_search_ignores_case_in_name_and_description`: `[Task(1, "Buy milk"), Task(2, "Pay rent", description="MILK from the shared account"), Task(3, "Book dentist")]`; `search="mIlK"` yields `["Buy milk", "Pay rent"]`.
- `test_filter_tasks_search_casefolds_sharp_s`: `Task(1, "Straße")` matches `search="STRASSE"` (a `lower()` implementation fails here).
- `test_filter_tasks_search_is_a_substring_and_empty_matches_every_task`: on `[Task(1, "Buy milk"), Task(2, "Note", description="a   b")]`, `search="uy mil"` yields `["Buy milk"]`; `search=""` yields both; `search="   "` yields only `"Note"` (the text is used as given, not stripped).
- `test_filter_tasks_combines_every_filter_with_and`: `[Task(1, "Buy milk", priority=Priority.HIGH, due=NOV_1), Task(2, "Buy bread", priority=Priority.HIGH, due=NOV_2),
Task(3, "Pay milk", due=NOV_1), _done(4, OCT_5)]`; all four filters `priority=Priority.HIGH, status=Status.TO_DO, due_before=NOV_2, search="milk"` yield only
  `"Buy milk"` (task 2 fails the strict due bound, task 3 the priority, task 4 the status and the text).

- [ ] **Step 3: Run the domain tests and verify RED**

Run: `uv run pytest tests/test_task_list.py -q`
Expected: the module fails collection with `ImportError: cannot import name 'filter_tasks'` — the expected RED. A top-level import error takes the whole
module with it, so the existing tests in it error too; that is collection failure, not a regression. [G2] Then run
`uv run pytest tests -q --continue-on-collection-errors` and confirm the only errors are that one module's collection and every other module's tests pass.

- [ ] **Step 4: Implement `filter_tasks`**

Add the signature from the Interfaces block to `domain/task_list.py`. One comprehension ANDs the four conditions; each `None` filter short-circuits to true.
Casefold the needle once, then test membership in `task.name.casefold()` or `task.description.casefold()`. The due condition is
`task.due is not None and task.due < due_before`. Identity (`is`) compares the enums. Docstring: input order preserved, ordering stays with
`current_tasks`/`done_tasks`, `due_before` exclusive, `search` a casefolded substring of name or description with `""` matching everything. No new import
beyond what the module already has.

- [ ] **Step 5: Run the domain tests and verify GREEN**

Repeat Step 3. Expected: all pass, including the `ß` casefold and the strict boundary.

- [ ] **Step 6: Record and commit**

Prepend `SUMMARY.md` with the interface, the scope-agnostic decision, and RED/GREEN evidence. Commit `feat(task-list): filter tasks by priority, status, due, and text` with the two source files and `SUMMARY.md`.

### Task 2: The List Options and Wiring

**Files:**

- Modify: `src/task_tracker/cli.py` (imports, `_list`, `_build_parser`, one new action class)
- Create: `tests/test_cli_list_filters.py`
- Modify: `tests/test_cli_location.py` (two chosen-list filter tests)
- Modify: `tests/test_cli_concurrency.py` (read-command no-lock parametrization)
- Modify: `tests/test_cli_errors.py` (corrupt-file and directory-at-list-path parametrizations)
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: Task 1's `filter_tasks(...)`; the existing `_due`, `_enum_label`, `_PRIORITIES`, `_DUE_OPTION`, `current_tasks`, `done_tasks`, `_table`, and the `Status`/`Priority` enums; test helpers `_stored`, `_done`, `_listed_names`, `_table_rows`, `_assert_one_line_error`, and the `project` fixture.
- Produces: `list --priority P` (`-p`), `list --status S` (`-s`), `list --due-before DATE` (`-D`), `list --search TEXT` (`-S`); the `_Once` argparse action; the `No matching tasks in <path>` message. Task 3 documents exactly these spellings and messages.

- [ ] **Step 1: Write the failing command tests**

Create `tests/test_cli_list_filters.py` with the imports and pylint header of `tests/test_cli_list.py`, plus `_stored` from helpers and `datetime` from the standard library. Seed fixture (`_stored` builds the done HIGH task because `helpers._done` takes no priority):

```text
def _save_filter_case(path: Path) -> None:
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
```

The usual order is `Buy bread, Buy milk, Pay rent` current and `File taxes, Renew passport` done. Add:

- `test_list_priority_filter_keeps_the_usual_order`: parametrize `(["--priority", "HIGH"], ["Buy milk"])`, `(["--priority", "HIGH", "--all"], ["Buy milk", "Renew passport"])`, `(["--priority", "CRITICAL"], ["Buy bread"])`.
- `test_list_status_done_implies_all`: `["--status", "DONE"]` alone lists `["File taxes", "Renew passport"]`; `["--status", "IN_PROGRESS"]` lists `["Buy bread"]`; `["--status", "TO_DO", "--all"]` lists `["Buy milk", "Pay rent"]`.
- `test_list_due_before_is_strict_at_date_and_time_precision`: seed `Task(1, "midnight", due=NOV_1)`, `Task(2, "morning", due=NOV_1_MORNING)` where
  `NOV_1_MORNING = datetime(2026, 11, 1, 9, 0)` is a local constant with the `noqa: DTZ001` comment, and `Task(3, "undated")`. `--due-before 2026-11-01` prints
  the no-match line; `--due-before 2026-11-01T00:00:01` lists `["midnight"]`; `--due-before 2026-11-01T10:00:00` lists `["midnight", "morning"]`. On the fixture,
  `--due-before 2026-11-02 --all` lists `["Buy bread", "Buy milk", "File taxes"]` — the bound applies to the done half too, and the undated done task stays out.
- `test_list_due_before_accepts_past_dates`: seed `_stored(1, "Overdue", due=OCT_5)`; `--due-before 2026-11-01` lists it (the `add`-only today rule must not leak into the filter).
- `test_list_search_ignores_case_and_matches_descriptions`: on the fixture, `--search BUY` lists `["Buy bread", "Buy milk"]`; `--search transfer` lists `["Pay rent"]` (description only); `--search taxes` prints the no-match line (done-only hit, plain scope) while `--search taxes --all` lists `["File taxes"]`.
- `test_list_search_casefolds_sharp_s`: seed `Task(1, "Straße")`; `--search STRASSE` lists it.
- `test_list_search_is_a_substring_and_empty_matches_all`: `--search "uy mil"` lists `["Buy milk"]`; `--search ""` lists the same names as plain `list`.
- `test_list_filters_combine_with_and`: `--search buy --priority HIGH --due-before 2026-11-02` lists `["Buy milk"]`; adding `--status IN_PROGRESS` prints the no-match line.
- `test_list_with_no_match_prints_no_matching_tasks_and_exits_zero`: parametrize `["--search", "zzz"]` and `["--priority", "CRITICAL", "--status", "DONE"]`; assert exit 0, standard output exactly `f"No matching tasks in {project}\n"`, empty standard error, and unchanged file bytes.
- `test_list_filters_on_a_missing_or_empty_file_name_the_file_and_create_nothing`: parametrize no file / empty file with `["--search", "milk"]`, using the
  existing IDs `no file` / `empty file`; empty means `save([], project)` — a 0-byte file is corrupt JSON (exit 1) and belongs to the `test_cli_errors.py`
  extension, not here. [G4] Same exact message and exit 0; the missing file is still missing afterwards. On the empty file, `["--search", ""]` also prints the
  no-match line: a filter was given, even though it matches everything.
- `test_list_bad_filter_values_exit_two`: parametrize `(["--priority", "URGENT"], "invalid choice")`, `(["--status", "BAD"], "invalid choice")`, and
  `(["--due-before", value], "expected YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS")` for `"2026-13-45"`, `"2026-11-01T00:00:00Z"`, and `"yesterday"`; seed the fixture,
  capture bytes, assert `SystemExit` code 2, the option name **and the reason text** in standard error, no traceback, and unchanged bytes. The reason text is
  what makes these RED before implementation: today the same argv exits 2 with `unrecognized arguments`, which must not satisfy the test. [G3]
- `test_list_bad_value_exits_two_even_on_a_corrupt_file`: write `not json` to `project`; `["list", "--priority", "URGENT"]` raises `SystemExit` code 2 with
  `invalid choice`, not the exit 1 a corrupt file alone gives — parsing precedes any file access, and the file is unchanged. [G9]
- `test_list_filter_labels_are_case_insensitive`: `--priority hIgH` output equals `--priority HIGH`; `--status dOnE` equals `--status DONE`.
- `test_list_filter_options_cannot_repeat`: parametrize the four options with two different values each, plus `["--priority", "HIGH", "--priority", "HIGH"]` and `["--search", "", "--search", ""]`; assert `SystemExit` code 2 and `only once` in standard error.
- `test_list_short_and_long_filter_forms_match`: parametrize `(--priority, -p, HIGH)`, `(--status, -s, DONE)`, `(--due-before, -D, 2026-11-02)`, `(--search, -S, buy)`; long and short outputs are equal.
- `test_list_due_abbreviates_due_before`: `["--due", "2026-11-02"]` output equals `["--due-before", "2026-11-02"]` (argparse default abbreviation, pinned as accepted).
- `test_list_ambiguous_abbreviation_exits_two`: `["list", "--s", "x"]` raises `SystemExit` code 2 with `ambiguous` in standard error — `--s` could match
  `--status` or `--search`. Pins the documented default-abbreviation behavior against a later `allow_abbrev=False` or an option rename. [G6]
- `test_list_help_lists_the_four_filter_options`: `list --help` with `COLUMNS=200` exits 0; search the help body after the usage block, as the update-help
  test does, for `--priority`, `--status`, `--due-before`, `--search`. [G8]

Extend the integration parametrizations:

- In `tests/test_cli_location.py`, add two tests on the existing `chosen` fixture (params `global` / `dir`), beside `test_show_reads_the_task_in_the_chosen_list`:
  `test_list_search_reads_the_chosen_list` runs `main([*options, "list", "--search", "chos"])` and asserts exit 0, `Chosen` in the output, and `Project` not in
  it; `test_list_filter_no_match_names_the_chosen_list` runs `main([*options, "list", "--search", "zzz"])` and asserts exit 0 and standard output exactly
  `f"No matching tasks in {chosen_list}\n"` — the `global` param pins the message naming the home list. [G5]
- In `tests/test_cli_concurrency.py`, add `["list", "--search", "milk"]` to the read-command no-lock test; `.tasks.json.lock` stays absent.
- In `tests/test_cli_errors.py`, add `["list", "--priority", "HIGH"]` to the corrupt-file and directory-at-list-path parametrizations: exit 1, one error line, file unchanged.

No new `test_cli_output.py` or `test_cli_printable.py` cases: filters add no output branch — the table and the empty-message line go through the same `_show`/`_say`/`_printable` pipeline the existing `list` cases already pin.

- [ ] **Step 2: Run the command tests and verify RED**

Run: `uv run pytest tests/test_cli_list_filters.py tests/test_cli_location.py tests/test_cli_concurrency.py tests/test_cli_errors.py -q`
Expected: argparse rejects the four new options (exit 2 where the test expects 0, unrecognized-option errors elsewhere); the bad-value cases fail on the missing
reason text (`unrecognized arguments` today, not `invalid choice` or the date-form message); the new integration parametrizations fail the same way. Existing
behavior stays green; no missing-import or fixture error is an acceptable RED.

- [ ] **Step 3: Implement the options, the action, and the wiring**

In `cli.py`, extend the `task_tracker.domain.task_list` import with `filter_tasks`.

Add `_Once(argparse.Action)` beside `_ShowVersion`, with the same `__call__` signature: when `getattr(namespace, self.dest)` is not `None`, raise `argparse.ArgumentError(self, "may be given only once")`; otherwise set the value. argparse turns that into `parser.error` and exit 2. All four filter destinations default to `None`, so `--search ""` still counts as given.

On the `listing` subparser add, each with `action=_Once`:

- `--priority`/`-p`: `type=_enum_label`, `choices=_PRIORITIES`, help `only tasks with this priority (case-insensitive)`.
- `--status`/`-s`: `type=_enum_label`, `choices=[status.value for status in Status]`, help `only tasks with this status (case-insensitive; DONE implies --all)`.
- `--due-before`/`-D`: reuse `_DUE_OPTION` (type `_due`, metavar `DATETIME`), overriding help to `only tasks due before this local date or date and time (exclusive)`.
- `--search`/`-S`: metavar `TEXT`, help `case-insensitive text to find in the name or description`.

Rewrite `_list` to: call `filter_tasks(load(path), priority=..., status=..., due_before=args.due_before, search=args.search)`, converting the checked choice
strings with `Priority(args.priority)` / `Status(args.status)` only when not `None`; compute `include_done = args.include_done or args.status == Status.DONE.value`;
build `shown` with the unchanged `current_tasks`/`done_tasks` calls. When `shown` is empty and any of `args.priority`, `args.status`, `args.due_before`,
`args.search` is not `None`, return `[f"No matching tasks in {path}"]`; otherwise keep the existing scope message byte for byte. No `locked`, no `save`, no table change.

- [ ] **Step 4: Run focused and neighboring tests and verify GREEN**

Repeat Step 2, then run `uv run pytest tests/test_cli_list.py tests/test_cli_location.py tests/test_cli_output.py tests/test_cli_printable.py tests/test_architecture.py -q`.
Expected: all pass — the new behaviors, the unchanged no-filter messages and ordering, the chosen-list reads, the no-lock contract, and the layer rules.

- [ ] **Step 5: Record and commit**

Prepend `SUMMARY.md` with RED/GREEN evidence, the short-form choices (`-D` reuse, `-S` new), and the message rule. Commit `feat(cli): filter and search in list` with every file named in this task and `SUMMARY.md`.

### Task 3: Synchronize Every Documentation Record

**Files:**

- Modify: `README.md`
- Modify: `docs/user-guide.md`
- Modify: `docs/implementation-plan.md`
- Modify: `CLAUDE.md` (project-state summary)
- Modify: `ARCHITECTURE.md` (layer contents)
- Modify: `AGENTS.md` (milestone range)
- Modify: `SUMMARY.md`
- Update: GitHub issue #61

**Interfaces:**

- Consumes: all behavior from Tasks 1–2 and their passing tests; the exact spellings, messages, and exit codes in Global Constraints.
- Produces: synchronized user/reference/milestone/agent documentation and an updated issue with resolved decisions and verified acceptance boxes. No product code changes.

- [ ] **Step 1: Run failing documentation checks**

Run:

```bash
grep -nF -- '--due-before' README.md
grep -nF -- '--search' README.md
grep -nF 'No matching tasks' README.md
grep -nF -- '--due-before' docs/user-guide.md
grep -nF '### M15.' docs/implementation-plan.md
grep -nF 'filter_tasks' ARCHITECTURE.md
grep -nF 'M15' CLAUDE.md
```

Expected before edits: every command exits 1.

- [ ] **Step 2: Update all user and project records**

In `README.md`:

- Add filter examples to the usage and command-reference blocks: `task-tracker list --priority HIGH`, `task-tracker list --status DONE`, `task-tracker list --due-before 2026-11-01`, `task-tracker list --search milk`, and one combined example.
- Extend the `list` reference bullet: the four filters and their short forms; AND combination; the usual order unchanged; `--status DONE` implies `--all`;
  `--due-before` exclusive, undated tasks never match, past dates accepted; `--search` a case-insensitive substring of name and description, `""` matching
  everything; one value per option, a repeat exits 2; `No matching tasks in <path>` with exit 0 when a filter matches nothing, and the no-filter messages unchanged.
  Carry over the M14 option-looking-value rule: a search text such as `-x` must be written `--search=-x`, as for `--description`, because argparse reads a
  separate `-x` as an option and exits 2. [G7]
- Options table: add `--due-before DATE` / `-D` and `--search TEXT` / `-S` rows marked list-only; extend the scope prose (`--priority`/`-p` now also on `list`, `--status`/`-s` on `update` and `list`). Note the `-s`/`-S` Shift pair (both read-only) and that `--due` on `list` abbreviates `--due-before`.
- Exit-code 2 list: add an unknown `list` priority/status value, a `--due-before` that is not a local date or date and time, and a filter option given twice.
- Features: add feature 9 (narrow the list with the four filters). Keep the command count at seven — no new command.

In `docs/user-guide.md`, add a "Narrow the list" section after "Add and list tasks": one example per filter and one combined, the no-match line, `--status DONE`
showing finished tasks without `--all`, a pointer that `--search` also reads descriptions, and the `--search=-x` spelling for a text that looks like an option.
Extend the exit-code 2 bullet with the three new bad-value cases.

Append `### M15. Filter and search in list (#61)` to `docs/implementation-plan.md`, linking this plan. Tick only acceptance criteria proven by Tasks 1–4.
Record the decisions: the four adopted issue proposals (DONE implies `--all`; search covers descriptions because #60 shipped; no repetition; exclusive
`--due-before`, no `--due-after`), the short forms `-p`/`-s`/`-D`/`-S` and their rationale, `casefold` substring semantics, empty search matching everything,
`filter_tasks` placement and scope-agnosticism, the message rule, and the accepted default abbreviation. Update the Global Constraints option line with the
list filter pairs without rewriting historical milestones.

Update `CLAUDE.md` project state through M15 (nine features, milestone range M0–M15, issue mapping M15 #61). Update `ARCHITECTURE.md`: `task_list.py` gains `filter_tasks`; the `cli.py` line names the list filters; `list` stays among the read-only commands that take no lock. Update `AGENTS.md`'s milestone range to M0–M15.

- [ ] **Step 3: Verify documentation and real CLI behavior**

Re-run Step 1; expect every check to succeed. Check relative Markdown links and scan the changed documents for stale claims ("eight features", "M0–M14", options without short forms).

From the repository root, exercise the real entry point in a fresh directory:

```bash
repo=$PWD
scratch=$(mktemp -d)
cd "$scratch"
uv run --project "$repo" task-tracker add "Buy milk" --priority HIGH --due 2099-01-15
uv run --project "$repo" task-tracker add "Pay rent" --due 2099-01-16 -m "weekly transfer"
uv run --project "$repo" task-tracker add "File taxes"
uv run --project "$repo" task-tracker done 3
uv run --project "$repo" task-tracker list --priority HIGH
uv run --project "$repo" task-tracker list --status DONE
uv run --project "$repo" task-tracker list --due-before 2099-01-16
uv run --project "$repo" task-tracker list --search TRANSFER
uv run --project "$repo" task-tracker list --search buy --priority HIGH
uv run --project "$repo" task-tracker list --search zzz
cp tasks.json before.json
uv run --project "$repo" task-tracker list --status BAD
uv run --project "$repo" task-tracker list --priority HIGH --priority LOW
cmp tasks.json before.json
cd "$repo"
```

Expected: the priority filter shows only "Buy milk"; `--status DONE` shows "File taxes" without `--all`; `--due-before` shows only "Buy milk" (strict bound,
undated done task excluded); `--search TRANSFER` finds the description; the combined filter shows "Buy milk"; `--search zzz` prints
`No matching tasks in <path>` with exit 0; the bad status and the repeated option each exit 2; `cmp` proves the reads and refusals wrote nothing. Record the
observed exit codes (`echo $?` after the failing commands) in `SUMMARY.md`.

- [ ] **Step 4: Run the Markdown gates and commit the records**

Run Prettier, markdownlint, textlint's terminology rule, and codespell at the CI-pinned versions on every changed Markdown file (the terminology rule flags bare `README` without `.md` and unhyphenated `Tradeoffs`; prose names the runner OS capitalized). Fix findings without weakening configuration.

Edit issue #61: replace the four open questions with the adopted decisions, amend the search acceptance criterion to "matches the name or description, ignoring case" (the proposal's condition is met), link this plan, and tick only boxes proven by the tests and the exercise above. Keep the issue open until the pull request merges.

Prepend `SUMMARY.md` with the documentation, real-command, and gate evidence. Commit `docs(cli): document list filters and search` with every file named in this task and `SUMMARY.md`.

### Task 4: Full Quality Gate, Push, and Draft Pull Request

**Files:**

- Modify: `SUMMARY.md` (and any file a gate finding legitimately fixes)

**Interfaces:**

- Consumes: the complete branch from Tasks 1–3.
- Produces: a verified, pushed branch and a draft pull request targeting `develop`.

- [ ] **Step 1: Run the complete local quality gate**

Run the six commands in [M13 Task 6, Step 4](2026-12-16-m13-version-and-done.md#task-6-update-the-reference-user-guide-and-milestone-record), starting with `uv run pytest --cov=task_tracker --cov-fail-under=95`.
Expected: every command passes and total coverage stays at least 95% (100% now). Then run super-linter's remaining Python and Markdown checks at the CI-pinned
versions, using `git ls-files -co --exclude-standard '*.py'` for Python: black, flake8, isort, pylint, mypy, markdownlint, Prettier, textlint, codespell, jscpd.
Resolve findings introduced by this branch without weakening linter configuration; commit any fix with its own `SUMMARY.md` entry.

- [ ] **Step 2: Push and open the draft pull request**

Confirm `git status --short` shows no changes except the pre-existing untracked `.agents/` directory, and `git log origin/develop..HEAD --oneline` holds the atomic planning, feature, and documentation commits. Run `git push -u origin feature/m15-filter-and-search`, then open a draft pull request with base `develop` and head `feature/m15-filter-and-search`.

Use title `feat(cli): filter and search in list`. The body links #61, summarizes the four filters and their combination, records the adopted issue proposals and the short-form decisions, lists the verification commands and the real CLI scenario, and notes that `list` stays six columns, read-only, and lock-free. Return the draft pull-request URL and any checks that could not be run locally.

## Revision changelog

Spec-gap audit, 2026-12-24: nine findings (none Material, 3 Should-fix, 4 Minor, 2 Note), all accepted and closed below.

| Gap | Summary                                                                                                             | Where closed      |
| --- | ------------------------------------------------------------------------------------------------------------------- | ----------------- |
| G1  | The planning commit is now an explicit conditional step, not a presupposition.                                      | Task 1, Step 1    |
| G2  | The domain RED expectation names the module-wide collection error and checks the rest of the suite separately.      | Task 1, Step 3    |
| G3  | Bad-value tests assert the reason-specific error text, so they are RED before implementation.                       | Task 2, Steps 1–2 |
| G4  | "Empty file" is pinned to `save([], project)`; a 0-byte file belongs to the corrupt-file tests.                     | Task 2, Step 1    |
| G5  | Chosen-list coverage moves to the `chosen` fixture in `test_cli_location.py`, parametrized over `global` and `dir`. | Task 2, Step 1    |
| G6  | The documented `--s` ambiguity now has a pinning test.                                                              | Task 2, Step 1    |
| G7  | The `--search=-x` spelling is documented in the README.md bullet and the user guide, as for `--description`.        | Task 3, Step 2    |
| G8  | The help test drops the false usage-wrap premise and keeps the search-after-usage instruction.                      | Task 2, Step 1    |
| G9  | A corrupt-file plus bad-value case pins exit 2 before any file access directly.                                     | Task 2, Step 1    |
