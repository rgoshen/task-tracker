# Architecture

task-tracker is a single-user task-list CLI: Python 3.14, and the standard library only at runtime (`dependencies = []` in `pyproject.toml`). One run parses
argv with argparse in `cli.py`, picks the list file with `list_path`, loads the list, applies the domain rules, and — for `add`, `update`, `done` and `delete` — saves
it under the lock; `main` prints the lines and returns the exit code: 0 on success, 2 for a bad option value, 1 for anything else, with one
`task-tracker: error:` line on standard error and never a traceback. `README.md` is the product spec; `docs/implementation-plan.md` holds the milestones and
the decisions this file links to.

## The three layers

Three layers under `src/task_tracker/`, depending only downward: `domain`, then `infrastructure`, then `cli`.

- What enforces it: `tests/test_architecture.py` reads every module's imports with `ast` and fails when a layer imports upward, uses a relative import, or
  names the bare `task_tracker` package; when `domain` imports a file or terminal module (`os`, `sys`, `pathlib`, `json`, `tempfile`, `shutil`, `argparse`) or
  calls `print`, `open` or `input`; when `infrastructure` imports `argparse`; and when a layer holds no modules.
- `domain/` — what a task is and the rules over a list:
  - `priority.py` and `status.py` (the `Priority` and `Status` `StrEnum`s).
  - `task.py` (the `Task` dataclass, `Task.restore` for rebuilding a stored task, `Task.update` for changing one, and `as_naive_datetime`, the one home of the
    D6 date rule).
  - `task_list.py` (`next_id`, `find`, `filter_tasks`, `current_tasks`, `done_tasks`).
  - Pure: no file or terminal import.
- `infrastructure/` — the files:
  - `storage.py` (`load` and `save`, the atomic JSON write, and `task_record`, the one conversion from a task to its stored fields, which `save` and the
    `--json` output share).
  - `location.py` (`list_path`, the one place that chooses the list file, and `_expanded`, the one home-directory lookup for `--global` and a leading `~`;
    `HomeDirectoryError` carries the reason and `main` adds the hint).
  - `locking.py` (`locked`, the exclusive list lock of #27).
  - It may import `domain` and knows nothing of the command line.
- `cli.py` — `main()`, the parser (`_build_parser`, with the top-level `--version`/`-V`/`-v` option whose `_ShowVersion` action reads the installed distribution
  metadata when the flag is used), the `add`, `list` (with `list --all` and the M15 filters `--priority`, `--status`, `--due-before`, and `--search`, whose `_Once`
  action refuses a repeated filter), `show`, `update`, `done` (`_update` with `status` defaulted to `DONE`), and `delete` commands, and
  the two output paths: human lines (`_printable`, `_say`) and the `--json` document (`_json_document`, `_write_document`), both printed by `_show`. `list` stays a
  read-only command that takes no lock. `__init__.py` reexports `main` for the `task_tracker:main` entry point.

## Where new code goes

- A new rule about a task or a list — numbering, ordering, a field check — goes in `domain/`: `task.py` for one task, `task_list.py` for a list. It stays
  pure; the architecture test fails on a file or terminal import or a `print`, `open` or `input` call there.
- A new storage format, or a change to how the list is read or written, goes in `infrastructure/storage.py`; a new kind of list location goes in `location.py`;
  a new mutual-exclusion need goes in `locking.py`. Read Known leaks first: `Path` is the handle every command carries.
- A new command goes in `cli.py`: its options in `_build_parser`, its body in a private function that loads, changes and saves (a write command inside
  `locked(path)`), and returns its lines to `main`, which prints them. Keep `load`, `save` and `locked` imported at module level: the tests patch
  `task_tracker.cli.load`, `task_tracker.cli.save` and `task_tracker.cli.locked`.

## Why `cli.py` stays one module

The commands and their tests meet at three names: the tests patch `task_tracker.cli.load`, `task_tracker.cli.save` and `task_tracker.cli.locked`, so splitting
the commands into their own modules would change those targets. The file is still one concern — parse, run one command, print — and `main()` fits on one
screen. The M8 "Decided" block records the decision, and the Decisions section below links it. The test tree was split by command in #32
(`tests/test_cli_add.py` and friends), but the patch targets did not move.

## Two output paths

`main` runs one command and `_show` prints the result, and the result has two shapes (#62). Human output is a list of lines, each through `_printable` and
`_say`: escaped for the terminal, then encoded by the stream. Machine output (`--json`) is one UTF-8 bytes document: `_json_document` serializes the
selection's `task_record`s with `ensure_ascii=False` — text stays text, as in the storage file — and escapes what is left of `_UNSAFE` as JSON `\uNNNN`,
because `_escape`'s `\xNN` form is not valid JSON.

`_write_document` writes the bytes to stdout's binary buffer, so an ASCII-configured stdout still receives UTF-8, advancing by the count each write accepts;
a write that accepts none is an output failure. A text-only stream without a buffer takes the decoded string directly. Both shapes meet at `_show`'s one error
boundary: a failed write, a refused encoding, or a stopped sink is one `task-tracker: error:` line and exit 1, a broken pipe stays quiet, and the
discard-at-exit recipe still applies — now skipping streams with no descriptor. Stderr always stays on the human-safe path.

## Why there is no `Store` protocol

M8 asked whether swapping JSON for SQLite would touch only the storage code. It would not; Known leaks lists what it would touch. A `Store` protocol with one
adapter would be a hypothetical seam. It gets built when a second backend is real, and the leaks are what that work would fix first.

## Known leaks

What a second storage backend would trip on first, from the M8 analysis:

- `Path` is the store handle: `main`, every command, and the message an empty list prints (`No tasks in <path>`) all carry a `Path`, not a store.
- `main` catches only `ValueError` and `OSError`; `sqlite3.Error` is neither, so a second backend's errors would escape as tracebacks.
- Every command loads and saves the whole list. #27's lock serialises writers — `add`, `update`, `done` and `delete` hold `locked(path)` from load to save, and
  `list` and `show` take none — but the whole-list load-change-save shape stays.

## Decisions

The decisions and their reasons live in `docs/implementation-plan.md`; this file links to them and does not restate them.

- [D1. Storage format](docs/implementation-plan.md#d1-storage-format)
- [D2. Where the lists live](docs/implementation-plan.md#d2-where-the-lists-live)
- [D3. CLI shape](docs/implementation-plan.md#d3-cli-shape)
- [D4. Test runner](docs/implementation-plan.md#d4-test-runner)
- [D5. Task IDs](docs/implementation-plan.md#d5-task-ids)
- [D6. Dates and times](docs/implementation-plan.md#d6-dates-and-times)
- [M8. Refactor (the layer decision behind this file)](docs/implementation-plan.md#m8-refactor)
- [M16. JSON output for list and show (#62)](docs/implementation-plan.md#m16-json-output-for-list-and-show-62)

When the layers change, this file changes in the same pull request.
