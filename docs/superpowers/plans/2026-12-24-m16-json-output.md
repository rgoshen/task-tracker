# M16: JSON output implementation plan

> **For implementation:** Use `subagent-driven-development` or `executing-plans` to work through the checkboxes.

**Goal:** Give scripts a stable way to read the selected tasks without parsing a table or opening `tasks.json`.

**Architecture:** Load and select tasks exactly once. Only the final representation changes: `list --json` returns one array, and `show ID --json` returns one object. Reuse storage's conversion of validated tasks to records, but test the public schema independently of the storage implementation.

**Tech stack:** Python 3.14.7 standard library; pytest and pytest-cov via uv. No runtime dependency or storage migration.

**Spec:** [Issue #62](https://github.com/rgoshen/task-tracker/issues/62), `README.md` (Command reference and Task object). Adopt the issue's proposals: `show` exists, so include it; leave `add` and the other mutations alone; permit additive fields; apply [#61](https://github.com/rgoshen/task-tracker/issues/61) selection before rendering.

## Global constraints

- `--json` is a long-only `list`/`show` option. Location options stay before the command. Existing human output, help/version exits, and error handling keep their contracts.
- Keep commands and output in `src/task_tracker/cli.py`, with its patchable `load`, `save`, and `locked`. Both commands remain read-only, including for legacy or missing files.
- Normal output is one UTF-8 JSON document plus a newline, no BOM, banner, path, prompt, or summary. Object key order and whitespace are not public interfaces. Additions are compatible; removing or renaming a field or incompatibly changing its type or meaning requires a major version.
- Work failing-test first; use a test-passing Conventional Commit per task and prepend `SUMMARY.md` before each. This plan does not mark M16 shipped.

## Review focus

1. Test JSON IDs against the human selection, not disk order (Task 1); repeat with M15 filters (Task 3).
2. Pin all eleven fields, nullable dates, and pre-description records to literal expectations (Tasks 1–2).
3. Distinguish no matches (`[]`, success) from a bad record or missing requested ID (empty stdout, failure).
4. Test raw UTF-8 bytes under an ASCII stdout configuration as well as exact decoded text (Task 1).
5. Exercise both the machine writer and the existing output-failure handling with real pipes/descriptors (Tasks 1–2).

### Task 1: Ship the list representation

**Files:** `src/task_tracker/infrastructure/storage.py`, `src/task_tracker/cli.py`, `tests/test_cli_list.py`, `tests/test_cli_output.py`, `tests/test_cli_concurrency.py`. Verify storage against `tests/test_storage.py`.

- [x] In `tests/test_cli_list.py`, reuse `_save_main_case`: plain JSON IDs must be `[3, 2, 1, 5]`; with either `--all` or `-a` they must be `[3, 2, 1, 5, 6, 4]`. Check the same IDs from `_table_rows` and empty stderr. Missing file, stored empty array and DONE-only default view must each produce exactly `[]` plus newline, exit 0, and leave the filesystem unchanged.
- [x] Seed a known task via `helpers._stored`; assert the parsed object against independently written values for every key below. Also seed a legacy record missing `description`: JSON must supply `""` without rewriting the file. A later invalid record must produce exit 1, empty stdout, and one existing diagnostic even if the first record was valid.
- [x] Add a subprocess case with stdout piped and `PYTHONIOENCODING=ascii`. Use `café`, an emoji, a quote, a literal backslash, a pipe, a newline, ESC, a C1 control and a directional mark in task text.
      Assert literal UTF-8 bytes for café and the emoji. Check the raw sequences for ESC, U+0085 and U+202E are absent, then parse and assert exact original text including those three characters. Repeat on a text-only capture stream.
- [x] Exercise partial writes with a binary sink accepting at most three bytes per write. Assert the collected bytes decode to the full expected document including the newline, flush succeeds, and exit is 0.
      Parameterize zero and `None` returns after a prefix: exit 1, one output diagnostic, no retry loop. A descriptorless text sink that raises `UnicodeEncodeError` must likewise exit 1 without a traceback.
- [x] Run each new case with `uv run pytest tests/test_cli_list.py tests/test_cli_output.py -k json`. First failure should be unrecognized `--json`; after the flag exists, check that later failures identify the missing behavior before implementing it.
- [x] Rename `_to_record(task)` to `task_record(task: Task) -> dict[str, Any]` in `infrastructure/storage.py` and use it from `save` and the CLI. Keep `_to_json_value` and on-disk formatting as they are.
      Add `--json` (`store_true`, `dest="json_output"`) on `listing`. Annotate `_list(args: argparse.Namespace, path: Path) -> list[str] | bytes`; serialize the final `shown` before the empty-message or table branch. Do not serialize the original `load` result or read the file a second time.
- [x] For machine output return UTF-8 `bytes` containing the complete document and its newline; leave existing handlers' human `list[str]` result intact. Encode using `json.dumps(..., ensure_ascii=False)`.
      To preserve terminal safety without changing decoded values, replace any remaining literal `_UNSAFE` characters in the serialized text with JSON `\uNNNN` escapes before appending the newline. Never use `_escape` (`\xNN` is invalid JSON).
- [x] Extend `_show(lines: list[str] | bytes, prog: str) -> int`: write bytes to stdout's binary buffer, or the UTF-8-decoded string directly to a text-only replacement. Keep writes and flush inside the current output error boundary; skip absent stdout as today. Do not reconfigure global streams or send JSON through `_say`/`_printable`. Keep stderr on the human-safe path.
- [x] Advance by the count accepted (bytes for binary, characters for text) until the trailing newline is written; treat zero or `None` as an output failure. Return success only after flushing.
      Handle text encoding errors as output failures. Keep the quiet broken-pipe behavior and discard buffered output on real stdout failures; skip descriptor cleanup for descriptorless streams. Update `_say`'s docstring to describe human output.
- [x] Extend `tests/test_cli_output.py` with `list --json` in `_OUTPUT_COMMANDS` and the short already-closed pipe test (retain platform skips). For the large broken-pipe case read a small prefix, not an entire JSON line, before closing the reader. Assert existing exit codes and diagnostics, including no second error at process exit.
- [x] Add `list --json` to `test_read_commands_take_no_lock_and_create_no_lock_file`. Run `uv run pytest tests/test_cli_list.py tests/test_cli_output.py tests/test_cli_concurrency.py tests/test_storage.py tests/test_architecture.py`. All applicable cases must pass before committing `feat(cli): add JSON output for list`.

### Task 2: Reuse the same contract for one task

**Files:** `src/task_tracker/cli.py`, `tests/test_cli_show.py`, `tests/test_cli_output.py`, `tests/test_cli_concurrency.py`.

- [x] Add a round-trip test: for the fully populated DONE fixture used by the existing show tests, `show 1 --json` returns the literal record (including due and completion strings) and equals the element in `list -a --json`. Assert a bare object, exit 0 and empty stderr. Use `helpers._rewrite_by_hand(project)` before invoking either command; verify both preserve the hand-formatted bytes.
- [x] Test `show 99 --json`: exit 1, no stdout, exact `task-tracker: error: No task with ID 99` plus newline. An invalid ID and `add name --json` each exit 2 during parsing, emit no stdout, and do not modify storage. Both supported subcommands advertise the flag in their own help.
- [x] Run `uv run pytest tests/test_cli_show.py -k json` and observe the parser failure. Then add the same option to `show`; change `_show_task(args: argparse.Namespace, path: Path) -> list[str] | bytes` and branch only after successful `find`. Share a single CLI JSON encoder between list and show, consuming records for either shape.
- [x] Include `show 1 --json` in `_OUTPUT_COMMANDS` and in `test_read_commands_take_no_lock_and_create_no_lock_file`. Run `uv run pytest tests/test_cli_show.py tests/test_cli_output.py tests/test_cli_printable.py tests/test_cli_concurrency.py`. Commit `feat(cli): add JSON output for show` once green.

### Task 3: Document and verify the public interface

- [ ] In `README.md`, add both invocations, `list -a --json`, an empty array, and a complete object example. Document `id` (positive JSON integer); `name`, `description` (strings; empty description is `""`); `status` (`TO_DO`, `IN_PROGRESS`, `DONE`); `priority` (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`); and the timestamps below. Explain success/error streams, ordering, and compatibility for scripts.
- [ ] `created`, `updated`, `start`, `stop` are required timestamp strings; `due` and `date_completed` are timestamp strings or `null`. All timestamps use local `YYYY-MM-DDTHH:MM:SS` without offset or fractional seconds. All eleven keys are always present. Tell consumers to ignore unknown keys.
- [ ] Update `docs/user-guide.md` with a working example, `ARCHITECTURE.md` with the two output paths, and `docs/implementation-plan.md` with the M16 decisions. Sync the milestone references in `CLAUDE.md`/`AGENTS.md` and record the decisions on #62 when implementing. Leave version files to release automation.
- [ ] **Integration with #61:** The starting `develop` has no filters. Do not add a parallel filtering implementation. Once #61 lands, integrate its `develop` commit and test through the combined parser: exercise a matching filter with `--all`, a DONE selection, and a no-match query.
      Compare ordered IDs with table rows and require JSON `[]` for no matches. If #62 lands first, record this as an outstanding cross-issue check on #61; do not claim it passed.
- [ ] Run `uv run pytest --cov=task_tracker --cov-fail-under=95`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pyright`, and `uv run pre-commit run --all-files`. Check changed Markdown with the repository's lint configuration and verify documented examples against the command.
      Commit the contract as `docs(cli): document the JSON interface` (include the integration tests in a separate `test(cli):` commit when available).
