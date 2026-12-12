# CLI Usability Design

## Intent

Make the installed CLI easier to learn and safer to use: show how to quote multiword task names, accept priority and status labels without regard to case without loosening validation, make completion dates visible, present every task listing as a real table, and document clean uninstallation. Deliver all of these related changes on one feature branch.

## Goals

- Explain in `add` and `update` help that names containing spaces must be double-quoted, with a concrete example such as `"Pay rent"`.
- Accept any uppercase, lowercase, or mixed-case spelling of the existing priority and status labels at the CLI, while rejecting every value outside those enums.
- Store and display canonical uppercase enum labels and keep invalid-option failures at exit code 2.
- Show a task's `date_completed` when it is `DONE`; show `-` when no completion date exists.
- Preserve the existing rule that leaving `DONE` clears `date_completed`.
- Render both `list` and `list --all` with the same six labeled columns: ID, Status, Priority, Due, Completed, and Name.
- Add user-facing installation, command-example, and uninstall documentation, including `uv tool uninstall task-tracker`.
- Keep the runtime standard-library-only and add regression tests before each implementation change.

## Non-goals

- Adding or renaming priorities, statuses, task fields, commands, or options.
- Accepting arbitrary near-matches, abbreviations, spaces within enum names, or non-enum values.
- Making stored JSON labels case-insensitive or changing the storage schema.
- Changing task ordering, timestamp rules, storage behavior, locking, or the exit-code/error-output contract.
- Adding a third-party table, terminal-width, or Unicode-width dependency.
- Truncating task names or adding terminal-width-responsive wrapping.
- Deleting task data during uninstall or changing shell configuration during uninstall.
- Splitting `cli.py` or changing the established domain/infrastructure/CLI layer boundaries.

## Anti-goals

- Accepting an invalid value merely because it resembles a valid label.
- Lowercasing or otherwise changing canonical stored values.
- A table that lets a task name inject rows, terminal controls, or misleading columns.
- Showing a stale completion date after a task leaves `DONE`.
- An uninstall instruction that suggests or causes deletion of `tasks.json` or `~/.task-tracker/tasks.json`.
- Silently breaking existing output-failure, empty-list, or escaping behavior while changing the successful listing format.

## Constraints and Current Behavior

- `README.md` is the product spec and currently says the completion date is not shown; that statement must be replaced, not preserved.
- `Task.update` already stamps `date_completed` on entry to `DONE`, retains it for `DONE` to `DONE`, and clears it on transition to `TO_DO` or `IN_PROGRESS`. Existing domain and CLI tests cover these transitions.
- CLI `choices` currently accept only uppercase labels before `Task` sees them. Case normalization belongs at the CLI boundary; domain enums and stored records remain unchanged.
- `add` positional `name` has no help description. `update --name` currently says only `new name`.
- Runtime dependencies are intentionally empty. `ARCHITECTURE.md` describes the standard-library-only constraint and requires `cli.py` to remain one module.
- Successful list output changes intentionally. Empty-list messages, sort order, error lines, terminal escaping, output encoding fallback, closed-stream handling, and broken-pipe behavior do not.
- Table borders must not be mistaken for task rows by tests or downstream readers of the new format. Test helpers that currently assume every line is a task must be updated accordingly.
- Table alignment uses the rendered cell strings after applying the existing unsafe-character escaping semantics. Preserve ordinary Unicode text as text; full grapheme-cluster and terminal-cell-width optimization is outside this slice because no runtime width dependency will be added.
- Work stays on one `feature/cli-usability` branch cut from `develop`, with atomic Conventional Commits, a `TODO.md` feature entry before implementation, and `SUMMARY.md` entries before commits.

## Approaches

### Shared six-column standard-library table — selected

Use one renderer and one schema for both `list` and `list --all`: ID, Status, Priority, Due, Completed, Name. Include an ASCII border, a labeled header, dynamic column widths, and `-` for missing dates.

- **Pros:** predictable output, one rendering path, explicit column names, and direct support for completion dates without a new dependency.
- **Cons:** plain `list` is wider even though open tasks always show `-` in Completed.

### Compact plain list and detailed `--all` — rejected by the owner

Keep Completed out of plain `list` and add it only for `list --all`.

- **Pros:** narrower everyday output.
- **Cons:** two schemas and more conditional rendering, which the owner declined in favor of consistency.

### Third-party table renderer — rejected

Use a table or terminal formatting package.

- **Pros:** some packages offer advanced width handling and styling.
- **Cons:** violates the project's standard-library-only runtime design and adds supply-chain cost for a small CLI.

