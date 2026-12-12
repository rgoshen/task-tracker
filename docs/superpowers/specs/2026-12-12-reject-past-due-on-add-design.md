# Reject Past Due Dates on Add Design

## Intent

Prevent a new task from being created with a due date before the current local date, while preserving the ability to update an existing task to a past due date and restoring existing overdue records.

## Goals

- Reject `add --due` values whose calendar date is before today's local date with argparse exit code 2.
- Accept today's date and all future dates.
- Keep `update --due` accepting past dates.
- Create no task file when `add` rejects a due date.
- Document the add/update difference in `README.md`.

## Non-goals

- Changing domain task rules, storage, task status, due-date sorting, or `date_completed` behavior.
- Restricting `update --due` or `Task.restore`.
- Rejecting a today timestamp merely because its time has passed.
- Adding an override flag.

## Anti-goals

- Rejecting existing or restored overdue tasks.
- Comparing timezone-aware values or introducing UTC into D6 naive local-time handling.
- Making a bad add due date exit 1 or create an empty task file.

## Constraints

- `README.md` is the product spec.
- CLI option failures exit 2 and print one argparse error without a traceback.
- Dates remain naive local values; a bare date means midnight.
- The shared `_due` parser currently serves both `add` and `update`.
- Keep runtime dependencies empty and do not change domain or infrastructure behavior.

## Approaches

### Add-specific CLI validation — selected

Give `add --due` a parser callable that uses the existing `_due` result and rejects `due.date() < datetime.now().date()`. Keep `_due` for `update`.

- **Pros:** narrow behavior change, exit code 2, no file side effect, and existing overdue records remain valid.
- **Cons:** the calendar-date rule lives at the CLI boundary rather than in the domain model.

### Domain constructor rule — rejected

Reject past due values inside `Task` creation.

- **Pros:** every construction path obeys one rule.
- **Cons:** would interfere with restored historical records and broader task construction beyond the requested command behavior.

### Shared parser rule — rejected

Change `_due` itself to reject past dates.

- **Pros:** one parser for both commands.
- **Cons:** would also forbid the explicitly allowed past-due behavior on `update`.

## Selected Design

- Today is accepted all day; compare calendar dates, not exact instants.
- Yesterday and earlier dates are invalid for `add`.
- The argparse error names the supplied date and today's boundary, following the existing one-error-line contract.
- `update --due` continues through the existing `_due` parser and may set a past date.
- `Task.restore` and stored past-due records remain unchanged.
- The implementation remains in `cli.py`; no new dependency or schema change.

## Test Strategy

Work test-first:

- `add` with yesterday exits 2, names the boundary, and creates no file.
- `add` with today and a future date exits 0 and stores the normalized due date.
- `update` with a past date exits 0 and stores it.
- Existing restore behavior for past due records remains covered.
- Run the full pytest suite with at least 95% total coverage plus project lint and type checks.

## Documentation

Update the `README.md` add and update descriptions so `--due` for `add` states that the date cannot be before today, while `update` explicitly permits a past date.
