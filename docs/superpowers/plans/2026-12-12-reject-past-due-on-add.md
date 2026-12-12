# Reject Past Due Dates on Add Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reject `add --due` values before today’s local calendar date while leaving `update --due` and stored overdue tasks unchanged.

**Architecture:** Add a CLI-only parser callable for `add --due` that reuses `_due` for format and naive-local-time validation, then compares calendar dates. Keep the domain model, storage, restore behavior, and update parser unchanged so the rule affects only new-task option validation.

**Tech Stack:** Python 3.14, argparse, datetime, pytest/pytest-cov, uv, ruff, pyright, Markdown.

**Spec:** `docs/superpowers/specs/2026-12-12-reject-past-due-on-add-design.md`

## Global Constraints

- Work on one `feature/reject-past-due-on-add` branch from `develop`; use a Conventional Commit and no AI-generation or co-author tags.
- Add a `TODO.md` feature entry before product code and prepend a `SUMMARY.md` entry before committing.
- Keep runtime dependencies empty; do not change domain, storage, locking, schema, task ordering, or `date_completed` behavior.
- `add` rejects a due date before today’s local calendar date with exit code 2 and creates no task file.
- Today and future dates remain valid for `add`; a bare date means local midnight.
- `update --due` may still set a past date, and `Task.restore` must accept existing past-due records.
- Keep total coverage at least 95% and follow failing-first test development.
- Use naive local time per D6; suppress the resulting ruff `DTZ005` finding on its source line with a reason rather than project-wide.

## Review Focus

- **Yesterday as a bare date or timestamp:** it must exit 2, name today’s boundary, and leave no file; Task 1 adds both parameterized cases.
- **Today’s boundary:** midnight today and later timestamps today must remain valid; Task 1 pins acceptance.
- **Update divergence:** yesterday remains valid through `update --due`; Task 1 pins this behavior so the shared parser is not accidentally tightened.
- **Existing stored overdue data:** restore and listing behavior remain unchanged; the existing domain/storage suites and focused regression run prove no new domain rule.
- **Documentation examples:** current `README.md` due-date examples are past relative to the current date and must use future dates; Task 1 checks both command examples and the rule text.

---

### Task 1: Add add-specific due-date validation

**Files:**

- Create: `docs/superpowers/specs/2026-12-12-reject-past-due-on-add-design.md` (approved draft)
- Create: `docs/superpowers/plans/2026-12-12-reject-past-due-on-add.md` (this plan)
- Modify: `src/task_tracker/cli.py:1-18,285-332,371-389`
- Modify: `tests/test_cli_add.py`
- Modify: `tests/test_cli_update.py`
- Modify: `README.md`
- Modify: `TODO.md`
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: `_due(text: str) -> datetime`, argparse `ArgumentTypeError`, and naive local `datetime`.
- Produces: `_today() -> date` and `_add_due(text: str) -> datetime`.
- Produces configuration: `_ADD_DUE_OPTION`, derived from `_DUE_OPTION` with `type=_add_due` and add-specific help.

- [ ] **Step 1: Prepare the branch and feature record**

Create or verify `feature/reject-past-due-on-add` from `develop` at `c323987dc1d1a546e4037a3a88059aacc26f0b5b`. Add `## [2026-12-12] Feature: Reject past due dates on add` to `TODO.md` with Objective, Approach, Tests, and Risks & Trade-offs. Record that today is accepted, update remains permissive, and domain/storage stay unchanged.

- [ ] **Step 2: Write the failing add tests**

In `tests/test_cli_add.py`, import `CLOCK` and add an autouse local fixture that patches `task_tracker.cli._today` to return `CLOCK.date()` (`2026-10-31`). Add a past-due test parametrized over `"2026-10-30"` and `"2026-10-30T23:59:59"`:

```python
with pytest.raises(SystemExit) as exit_info:
    main(["add", "Pay rent", "--due", due])
assert exit_info.value.code == 2
assert "today (2026-10-31)" in error_line
assert repr(due) in error_line
assert not project.exists()
```

Add a today-acceptance test using `"2026-10-31T00:00:00"` and assert the stored due value equals that datetime with exit 0. Keep the existing NOV_2 future-date tests under the same fixed today.

- [ ] **Step 3: Write the failing documentation checks**

Before editing `README.md`, run:

```bash
grep -nF 'cannot be before today' README.md
grep -nF 'past date' README.md
grep -nF -- '--due 2026-11-02' README.md
```

Expected: the first two exit 1; the third exits 0 because both command examples still contain the past date. Replace both `--due 2026-11-02` examples with `--due 2027-01-15`.

- [ ] **Step 4: Run focused tests and verify RED**

Run `uv run pytest tests/test_cli_add.py -q`.

Expected: the new tests fail because `_today`/`_add_due` do not exist and yesterday is currently accepted. Existing add tests may pass or fail only for the expected missing interfaces; do not weaken their assertions.

- [ ] **Step 5: Implement CLI-only date validation**

In `src/task_tracker/cli.py`:

- Import `date`.
- Add `_today() -> date` returning `datetime.now().date()` with an inline `# noqa: DTZ005` reason for naive local D6 time.
- Add `_add_due(text: str) -> datetime`: call `_due(text)`, compute today through `_today()`, and raise `argparse.ArgumentTypeError(f"due date must be today ({today.isoformat()}) or later, not {text!r}")` when `due.date() < today`.
- Add `_ADD_DUE_OPTION: dict[str, Any]` by copying `_DUE_OPTION`, replacing `type` with `_add_due`, and using help text that ends with `; cannot be before today`.
- Use `_ADD_DUE_OPTION` only for `add --due`; leave `_DUE_OPTION` and `update --due` unchanged.

- [ ] **Step 6: Re-run add tests and verify GREEN**

Repeat Step 4. Expected: yesterday cases exit 2 with no file, today/future cases pass, and all existing add tests pass under the fixed date.

- [ ] **Step 7: Write and run the update-past-date regression**

In `tests/test_cli_update.py`, use `fixed_clock`, save one task, run `main(["update", "1", "--due", "2026-10-30"])`, and assert exit 0 plus the stored past `datetime(2026, 10, 30)`. Run:

```bash
uv run pytest tests/test_cli_add.py tests/test_cli_update.py -q
```

Expected: all add and update tests pass; update specifically proves the past date remains allowed.

- [ ] **Step 8: Update README.md**

Replace both past due examples with `2027-01-15`. In the `add` command details, state that `--due` cannot be before today’s local date and that a bad value exits 2. In the `update` command details, state that `--due` may be changed to a past date. Update the exit-code list to include an add due date before today.

- [ ] **Step 9: Run full verification**

Run `uv run pytest --cov=task_tracker --cov-fail-under=95`, `uv run pyright`, `uv run ruff check .`, `uv run ruff format . --check`, and `uv run pre-commit run --all-files`. Expected: all pass with no domain/storage test changes and total coverage at least 95%.

- [ ] **Step 10: Record and commit**

Prepend a `SUMMARY.md` entry with the change, add/update rationale, RED/GREEN evidence, and verification results. Stage only the source, two test files, `README.md`, `TODO.md`, `SUMMARY.md`, approved design, and this plan:

```bash
git add src/task_tracker/cli.py tests/test_cli_add.py tests/test_cli_update.py README.md TODO.md SUMMARY.md docs/superpowers/specs/2026-12-12-reject-past-due-on-add-design.md docs/superpowers/plans/2026-12-12-reject-past-due-on-add.md
git commit -m "feat(cli): reject past due dates on add"
```
