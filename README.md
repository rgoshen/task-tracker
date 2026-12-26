# Py Task Tracker

[![Lint](https://github.com/rgoshen/task-tracker/actions/workflows/super-linter.yml/badge.svg?branch=main)](https://github.com/rgoshen/task-tracker/actions/workflows/super-linter.yml)
[![Tests](https://github.com/rgoshen/task-tracker/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/rgoshen/task-tracker/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/github/license/rgoshen/task-tracker)](https://github.com/rgoshen/task-tracker/blob/main/LICENSE)
[![Latest tag](https://img.shields.io/github/v/tag/rgoshen/task-tracker)](https://github.com/rgoshen/task-tracker/tags)
[![Python](https://img.shields.io/python/required-version-toml?tomlFilePath=https://raw.githubusercontent.com/rgoshen/task-tracker/main/pyproject.toml)](https://github.com/rgoshen/task-tracker/blob/main/pyproject.toml)

[Changelog](CHANGELOG.md)

## What it does

`task-tracker` is a task list you use from the terminal (the Terminal app on a Mac, a command prompt on Windows). You add tasks, give them a priority and a due date, mark them done, and list what is left to do.

Your tasks are kept in an ordinary text file called `tasks.json`: one per project folder, or one personal list in your home folder. The program works entirely on your own computer.

## Install

You do not need Python or any other tool. Choose one way to install; each gives you a `task-tracker` command. New to the tool? The [user guide](docs/user-guide.md) starts at installation and walks through a first task list.

### Homebrew (macOS Apple Silicon and Linux)

[Homebrew](https://brew.sh) is a popular installer for Mac and Linux. If you do not use it, use the installer files below instead.

```bash
brew tap rgoshen/task-tracker https://github.com/rgoshen/task-tracker
brew install rgoshen/task-tracker/task-tracker
```

Type the full name in the second command: Homebrew trusts a third-party formula only when it is named in full.

### Installers

Download the file for your platform from the [latest release](https://github.com/rgoshen/task-tracker/releases/latest):

| Platform            | File                                     |
| ------------------- | ---------------------------------------- |
| macOS Apple Silicon | `task-tracker-<version>-macos-arm64.pkg` |
| Linux x64           | `task-tracker-<version>-linux-x64.deb`   |
| Linux ARM64         | `task-tracker-<version>-linux-arm64.deb` |
| Windows x64         | `task-tracker-<version>-windows-x64.exe` |

The `.tar.gz` files in the release are what Homebrew downloads; you do not need them.

**macOS:** open the `.pkg`. It is not signed, so macOS blocks it the first time. Open System Settings > Privacy & Security, scroll to Security, choose **Open Anyway**, and run the installer again.

**Linux (Debian, Ubuntu, and relatives):**

```bash
sudo apt install ./task-tracker-<version>-linux-x64.deb
```

**Windows:** the `.exe` is the program itself, not an installer. Rename it to `task-tracker.exe` and move it to a folder on your `PATH`. SmartScreen shows an unknown-publisher warning: choose "More info", then "Run anyway".

Other architectures and operating systems have no package yet, and there is none on PyPI, WinGet, or Scoop.

### Verifying a download

Each file has a `.sha256` file beside it. Download both into the same directory:

```bash
sha256sum -c task-tracker-<version>-linux-x64.deb.sha256       # Linux and Windows
shasum -a 256 -c task-tracker-<version>-macos-arm64.pkg.sha256 # macOS
```

The packages are not signed, by decision. A checksum shows that the file arrived intact, not who published it.

### Good to know

The program unpacks itself each time it starts, which adds roughly 100–300 ms to every command. On Linux it needs a system at least as new as Ubuntu 24.04 (a glibc at least that new).

## Using task-tracker

Open a terminal in the folder where you want your list and use the `task-tracker` command. Put task names that contain spaces in double quotes:

```bash
task-tracker add "Pay rent" --priority hIgH --due 2099-01-15 --description "Due from the shared account"
task-tracker list
task-tracker list --all
task-tracker list --priority HIGH
task-tracker list --search milk
task-tracker list --search buy --priority HIGH
task-tracker show 1
task-tracker done 1
task-tracker update 1 --name "Pay monthly rent" --priority medium --status dOnE
task-tracker update 1 -m "New details"
task-tracker update 1 --clear-description
task-tracker delete 1
task-tracker --global add "Renew passport" --priority critical
task-tracker --dir ~/groceries list
```

`add` creates a task, `list` shows what is left to do, `list --all` also shows finished tasks, four filters narrow
`list` (`--priority`, `--status`, `--due-before`, and `--search`, combined: a task must match all of them), `show` prints every field of one
task, including its description, `done` marks a task done, `update` changes a task, and `delete` removes one (after asking
you first). With no option, the list is the `tasks.json`
in the current folder; `--global` uses your personal list instead, and `--dir` picks another folder.
New to the terminal? The [user guide](docs/user-guide.md) walks through a first list step by step. Every command and
option is described in the [command reference](#command-reference).

To check which version you installed, run `task-tracker --version`. `-V` and `-v` do the same. The output is one line, `task-tracker <version>` — the program name and your installed version — and the exit code is 0. Each form works on its own, with no command after it, and never reads or writes a task file.

## Uninstalling

| Installed with | Remove with                                                                                   |
| -------------- | --------------------------------------------------------------------------------------------- |
| Homebrew       | `brew uninstall task-tracker && brew untap rgoshen/task-tracker`                              |
| `.deb`         | `sudo apt remove task-tracker`                                                                |
| `.pkg`         | `sudo rm /usr/local/bin/task-tracker && sudo pkgutil --forget io.github.rgoshen.task-tracker` |
| Windows        | delete `task-tracker.exe`                                                                     |

Uninstalling does not remove your task files: `tasks.json` in each project directory and `~/.task-tracker/tasks.json` remain in place.

## Command reference

### Adding, listing, completing, updating and deleting tasks

```bash
task-tracker add "Pay rent" --priority HIGH --due 2099-01-15 --description "Due from the shared account"
task-tracker list
task-tracker list --all
task-tracker list --priority HIGH
task-tracker list --status DONE
task-tracker list --due-before 2099-02-01
task-tracker list --search milk
task-tracker list --search buy --priority HIGH
task-tracker show 1
task-tracker done 1
task-tracker update 1 --status DONE
task-tracker update 1 -m "New details"
task-tracker update 1 --clear-description
task-tracker delete 1
task-tracker --global add "Renew passport"
task-tracker --dir ~/groceries list
```

These examples use the installed executable (see [Install](#install)). Developers working in a checkout can run the same commands through `uv run task-tracker …`.

Priority and status values are case-insensitive but restricted to the canonical choices listed under [Requirements](#requirements); canonical uppercase labels are stored.

- Which list a command works on: with no option, `tasks.json` in the current directory. `--global` (`-g`) selects `tasks.json` in `~/.task-tracker/`, and `--dir PATH` (`-d`) selects `tasks.json` in `PATH`. They cannot be given together.
  `--dir` takes a relative `PATH` from the current directory and expands a leading `~` (a shell does not expand it in `--dir=~/x`). The first `add` creates a missing directory for its owner only (the file is owner-only too); `list` on one that does not exist prints the empty-list message and creates nothing.
  Both options go before the command: `task-tracker --global add "Milk"`. After the command they are refused, so a slip such as `add "Milk" -d 2026-11-02` (for `-D`) creates nothing.
- `add NAME` stores a task in the chosen list and prints its ID. `--priority` (`-p`) takes `CRITICAL`, `HIGH`, `MEDIUM`, or `LOW` and defaults to `LOW`. `--due` (`-D`) takes `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SS`, in local time: a value with a UTC offset is refused, and the date cannot be before today.
  `--description` (`-m`) sets the task's description. It defaults to empty and may contain line breaks. The text is stored exactly as given, including any surrounding whitespace, and is shown with `show` (see below).
  `task-tracker` sets no length limit for descriptions, but shells and operating systems can limit the length of command-line arguments.
  If a value looks like an option, such as `-x`, write it as `--description=-x`: argparse reads a separate `-x` as an option and exits with code 2. A separate value such as `-1` is accepted.
- `list` shows the current tasks in an ASCII-bordered table with exactly six labeled columns: ID, Status, Priority, Due, Completed, and Name. ID is right-aligned; all other cells are left-aligned. The earliest due date comes first and tasks without one come last, then the highest priority, then the lowest ID. When nothing is current it says so and names the file it read.
  Missing Due and Completed values show `-`. Names are not truncated. Control characters and text-direction controls in a name are shown as escapes (`\n`, `\x1b`, `\u202e`), and a literal table delimiter (`|`) is shown as `\x7c`, so one task is always one row and a shared file cannot inject rows, cells, or borders. The table does not show descriptions; `show` does.
- `list --all` (`-a`) shows every task: the current tasks first, in the order above, then the done tasks by date completed, the earliest first, then the lowest ID. It uses the same six-column table.
  Completed shows a `DONE` task's timestamp as `YYYY-MM-DDTHH:MM:SS`, or `-` when no completion date exists. Moving a task from `DONE` to `TO_DO` or `IN_PROGRESS` clears its completion date, so its Completed cell returns to `-`.
  When the file holds no tasks it prints `No tasks in <path>`. Plain `list` still prints `No current tasks in <path>` when nothing is current, including when every task is done.
  `list --json` prints the same selection as one JSON document instead of the table (see [Machine-readable JSON output](#machine-readable-json-output)).
- Four filters narrow `list`, each taking one value, combined with AND: a task must match all of them. The filters run before the current/done split, so the usual order is unchanged. They narrow what `list` shows: plain `list` covers the current tasks, so a done task that matches is not shown without `--all`.
  `--priority P` (`-p`) and `--status S` (`-s`) match exactly, case-insensitively like everywhere else. `--due-before DATE` (`-D`) takes `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SS` in local time and is exclusive: a task due exactly at that moment does not match, a task with no due date never matches, and past dates are accepted.
  `--search TEXT` (`-S`) is a case-insensitive substring of the name and the description, so `STRASSE` matches `Straße`; the text is used as given, and `--search ""` matches every task. If a search text looks like an option, such as `-x`, write it as `--search=-x`, as for `--description`: argparse reads a separate `-x` as an option and exits with code 2.
  `--status DONE` implies `--all`, so it shows the done tasks without the flag. Giving any filter twice is a bad value, exit code 2, even when both values are identical; `--all` may repeat harmlessly.
  When a filter matches nothing, `list` prints `No matching tasks in <path>` and exits with code 0. When the matches are all done tasks, plain `list` hides them and prints
  `No matching current tasks in <path>` instead — a finished task is never told it does not exist, and `--all` shows it. With no filter the messages are unchanged: `No current tasks in <path>` for plain `list`, `No tasks in <path>` for `list --all`.
- `show ID` prints every field of one stored task in the chosen list, one `Label: value` line each, in this order: `ID`, `Name`, `Description`, `Created`, `Updated`, `Due`, `Completed`, `Status`, `Priority`, `Start`, and `Stop`. Dates and times are shown as `YYYY-MM-DDTHH:MM:SS`. A missing Due or Completed value shows `-`, and an empty description shows as `Description:` followed by one space.
  Each value is escaped for the terminal, as other output is: a line break in a description is shown as `\n`, so the whole description stays on its `Description:` line, and control and text-direction characters become escapes. Unlike the table, `show` does not replace a literal `|` with `\x7c`; it prints `|`.
  `show` reads the list only: it takes no lock and never saves, so it changes nothing, even while another command is writing.
  An ID is checked the same way as for `update` and `done`, so a bad value exits with code 2. When no task has the ID, it prints `task-tracker: error: No task with ID N` on standard error and exits with code 1.
  `show ID --json` prints the task as one JSON object instead (see [Machine-readable JSON output](#machine-readable-json-output)).
- `update ID` changes one stored task in the chosen list and prints one line, `Updated task ID: NAME`, where `NAME` is the name after the change.
  `--name` (`-n`), `--priority` (`-p`), `--status` (`-s`), `--due` (`-D`), and `--description` (`-m`) change those fields, and `--clear-due` (`-C`) removes the due date. `--clear-description` removes the description and has no short form. `--due` may be a past date. `--due` and `--clear-due` cannot be given together, and `--description` and `--clear-description` cannot be given together.
  `ID` is a whole number of 1 or more in plain digits: a sign, a space, an underscore, or `0` is a bad value.
  Giving a task the values it already has changes nothing: the file is not written, `updated` does not move, and the line is `No change to task ID: NAME` (exit code 0). This includes `--clear-description` on a task whose description is already empty.
  Moving a task to `DONE` sets its date completed to now, or to its stop time if the clock is behind it (after a change of time zone, for one). `updated` likewise never moves back.
  Moving a `DONE` task to `TO_DO` or `IN_PROGRESS` clears it, and `DONE` to `DONE` keeps the original. `created`, the ID, `start`, and `stop` cannot be changed by `update`.
  A change the task rules refuse, or an `update` with no option to change (give at least one of `--name`, `--priority`, `--status`, `--due`, `--clear-due`, `--description`, or `--clear-description`), is refused and the file is left unchanged.
- `done ID` marks one stored task done: it is the short form of `update ID --status DONE`, routed through the same
  handler, so nothing about the two can diverge. The success line is the same `Updated task ID: NAME`; the completion
  date is set the same way (now, or the task's stop time if the clock is behind it).
  `done` on a task that is already `DONE` changes nothing: the line is `No change to task ID: NAME`, the file is not
  written, and the exit code is 0. The ID rules and errors are the same as `update`'s (a second ID is a bad value,
  exit code 2; a missing ID is `no task with ID N`, exit code 1), and `done` holds the list's write lock over the same
  read-to-write window as `update`.
- `delete ID` removes one stored task from the chosen list. It first asks `Delete task 2: Buy milk? [y/N]`, with the ID and the name, because an ID can be reused: deleting the highest-numbered task frees its ID, so the next `add` gets it again, and the name is the check that you mean the right task.
  Answer `y` or `yes` in any case to delete; any other answer, an empty one included, keeps the task. The line is `Deleted task 2: Buy milk` or `Kept task 2: Buy milk`, and a kept task leaves the file unchanged.
  The prompt goes to standard output, so it is not visible when standard output is redirected to a file. A script can answer on standard input (`echo y | task-tracker delete 1`); a `--yes` flag is not built.
  With no answer (standard input empty, at its end, not valid text or closed; standard output or error closed; Ctrl-C), nothing is deleted and the command exits with code 1. On a terminal the error starts on its own line.
  If the task changed or was removed while the prompt was open, nothing is deleted and the command exits with code 1.
- Exit codes: 0 on success, 2 for a bad option value (an unknown priority or status, a `--due` that is not a local
  date or date and time, an unknown `list` priority or status value, a `list --due-before` that is not a local date
  or date and time, a `list` filter option given twice, an `add --due` date before today, an ID that is not a whole number of 1 or more, an extra
  argument a command does not take, such as a second ID after `done`, `--due` given with `--clear-due`, `--description`
  given with `--clear-description`, `--dir` given with `--global`, an empty `--dir`, or `--global` or `--dir` after the
  command).
  1 for anything else that goes wrong (a blank name, or a name or description that UTF-8 cannot hold, a change the task rules refuse, no task with the given ID (`show` included), an `update` with no option to change, no answer to a `delete` prompt, a task that changed while `delete` was prompting, a corrupt or unreadable task file, an output that cannot be written,
  a home directory that cannot be found or is not an absolute path, for `--global` or for the `~` of a `--dir`, or a `~name` with no such user).
  An error prints one line on standard error and never a traceback.
- `add`, `update`, `done` and `delete` store their change before they print, so an error about the output means the change is stored. A reader that closes the pipe early (`task-tracker list | head -1`) ends the output quietly, with exit code 1. With standard output closed (`task-tracker list >&-`) there is nowhere to print, and `add`, `update`, `done`, `list` and `show` finish with exit code 0.
  `delete` needs standard output for its prompt, so with it closed `delete` exits with code 1 and deletes nothing.
- Two `add`, `update`, `done` or `delete` commands running at the same moment serialise: each holds the list's lock from its read to its write, and the second waits for the first ([#27](https://github.com/rgoshen/task-tracker/issues/27)). A command that is stuck but alive holds the lock, and the next waits for it; a command that has died lets it go. `list` and `show` take no lock, because a save replaces
  the file in one step, and `delete` holds no lock while its prompt waits on a person.

### Machine-readable JSON output

`list --json` and `show ID --json` print the selected data as one JSON document, so a script never parses the table or opens `tasks.json`.
`--json` is long-only and belongs to `list` and `show` only; the other commands refuse it with exit code 2.
It changes the representation, not the selection: `list --json` prints the current tasks in the table's order, `list --all --json` (or `-a`) adds the done tasks after them, and `show ID --json` prints that one task.
The M15 filters narrow the selection first: `list --search taxes --json` reports the same tasks the filtered table shows, and `[]` when none match.

```bash
task-tracker list --json
task-tracker list -a --json
task-tracker show 1 --json
```

Standard output carries the document and nothing else: one line of UTF-8 JSON plus a trailing newline.
Non-ASCII text is written as text, not `\uXXXX` escapes, matching the storage file, and what JSON allows literally but a terminal must not receive —
the control characters, DEL and the C1 controls, the line and paragraph separators, and the bidi marks — appears as `\uNNNN` escapes inside strings,
so the parsed text is exactly what the file holds. Errors keep their contract: one `task-tracker: error:` line on standard error, exit code 1,
exit code 2 for a bad option value, and an empty standard output.

With nothing to select, the result is an empty array, and a successful read never changes the file:

```bash
task-tracker list --json
[]
```

Each task is an object with all eleven fields, always present:

```bash
task-tracker show 1 --json
{"id": 1, "name": "Pay rent", "description": "Due from the shared account", "created": "2026-12-24T09:15:02", "updated": "2026-12-24T09:15:02", "due": "2099-01-15T00:00:00", "date_completed": null, "status": "TO_DO", "priority": "HIGH", "start": "2026-12-24T09:15:02", "stop": "2026-12-24T09:15:02"}
```

- `id` is a positive JSON integer. `name` and `description` are strings; an empty description is `""`, including for a record stored before descriptions existed.
- `status` is `TO_DO`, `IN_PROGRESS`, or `DONE`, and `priority` is `CRITICAL`, `HIGH`, `MEDIUM`, or `LOW` — the canonical labels the file stores.
- `created`, `updated`, `start`, and `stop` are required timestamp strings; `due` and `date_completed` are timestamp strings or `null`.
  Every timestamp is local `YYYY-MM-DDTHH:MM:SS`, without a UTC offset or fractional seconds.
- The field names and this shape are a stable interface for scripts: adding a field is allowed, and consumers should ignore unknown keys.
  Removing or renaming a field, or changing one's type or meaning incompatibly, is a breaking change and requires a major version.
  Object key order and whitespace are not part of the interface.

The example uses task 1 of the `add` above; the timestamps are examples, and yours show the times of your own commands.

## Technical reference

The rest of this section is the specification the program is built to, for anyone who wants the details.

### How it works

`task-tracker` is a task list for the terminal. Each directory can hold its own list (`tasks.json`); `--global` uses one list in your home directory (`~/.task-tracker/tasks.json`), and `--dir PATH` picks any other directory. Seven commands do the work — `add`, `list`, `list --all`, `show`, `update`, `done`, and `delete` — with statuses (`TO_DO`, `IN_PROGRESS`, `DONE`) and priorities (`CRITICAL`, `HIGH`,
`MEDIUM`, `LOW`). Lists are plain JSON, saves are atomic, and concurrent writes serialise through a lock, so a list is safe to share and to keep in a repository.

### Requirements

- Type: CLI

- Task Status (enum)
  - `TO_DO`
  - `IN_PROGRESS`
  - `DONE`
- Priority (enum)
  - `CRITICAL`
  - `HIGH`
  - `MEDIUM`
  - `LOW`
- Manage tasks
  - Create tasks
  - Read tasks
  - Update tasks
  - Delete tasks

- Task object
  - ID (auto gen: highest existing ID + 1) (required)
  - task name (string) (required)
  - task description (string, default empty, no application length limit, may contain line breaks; a record with no `description` key loads as empty, and reading it never rewrites the file)
  - created date (datetime, set by the tool when the task is added; never given by the user)
  - updated date (datetime, set by the tool when the task is added and each time it changes; never given by the user)
  - due date (datetime, default null; tasks without one sort last)
  - date completed (datetime, default null; a done task defaults to the moment it was marked done and cannot be given a future date; cleared when a done task is reopened)
  - status (string enum default `TO_DO`)
  - priority (string enum default `LOW`)
  - start time (datetime, default current; never before the created date, never after the stop time or the date completed)
  - stop time (datetime, default current, or the start time if that is later; never before the start time, never after the date completed)
  - every datetime is local time with whole seconds and is stored and shown as `YYYY-MM-DDTHH:MM:SS`, however it is typed (a bare date such as `2026-11-02` means midnight)

### Features

1. install cli app
2. using a flag, create a either project level (default) task listing or a global task listing. The project level listing is `tasks.json` in the current directory unless `--dir PATH` (`-d PATH`) names another directory
3. user sees list of current tasks (status: todo and In Progress) sorted asc by due date (tasks without a due date last) then desc priority using the `list` command
4. user can see a list of all tasks (status: all) show current first sorted by due date (asc, tasks without a due date last) then priority (desc) then completed tasks sorted completed date (asc) using `list --all`
5. user should be able to create a new task using the `add` command
6. user should be able update a created task using the `update` command
7. user should be able to delete a created task using the `delete` command, after a confirmation prompt that shows the task name
8. user should be able to set a task's description with `add` or `update`, clear it with `update --clear-description`, and read every field of one task with `show`
9. user should be able to narrow the list with the `list` filters `--priority`, `--status`, `--due-before`, and `--search`, combined with AND
10. user should be able to read the selected tasks as machine-readable JSON with `list --json` and one task with `show ID --json`: the same ordering as the table, and the same field names the storage file holds

### Options

Every option has a long and a short form, except `--clear-description` and `--json`, which are long-only. `--version` has two short forms.

| Long                  | Short       |
| --------------------- | ----------- |
| `--dir PATH`          | `-d`        |
| `--global`            | `-g`        |
| `--version`           | `-V`, `-v`  |
| `--priority`          | `-p`        |
| `--due`               | `-D`        |
| `--status`            | `-s`        |
| `--name`              | `-n`        |
| `--description`       | `-m`        |
| `--all`               | `-a`        |
| `--clear-due`         | `-C`        |
| `--clear-description` | -           |
| `--due-before DATE`   | `-D` (list) |
| `--search TEXT`       | `-S` (list) |
| `--json`              | -           |

Use `--due` or `-D` after `add` and `update`, and `--clear-due` or `-C` after `update`. The old abbreviations `--d` on `add` and `update`, and `--clear` on `update`, now exit with code 2 because they also match the description options.

Scope of the shared letters: `--priority`/`-p` works on `add`, `update`, and `list`; `--status`/`-s` works on `update` and `list`;
`--due-before`/`-D` and `--search`/`-S` are list-only. On `list`, `-D` names `--due-before` (there is no `--due` option there, and `--due`
abbreviates `--due-before`), and `-s` and `-S` differ by one Shift like `-d` and `-D` do — but both only narrow a read, so a slip cannot
write anything. `--s` on `list` is ambiguous between `--status` and `--search` and exits with code 2.

### App requirements

- Python version: >=3.14
- Storage format: JSON
- Project task list: `tasks.json` in the current directory, or in the directory named by `--dir`
- Global task list: `tasks.json` in `~/.task-tracker/`
- Dates and times: naive local time, stored as ISO 8601 strings
- Interrupted saves: a save writes a temporary file next to the list and renames it over the list. If the process is killed at that moment, a hidden `.tasks.json.*.tmp` file is left behind. It is safe to delete, and `.tasks.json.*.tmp` belongs in `.gitignore` when the list lives in a Git repository
- Windows file swaps: a save that another program (a virus scanner, say) briefly blocks is retried for up to 5 seconds before it fails
- Concurrent writes: `add`, `update`, `done` and `delete` hold an exclusive lock — a hidden, owner-only `.tasks.json.lock` beside the list — from reading the list to writing it back, so commands running at the same moment serialise instead of replacing one another. The lockfile stays; it is safe to delete only when no command is running, and it belongs in `.gitignore` beside
  `.tasks.json.*.tmp`. On Linux and macOS the lock is `fcntl.flock`; on Windows it is `msvcrt` locking, retried until it can be taken

## For developers

Everything below is for people working on `task-tracker` itself, not for using it. New to the codebase?
[CONTRIBUTING.md](CONTRIBUTING.md) covers the development setup, the workflow, and the quality gates.

### Developer requirements

- ruff version: >=0.16.6
- pyright version: >=1.1.411
- Test runner: pytest with pytest-cov (added in M1)
- Architecture: see [ARCHITECTURE.md](ARCHITECTURE.md) for the three layers and where new code goes

### Install from a checkout (development only)

This is for working on `task-tracker`, not for installing it to use. It needs [uv](https://docs.astral.sh/uv/), Python 3.14 or newer, and a clone of this repository. From the checkout root:

```bash
uv tool install .          # install the code in this checkout
uv tool uninstall task-tracker
```

### Running GitHub Actions locally

> NOTE: Must have [act](https://github.com/nektos/act) installed already

```bash
act push -j build \
  --container-architecture linux/amd64 \
  --env RUN_LOCAL=true \
  --env DEFAULT_BRANCH=main
```

### Releases

Every release is a [GitHub Release](https://github.com/rgoshen/task-tracker/releases) tagged `v<version>`, carrying a `.pkg` for macOS Apple Silicon, a `.deb` for Linux x64 and ARM64, an `.exe` for Windows x64, and the `.tar.gz` files Homebrew uses, each with a `.sha256` checksum file.
Versions follow semantic versioning, computed from the Conventional Commits since the last tag: `feat` bumps minor, `fix` bumps
patch, a breaking change bumps major. The generated [Changelog](CHANGELOG.md) records each release.

#### How a release is cut (maintainers)

1. Run the **Cut Release** workflow (Actions → Cut Release → **Run workflow**, picking `develop` under "Use workflow from" — the workflow file comes from the branch you pick, and `develop` always carries the current one).
   It checks the base contains `main`, stops if a bump is already waiting for release, computes the next version, commits it with the changelog entry to a new `release/<version>` branch, starts the Branch Naming check on that head, and opens a pull request into `main` — the pull request shows exactly what ships.
   With no `feat`/`fix` commits since the last tag it reports "nothing to release" and stops.
2. Merge that pull request. The version-bump workflow checks out the merge commit, reads the committed version, and tags exactly that commit: a docs/ci-only merge skips cleanly, a release pull request merged without its cut fails with the recovery to run, and commits pushed after the cut's bump also fail rather than ship unrecorded. A clean tag invokes the release workflow.
3. The release workflow verifies that the tag, `pyproject.toml`, and the changelog agree, builds, packages, installs, and smoke-tests on all four platforms, and publishes the release.
   It then commits the Homebrew formula to `main`, fast-forwards `develop` to it, and installs the release with Homebrew. Merging the pull request is the approval: there is no further step.

**Hotfixes** take the same path: cut a `hotfix/<slug>` branch from current `main` carrying the fix, then run Cut Release with `base_ref` set to that branch.
The bump commits on top of the fix, the pull request opens from that branch, and merging it releases. If you already opened a pull request for the hotfix branch, the cut updates it instead of opening a duplicate — and it warns when a `release/*` pull request is open, because shipping a hotfix then conflicts that pull request in the version files.
`base_ref` must be `develop` or a `hotfix/*` branch, and the branch must contain current `main` — anything else fails the run before anything lands. One rule for the maintainer: cut the hotfix branch from current `main`; a branch cut before the last tag scans from the older tag and over-counts the version.

#### Recovering a release cut

The cut's guards stop wrong paths loudly, and publishing stays behind the consistency gate, so nothing ships half-released. The common recoveries:

- **Re-cut before merging:** close the open release pull request, delete its `release/<version>` branch, bring any commits you want into `develop`, and run the cut again. A re-dispatch over an existing branch, or over a waiting bump, stops instead of double-bumping.
- **A hotfix shipped while a release pull request was open:** that pull request now conflicts in `pyproject.toml`, `uv.lock`, and `CHANGELOG.md`. Close it, delete its branch, merge `main` into `develop`, and cut again.
- **A fix merged from a hand-opened hotfix pull request without a cut:** the merge fails at the tag guard, and the branch is deleted on merge. The fix is on `main`: cut a new `hotfix/<slug>` branch from current `main` and run Cut Release on it — the cut carries the bump and the release follows.
- **Commits pushed after the cut's bump:** the guard stops the release after the merge landed — nothing is tagged or published. Revert the failed release merge on `main`, then cut again from `develop`; the extra commits stay in `main`'s history and can be brought into `develop` for the next release.

Local rebuilds are disaster recovery only (see [Disaster recovery](#disaster-recovery-maintainers-only)).

#### Dependency updates (maintainers)

Minor and patch dependency updates merge, reach `main`, and, when the bundled PyInstaller changed, release
without a manual step. Major updates always need your review. [CONTRIBUTING.md](CONTRIBUTING.md#dependency-updates)
has the rules.

### Disaster recovery (maintainers only)

Releases are produced by the release workflow from a versioned tag; nobody publishes artifacts by hand. As a disaster-recovery path, a maintainer can rebuild one artifact locally — `./scripts/build-artifact.sh <version> <os> <arch>`, with PyInstaller provided by the `native` dev group — and verify it with the commands above. A local build is never the normal release path.
