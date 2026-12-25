# User guide

A step-by-step introduction to using `task-tracker` from the terminal. Every command and rule is also described in full in the [command reference](../README.md#command-reference) of `README.md`.

## Welcome

`task-tracker` keeps your task list in an ordinary text file, `tasks.json`, on your own computer. You add tasks, give them a priority and a due date, mark them done, and list what is left to do. Nothing is uploaded anywhere, and the file is plain JSON you can read, back up, or keep in a Git repository.

## Installation

Install it once, whichever way suits you:

- **Homebrew (macOS Apple Silicon and Linux):**

  ```bash
  brew tap rgoshen/task-tracker https://github.com/rgoshen/task-tracker
  brew install rgoshen/task-tracker/task-tracker
  ```

- **Installer files:** download the `.pkg` (macOS Apple Silicon) or the `.deb` (Linux) for your platform from the [latest release](https://github.com/rgoshen/task-tracker/releases/latest) and run it. The macOS installer is not signed: the first time, macOS blocks it until you choose **Open Anyway** in System Settings > Privacy & Security, then run the installer again.

Instructions for every platform, including Windows, are in [README.md](../README.md#install).

## Check the installed version

```bash
task-tracker --version
task-tracker <version>
```

The output is one line: the program name and your installed version — `task-tracker <version>`, where the number you see is the one you installed. `--version`, `-V`, and `-v` all do the same thing. Each works on its own, with no other command after it, never reads or writes a task file, and exits with code 0. If the shell says the command is not found, the installation did not finish; see [Installation](#installation).

## Create a first task list

Open a terminal in the folder where you want the list — a project folder, or any folder you choose — and add your first task:

```bash
task-tracker add "Buy domain name" --description "Register it with the registrar"
Added task 1: Buy domain name
```

That first `add` creates `tasks.json` in the current folder. Every task you add there joins that list; another folder keeps its own. Put task names that contain spaces in double quotes.

## Add and list tasks

```bash
task-tracker add "Pay rent" --priority HIGH --due 2099-01-15 --description "Due from the shared account"
task-tracker add "Book dentist appointment"
task-tracker list
```

`--description` (or `-m`) attaches an optional note that can span several lines. A task without one has an empty description. `task-tracker` sets no length limit, but your shell or operating system can limit the length of command-line arguments.

`list` shows the tasks you have not finished as a table: ID, Status, Priority, Due, Completed, and Name. The earliest due date comes first, and tasks without one come last. `list --all` (or `list -a`) shows the finished tasks too, after the current ones. The table does not show descriptions: to read one, use `show`.

## Narrow the list

Four options narrow `list`, and a task must match all of them:

```bash
task-tracker list --priority HIGH
task-tracker list --status IN_PROGRESS
task-tracker list --due-before 2099-02-01
task-tracker list --search milk
task-tracker list --search buy --priority HIGH
```

The short forms are `-p`, `-s`, `-D`, and `-S`. `--status DONE` shows the finished tasks without `--all`.
`--search` reads the name and the description, ignoring case, and matches substrings exactly as typed —
`--search ""` matches every task, though the plain list still shows only the current ones. `--due-before` is
exclusive: a task due exactly at that moment does not match, a task with no due date never matches, and past
dates are accepted.

A filter that matches nothing prints `No matching tasks in <path>` and exits with code 0.
When only finished tasks match, the plain list prints `No matching current tasks in <path>` instead — add `--all` to see them.
Each option takes one value; giving it twice is a bad value (exit code 2), even with the same value twice.
If a search text looks like an option, such as `-x`, write it as `--search=-x`, as you would for `--description`.

## Read every field of a task

`show` prints everything stored for one task, one labeled line each:

```bash
task-tracker show 1
ID: 1
Name: Buy domain name
Description: Register it with the registrar
Created: 2026-12-24T09:15:02
Updated: 2026-12-24T09:15:02
Due: -
Completed: -
Status: TO_DO
Priority: LOW
Start: 2026-12-24T09:15:02
Stop: 2026-12-24T09:15:02
```

This is task 1 from the first `add` above. The timestamps are examples. `Created`, `Updated`, `Start`, and `Stop` show when the task was added, not when `show` ran, so yours show the time of your own `add`. The lines appear in this order: ID, Name, Description, Created, Updated, Due, Completed, Status, Priority, Start, and Stop.

A task with no due date or no completion date shows `-` in that place, as `Due` does here.

`show` only reads the list, so it never changes the file.

`show` keeps the description on one output line by displaying each real line break as `\n`. A typed `\n` stays a backslash and the letter `n` in storage and looks the same in `show`.

To store a real line break in Bash, press Enter before closing the quote:

```bash
task-tracker update 1 -m 'First line
Second line'
```

The file keeps the actual line break, and `show 1` prints `Description: First line\nSecond line`.

If there is no task with that ID, `show` prints an error and exits with code 1:

```bash
task-tracker show 99
task-tracker: error: No task with ID 99
```

## Read your list as JSON

Scripts and other tools read the same data with `--json`, which prints one JSON document instead of a table or labeled lines:

```bash
task-tracker list --json
task-tracker show 1 --json
{"id": 1, "name": "Buy domain name", "description": "Register it with the registrar", "created": "2026-12-24T09:15:02", "updated": "2026-12-24T09:15:02", "due": null, "date_completed": null, "status": "TO_DO", "priority": "LOW", "start": "2026-12-24T09:15:02", "stop": "2026-12-24T09:15:02"}
```

`list --json` prints the current tasks as an array, in the table's order, and `list -a --json` adds the done tasks after them.
Each task is an object with all eleven fields, under the same names the `tasks.json` file uses.
The `list` filters apply first: `task-tracker list --search taxes --json` reports the same tasks the filtered table shows.
With nothing current, the output is an empty array:

```bash
task-tracker list --json
[]
```

`show ID --json` prints one task as a single object, as above. Standard output carries only the document;
an error still prints one `task-tracker: error:` line, keeps the usual exit codes, and leaves standard output empty.
The full field reference — which fields can be `null`, and the compatibility promise — is in the
[command reference](../README.md#command-reference) of `README.md`.

## Finish tasks with done

When you finish a task, mark it done with its ID:

```bash
task-tracker done 1
Updated task 1: Buy domain name
```

`done 1` is the short form of `update 1 --status DONE`: the same output, the same completion timestamp, and the same rules. The task leaves the current list, and `list --all` shows it with its Completed date.

Repeating it makes no change:

```bash
task-tracker done 1
No change to task 1: Buy domain name
```

The file is not rewritten and the completion date stays the one from the first time. To reopen the task, see the next section.

## Change or reopen tasks

`update` changes one task's name, priority, status, due date, or description:

```bash
task-tracker update 2 --name "Pay rent early"
task-tracker update 2 --status IN_PROGRESS
task-tracker update 2 --clear-due
task-tracker update 2 -m "Transfer from the shared account"
task-tracker update 2 --clear-description
```

`--description` (or `-m`) replaces the description, and `--clear-description` removes it. Use one or the other in a single command, not both. `--clear-description` has no short form. Removing a description that is already empty changes nothing, and the output is the same as for any other unchanged task.

To reopen a finished task, move its status back:

```bash
task-tracker update 1 --status TO_DO
Updated task 1: Buy domain name
```

`TO_DO` and `IN_PROGRESS` both reopen: either one clears the completion date, so the task is current again. Giving a task the values it already has changes nothing: the line is `No change to task ID: NAME`, and the file stays exactly as it is. An `update` with no option to change is refused, and the file is left unchanged.

## Delete safely

`delete` asks before it removes a task, because an ID can be reused after the task that had it is deleted:

```bash
task-tracker delete 3
Delete task 3: Book dentist appointment? [y/N] y
Deleted task 3: Book dentist appointment
```

Answer `y` or `yes` (any case) to delete; any other answer keeps the task. When in doubt which task an ID is, run `task-tracker list` first — the prompt and the list both show the name.

## Choose project, global, or named-directory lists

With no option, a command works on `tasks.json` in the current folder. Two options pick another list, and both go before the command:

```bash
task-tracker --global add "Renew passport" --priority CRITICAL
task-tracker --dir ~/groceries add "Buy coffee"
```

`--global` (or `-g`) uses your personal list, `~/.task-tracker/tasks.json`, wherever you run it — handy for errands that belong to no project. `--dir PATH` (or `-d PATH`) uses `PATH/tasks.json`, for a list that lives somewhere other than the current folder. The two cannot be given together, and after the command they are refused.

## Dates, priorities, and statuses

- Due dates are `YYYY-MM-DD` or a date and time `YYYY-MM-DDTHH:MM:SS`, in your local time; a bare date means midnight. When adding, the date cannot be before today. Updating accepts a past date, and `--clear-due` removes one.
- Priorities are `CRITICAL`, `HIGH`, `MEDIUM`, or `LOW`; new tasks default to `LOW`.
- Statuses are `TO_DO`, `IN_PROGRESS`, or `DONE`.
- All of them are case-insensitive: `--priority hIgH` works. The canonical uppercase label is what gets stored.

## Common errors and exit codes

The exit code says what happened, and the shape of the message matches it. An exit code of 1 prints one line starting with `task-tracker: error:`, and it usually names the file or value at fault. An exit code of 2 comes from argparse: the usage lines print first, then one `error:` line names the bad argument, with the command's name in the prefix — `task-tracker add: error:`, not `task-tracker: error:`.

- `0` — success. A command that changed nothing also exits 0, with `No change to task ID: NAME`.
- `1` — the work could not be done: no task with that ID (for `show`, `task-tracker: error: No task with ID 99`), a corrupt or unreadable task file, a blank name, an `update` with no option to change, or a `delete` that got no answer.
- `2` — a bad option value: an unknown priority or status, a due date that is not a local date, an unknown `list` priority or status,
  a `list --due-before` that is not a local date or date and time, a `list` filter option given twice, an `add --due` date before today,
  an ID that is not a whole number of 1 or more, `--due` given with `--clear-due`, `--description` given with `--clear-description`,
  `--global` given with `--dir`, an empty `--dir`, or a location option placed after the command.

## Uninstall and retained data

Remove the program with the tool that installed it: Homebrew, `apt`, the macOS installer receipt, or the Windows
executable. The exact removal commands for each platform are in the
[uninstalling table](../README.md#uninstalling) of `README.md`.

Uninstalling does not remove your task files. `tasks.json` stays in every folder that has one, and
`~/.task-tracker/tasks.json` stays in place. Delete them yourself if you want them gone.

## Next step

The [command reference](../README.md#command-reference) in `README.md` describes every command, option, rule, and exit code in full, and [installation](../README.md#install) and [uninstalling](../README.md#uninstalling) have the complete steps for every platform.