### Domain-wide case normalization — rejected

Normalize labels in `Task` and stored records as well as the CLI.

- **Pros:** more entry points accept mixed case.
- **Cons:** expands the requested CLI behavior into domain and storage compatibility policy without need.

## Selected Design

### Help and validation

- `add NAME` help explains that a name containing spaces needs double quotes and includes an example containing a quoted multiword name.
- `update --name` help carries the same guidance and a quoted multiword example.
- Priority accepts exactly the case variants of `CRITICAL`, `HIGH`, `MEDIUM`, and `LOW`.
- Status accepts exactly the case variants of `TO_DO`, `IN_PROGRESS`, and `DONE`.
- Normalize case before checking `choices`; after normalization, argparse continues to enforce the enum list and exit 2 for invalid values.
- Help for priority and status says values are case-insensitive while continuing to display the canonical uppercase choices.
- An invalid add creates no list file. An invalid update leaves the existing file byte-for-byte unchanged.

### Completion behavior

- Entering `DONE` continues to set `date_completed`; `DONE` to `DONE` preserves it.
- Moving to `TO_DO` or `IN_PROGRESS` continues to clear it.
- A `DONE` row shows the timestamp in ISO 8601 form, matching existing datetime output.
- A non-`DONE` row shows `-` in Completed. Reopening a task therefore changes its row from its old timestamp to `-` without any new domain rule.

### Table output

Use this shape for non-empty listings; widths expand to fit the header and cell contents:

```text
+----+--------+----------+-----+---------------------+-----------+
| ID | STATUS | PRIORITY | DUE | COMPLETED           | NAME      |
+----+--------+----------+-----+---------------------+-----------+
|  1 | DONE   | HIGH     | -   | 2026-12-12T20:00:00 | Pay rent  |
+----+--------+----------+-----+---------------------+-----------+
```

- Both list forms always use all six columns.
- ID is right-aligned; all other cells are left-aligned.
- Missing Due and Completed values render as `-`.
- Names are not truncated, and embedded spaces are preserved inside the Name cell.
- Current tasks still precede done tasks under `--all`, with all existing ordering rules unchanged.
- Unsafe name characters are escaped before measuring and drawing cells so one task remains one row and cannot forge a cell or border. A literal table delimiter (`|`) in a name renders as `\x7c` for the same reason. The final output path must not double-escape those sequences.
- Empty listings keep their existing one-line messages instead of printing an empty table.
- Existing output error handling remains outside the table builder and keeps its current contract.

### Documentation

- Add a `README.md` Usage section with installation, one example per command, and uninstall instructions.
- Show quoted multiword names and mixed-case priority/status examples.
- Describe the six-column table, the Completed column, and the clearing behavior when a task leaves `DONE`.
- Document `uv tool uninstall task-tracker` and explicitly state that uninstalling the application does not remove project or global task files.
- Remove the obsolete statement that completion dates are not shown.
- Keep `ARCHITECTURE.md` unchanged unless implementation evidence requires a layer change; none is expected.

## Test Strategy

Work test-first and watch each new test fail for the expected reason before implementing it.

- Help tests: `add --help` and `update --help` include quoted multiword examples and case-insensitive priority/status guidance.
- Add/update parsing tests: uppercase, lowercase, and mixed-case forms of every enum label store the correct enum member.
- Rejection tests: unknown priorities and statuses still exit 2, list valid choices, and do not create or rewrite task data.
- Table tests: exact header and borders, all six columns, ID alignment, `-` placeholders, multiword names, dynamic widths, and consistent schema for both list forms.
- Completion tests: a `DONE` row shows its stored timestamp; after reopening, storage has `date_completed is None` and the row shows `-`.
- Regression tests: ordering, empty-list messages, escaped control characters, literal `|` delimiters in names, ordinary Unicode names, output encoding fallback, and broken-pipe behavior remain valid under the new format.
- Documentation checks: required Usage/uninstall text is present and the obsolete hidden-completion-date statement is absent.
- Run the full pytest suite with at least 95% total coverage, plus project formatting, type, pre-commit, and CI-equivalent lint checks.

## Builder Discretion

- Choose private helper names and signatures for enum normalization and table rendering; keep them in `cli.py`.
- Choose exact help wording provided it includes the required double-quote examples and case-insensitive guidance.
- Choose table padding implementation details and focused test organization while preserving the exact six-column schema and output safety rules.
- Keep commits small and atomic by concern: help/validation, table/completion output, and documentation may be separate commits on the same branch.
