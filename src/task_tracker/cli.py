"""The command line: argument parsing and the commands that use the task file."""

import argparse
import json
import os
import re
import sys
from collections.abc import Sequence
from datetime import date, datetime
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as distribution_version
from pathlib import Path
from typing import Any, TextIO

from task_tracker.domain.priority import Priority
from task_tracker.domain.status import Status
from task_tracker.domain.task import Task, as_naive_datetime
from task_tracker.domain.task_list import (
    current_tasks,
    done_tasks,
    filter_tasks,
    find,
    next_id,
)
from task_tracker.infrastructure.location import HomeDirectoryError, list_path
from task_tracker.infrastructure.locking import locked
from task_tracker.infrastructure.storage import load, save, task_record


def _add(args: argparse.Namespace, path: Path) -> list[str]:
    """Store the new task and return the lines to show."""
    # The lock covers the whole load-to-save window. Two `add` commands at the
    # same moment would otherwise each read the same list, and the second save
    # would replace the first: a task lost and two commands sharing one ID (#27).
    with locked(path):
        tasks = load(path)
        task = Task(
            next_id(tasks),
            args.name,
            description=args.description,
            priority=args.priority,
            due=args.due,
        )
        save([*tasks, task], path)
    return [f"Added task {task.id}: {task.name}"]


def _changes(args: argparse.Namespace) -> dict[str, Any]:
    """The keyword arguments for `Task.update`: only the options that were given."""
    given = {
        "name": args.name,
        "description": args.description,
        "priority": args.priority,
        "status": args.status,
    }
    changes = {name: value for name, value in given.items() if value is not None}
    # `due` is left out entirely when neither flag is given: in `Task.update` that
    # means "keep it", while `due=None` means "clear it".
    if args.due is not None:
        changes["due"] = args.due
    elif args.clear_due:
        changes["due"] = None
    if args.clear_description:
        changes["description"] = ""
    return changes


_NOTHING_TO_UPDATE = (
    "nothing to update: give at least one of --name, --priority, --status, --due, "
    "--clear-due, --description, --clear-description"
)


def _update(args: argparse.Namespace, path: Path) -> list[str]:
    """Change task `args.id` and return the line to show."""
    changes = _changes(args)
    # Refused before the file is read, so a command that changes nothing (a
    # forgotten or mistyped flag) cannot rewrite the file.
    if not changes:
        raise ValueError(_NOTHING_TO_UPDATE)
    # The lock covers the load-to-save window, as in `_add` (#27): two updates
    # at the same moment would otherwise each write the whole list from the same
    # read, and the second save would replace the first.
    with locked(path):
        tasks = load(path)
        task = find(tasks, args.id)
        if not task.update(**changes):
            # Nothing to write: the file keeps its layout, so there is no save
            # here for a concurrent command to lose to.
            return [f"No change to task {task.id}: {task.name}"]
        # Every other task is written back as it was read.
        save(tasks, path)
    return [f"Updated task {task.id}: {task.name}"]


_YES_ANSWERS = {"y", "yes"}
# What `input` raises when nothing can answer: EOFError when input ended,
# KeyboardInterrupt for Ctrl-C, and UnicodeDecodeError (a ValueError, so `main`
# would print a codec message without a word about the task) for an answer that is
# not valid text. A name, not a tuple in the `except`: ruff 0.16 drops the
# parentheses there (Python 3.14 allows that), and the older mypy and flake8 that
# CI runs reject the result.
_NO_ANSWER = (EOFError, KeyboardInterrupt, UnicodeDecodeError)


def _ask(prompt: str) -> str | None:
    """Show `prompt` and return the answer, or None when nothing can answer it.

    What the caller did not do about it is the caller's to say, so this only
    reports that there was no answer.
    """
    # `input` raises RuntimeError ("lost sys.stdin") when a standard stream was
    # closed at start-up. That is checked here and not caught: a RuntimeError from
    # anywhere else (RecursionError, NotImplementedError) is a bug, and should
    # stay one. `input` also looks at standard error, as it flushes it first.
    if sys.stdin is None or sys.stdout is None or sys.stderr is None:
        return None
    try:
        return input(_printable(prompt, sys.stdout))
    except _NO_ANSWER:
        # A terminal echoes `^C` or `^D` after the prompt and leaves the cursor
        # there, so the error would run on from it. It goes to standard error, where
        # the error goes, and is skipped when nobody is typing.
        if sys.stdin.isatty():
            _say("", sys.stderr)
        return None


def _delete(args: argparse.Namespace, path: Path) -> list[str]:
    """Ask about task `args.id`, delete it only on a yes, and return the line to show."""
    tasks = load(path)
    task = find(tasks, args.id)
    answer = _ask(f"Delete task {task.id}: {task.name}? [y/N] ")
    if answer is None:
        raise ValueError(f"no answer to the prompt: task {task.id} was not deleted")
    if answer.strip().lower() not in _YES_ANSWERS:
        return [f"Kept task {task.id}: {task.name}"]
    # The prompt waits on a person, so the list read above may be stale. Read it
    # again, and delete only the task that was shown; the rest is saved as read now.
    # The lock covers that re-read-to-save window (#27) and never the prompt:
    # holding a lock across a person was rejected in M6.
    with locked(path):
        tasks = load(path)
        if task not in tasks:
            raise ValueError(
                f"task {task.id} changed or was removed while the prompt was open: "
                "nothing was deleted"
            )
        save([other for other in tasks if other.id != task.id], path)
    return [f"Deleted task {task.id}: {task.name}"]


def _table(tasks: list[Task]) -> list[str]:
    """Render non-empty task results as a six-column ASCII table."""
    headers = ["ID", "STATUS", "PRIORITY", "DUE", "COMPLETED", "NAME"]
    rows = [
        [
            str(task.id),
            task.status.value,
            task.priority.value,
            task.due.isoformat() if task.due else "-",
            task.date_completed.isoformat() if task.date_completed else "-",
            # Escape before measuring so the padding matches the printed name.
            _UNSAFE.sub(_escape, task.name).replace("|", r"\x7c"),
        ]
        for task in tasks
    ]
    widths = [
        max(len(header), *(len(row[column]) for row in rows))
        for column, header in enumerate(headers)
    ]
    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    def draw_row(cells: list[str]) -> str:
        aligned = [
            f"{cell:>{width}}" if column == 0 else f"{cell:<{width}}"
            for column, (cell, width) in enumerate(zip(cells, widths, strict=True))
        ]
        return f"| {' | '.join(aligned)} |"

    return [border, draw_row(headers), border, *map(draw_row, rows), border]


def _json_document(records: list[dict[str, Any]] | dict[str, Any]) -> bytes:
    """Serialize records as one machine-readable document: UTF-8 bytes + newline.

    `ensure_ascii=False` keeps text as text, as the storage file does (#62), so
    a script reads the same characters the file holds. The document is one
    line plus its trailing newline. What `json.dumps` does not escape — DEL,
    the C1 controls, the line and paragraph separators, the bidi marks —
    `_UNSAFE` catches and `_json_escape` replaces with JSON `\\uNNNN` escapes,
    so nothing that could drive a terminal reaches the wire literally and the
    decoded values do not change.
    """
    text = json.dumps(records, ensure_ascii=False)
    text = _UNSAFE.sub(_json_escape, text)
    return (text + "\n").encode("utf-8")


def _list(args: argparse.Namespace, path: Path) -> list[str] | bytes:
    """Return the lines to show, or one JSON document with `--json` (#62).

    The filters run first and the split stays with `current_tasks`/`done_tasks`,
    so the usual order is unchanged (M15). `--status DONE` implies `--all`, or
    the done half would be filtered and then dropped.
    """
    tasks = filter_tasks(
        load(path),
        priority=Priority(args.priority) if args.priority is not None else None,
        status=Status(args.status) if args.status is not None else None,
        due_before=args.due_before,
        search=args.search,
    )
    shown = current_tasks(tasks)
    if args.include_done or args.status == Status.DONE.value:
        shown += done_tasks(tasks)
    if args.json_output:
        # The selection, not the file: `--json` changes the representation
        # only, and the file is read once, here. An empty selection is `[]`,
        # not a sentence, so a script can always parse standard output.
        return _json_document([task_record(task) for task in shown])
    if not shown:
        if any(
            value is not None
            for value in (args.priority, args.status, args.due_before, args.search)
        ):
            # A filter was given, so the line is about the filter. When
            # nothing matched at all it says so; when `tasks` is not empty but
            # `shown` is, every match is a done task the plain scope hides —
            # `--all` or `--status DONE` would have shown them — and the line
            # names that scope the way the unfiltered lines do. Issue #61 asks
            # for "a clear line such as", so naming the scope stays within it.
            scope = "current tasks" if tasks else "tasks"
            return [f"No matching {scope} in {path}"]
        # Under `--all` the done tasks count too, so "current" would mislead.
        scope = "tasks" if args.include_done else "current tasks"
        return [f"No {scope} in {path}"]
    return _table(shown)


def _show_task(args: argparse.Namespace, path: Path) -> list[str] | bytes:
    """Return the lines to show: every field of task `args.id`, one per line,
    or one JSON object with `--json` (#62)."""
    tasks = load(path)
    try:
        task = find(tasks, args.id)
    except ValueError:
        # `show` has its own capitalized wording; other commands keep that of `find`.
        raise ValueError(f"No task with ID {args.id}") from None
    if args.json_output:
        # The same record `save` writes and `list --json` reports, through the
        # same encoder: one object for one task, not an array (#62). The branch
        # sits after a successful `find`, so a missing ID keeps its error.
        return _json_document(task_record(task))
    return [
        f"ID: {task.id}",
        f"Name: {task.name}",
        f"Description: {task.description}",
        f"Created: {task.created.isoformat()}",
        f"Updated: {task.updated.isoformat()}",
        f"Due: {task.due.isoformat() if task.due else '-'}",
        f"Completed: {task.date_completed.isoformat() if task.date_completed else '-'}",
        f"Status: {task.status.value}",
        f"Priority: {task.priority.value}",
        f"Start: {task.start.isoformat()}",
        f"Stop: {task.stop.isoformat()}",
    ]


# What is escaped, because it moves the cursor, sends commands to the terminal,
# splits one line into two, or reorders how the rest of a line is displayed:
# - the control characters (Unicode category Cc: C0, DEL and C1);
# - the line and paragraph separators (Zl, Zp);
# - the bidirectional marks, embeddings, overrides and isolates (Unicode Standard
#   Annex 9), which a name from a shared file could use to make a line read in
#   another order than it is stored.
# The first two groups equal the categories over every code point, and one scan of
# the line is an order of magnitude faster than a category lookup for each
# character. The zero-width joiner and the wide space are not here: they are text.
_UNSAFE = re.compile(
    r"[\x00-\x1f\x7f-\x9f"  # Cc
    r"\u2028\u2029"  # Zl, Zp
    r"\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]"  # bidirectional controls
)


def _escape(match: re.Match[str]) -> str:
    return match.group().encode("unicode_escape").decode("ascii")


def _json_escape(match: re.Match[str]) -> str:
    # `_escape`'s \xNN form is not valid JSON, so the machine path has its
    # own: \uNNNN decodes back to the same character, and the document stays
    # parseable (#62).
    return "".join(f"\\u{ord(character):04x}" for character in match.group())


def _printable(line: str, stream: TextIO) -> str:
    """Return `line` with what could break or drive the terminal shown as escapes.

    A name is whatever was typed or whatever a shared file carries (the README
    expects lists to be shared), so it is not printed raw: a newline would make one
    task two lines, and an escape sequence would reach the terminal. Anything that
    `stream` cannot encode becomes an escape too, so a listing is not stopped
    partway by a codec error. A literal backslash is left as it is, so it can look
    like an escape.
    """
    escaped = _UNSAFE.sub(_escape, line)
    encoding = stream.encoding or "utf-8"
    return escaped.encode(encoding, "backslashreplace").decode(encoding)


def _say(line: str, stream: TextIO | None) -> None:
    """Print one escaped line to `stream`, the only way the program writes human text.

    Standard output and standard error both reach a terminal, and an error message
    can repeat text from the task file (a key in a record, for one), so both go
    through `_printable`. Machine output (a JSON document, #62) does not come
    through here: it is already terminal-safe and must reach the stream exactly
    as it was serialized. A closed stream is `None`, and `print(file=None)` would
    write to standard output instead, so it is skipped here.
    """
    if stream is None:
        return
    print(_printable(line, stream), file=stream)


def _discard_stdout() -> None:
    """Point standard output at devnull, so that nothing is left to flush again.

    A write that failed leaves its bytes in the buffer, and Python flushes stdout
    once more at exit. That flush fails the same way, prints "Exception ignored",
    and turns the exit code into 120. The retry succeeds against devnull (the
    recipe in the `signal` module's SIGPIPE note). The extra descriptor is closed
    once `dup2` has made its copy.

    A stream with no descriptor is skipped: standard output is `None`, or a
    text-only replacement (a test's fake, a StringIO) whose `fileno` is missing
    or refuses. There is no real descriptor for the flush at exit to fail on.
    """
    try:
        descriptor = sys.stdout.fileno()
    except AttributeError, OSError, ValueError:
        # `None` has no `fileno`; a text-only stand-in may lack one, or raise
        # `UnsupportedOperation` (what a StringIO's `fileno` raises), which is
        # both an OSError and a ValueError.
        return
    devnull = os.open(os.devnull, os.O_WRONLY)
    try:
        os.dup2(devnull, descriptor)
    finally:
        os.close(devnull)


def _release_stdout() -> None:
    """Leave nothing in standard output for the flush at exit to fail on again.

    The commands only build their lines and `_show` prints them, so an error means
    that no output was meant to be written. The exception is a prompt: `input`
    swallows a failed flush and leaves its bytes in the buffer, and the flush at
    exit then fails the same way (exit code 120). Flushing here finds out, and
    `_discard_stdout` is its answer.
    """
    if sys.stdout is None:
        return
    try:
        sys.stdout.flush()
    except OSError:
        _discard_stdout()


def _write_document(document: bytes, stream: TextIO) -> None:
    """Write one JSON document to `stream`, in whole or in part (#62).

    Bytes go to the stream's binary buffer, so UTF-8 text stays UTF-8 even when
    the text layer is configured for another encoding (PYTHONIOENCODING). A
    text-only replacement without a binary buffer takes the decoded string,
    written directly: the document is already terminal-safe, and a second pass
    through the text layer would change what a parser reads.

    Each write advances by the count it accepted, until the trailing newline is
    written. A write that accepts none — 0 or `None`, from a stand-in or a sink
    that has stopped — is an output failure, not a reason to retry forever.
    """
    buffer = getattr(stream, "buffer", None)
    target: Any = buffer if buffer is not None else stream
    data: bytes | str = document if buffer is not None else document.decode("utf-8")
    while data:
        accepted = target.write(data)
        if accepted is None or accepted <= 0:
            raise OSError("the output stream accepted none of the document")
        data = data[accepted:]


def _show(lines: list[str] | bytes, prog: str) -> int:
    """Print `lines`, or one JSON document, and return the exit code.

    The commands only build their output. Printing is here, outside the `try` in
    `main`, so a failure to write is never reported as a problem with the data,
    and `add` has already saved by the time it can happen.
    """
    if sys.stdout is None:
        # Descriptor 1 was closed when the program started (cron and some service
        # managers do this), so there is no stream. `print` itself treats that as
        # "nowhere to write"; the command has still done its work.
        return 0
    try:
        if isinstance(lines, bytes):
            _write_document(lines, sys.stdout)
        else:
            for line in lines:
                _say(line, sys.stdout)
        # A pipe buffers, so a reader that has gone shows up at the flush.
        sys.stdout.flush()
    except BrokenPipeError:
        # The reader stopped early, as `head` does. That is not worth a message.
        # The recipe in the `signal` module's SIGPIPE note also exits with 1.
        _discard_stdout()
        return 1
    except (OSError, UnicodeEncodeError) as error:
        # An output failure: the write itself, or a text encoding the stream
        # refuses. One diagnostic, and the buffered bytes are discarded so the
        # flush at exit does not fail the same way again.
        _discard_stdout()
        _say(f"{prog}: error: cannot write the output: {error}", sys.stderr)
        return 1
    return 0


def _due(text: str) -> datetime:
    """Read `--due`: a date, or a date and time, in local time (D6).

    The rule is the one `Task` applies to any date, so it is not repeated here.
    What this adds is the way a bad value is reported: every one raises the same
    `ArgumentTypeError`, so argparse names the flag and the expected form and
    exits with 2, a UTC offset included, where `Task` alone would give exit code 1.
    """
    try:
        due = as_naive_datetime("due", text)
    except ValueError:
        due = None
    # `None` is for the type checker: a text is never None.
    if due is None:
        raise argparse.ArgumentTypeError(
            f"expected YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS in local time, not {text!r}"
        )
    return due


def _today() -> date:
    """Return today's local calendar date for the add-only due-date rule (D6)."""
    return datetime.now().date()  # noqa: DTZ005


def _add_due(text: str) -> datetime:
    """Read `add --due`, rejecting a calendar date before today."""
    due = _due(text)
    today = _today()
    if due.date() < today:
        raise argparse.ArgumentTypeError(
            f"due date must be today ({today.isoformat()}) or later, not {text!r}"
        )
    return due


def _task_id(text: str) -> int:
    """Read a task ID: ASCII digits, 1 or more, the form the task file holds.

    `int` alone also takes `+1`, `0_1`, a padded " 1 " and non-ASCII digits, and it
    lets `0` and `-1` through to a "no task" error, although a task never has an ID
    below 1 (`Task` refuses it). Every one of them is a bad value, as `1.5` is, so
    argparse names the argument and exits with 2.
    """
    if text.isascii() and text.isdecimal() and int(text) >= 1:
        return int(text)
    raise argparse.ArgumentTypeError(
        f"expected a whole number of 1 or more, not {text!r}"
    )


def _enum_label(text: str) -> str:
    """Normalize an enum label before argparse checks its canonical choices."""
    return text.upper()


# Shared by `add` and `update`, so a change to what they accept is made once. The
# choices are plain strings, not `Priority` members: see the note in `_build_parser`.
_PRIORITIES = [priority.value for priority in Priority]
_DUE_OPTION: dict[str, Any] = {
    "type": _due,
    "metavar": "DATETIME",
    "help": "YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS, local time",
}
_ADD_DUE_OPTION: dict[str, Any] = {
    **_DUE_OPTION,
    "type": _add_due,
    "help": "YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS, local time; cannot be before today",
}


def _directory(text: str) -> Path:
    """Turn the value of `--dir` into a path.

    An empty value is refused: `Path("")` is the current directory, so an unset
    shell variable would pick the wrong list. A leading `~` is expanded later, by
    `list_path`, because the home directory is looked up in one place.
    """
    if not text:
        raise argparse.ArgumentTypeError("must not be empty")
    return Path(text)


class _ShowVersion(argparse.Action):
    """Argparse's version action, minus the eager lookup.

    The version is read from the installed distribution metadata only when the
    flag is used, so a distribution whose metadata is missing — the frozen
    build failure mode of #59 — stops just `--version`, with one error line as
    the contract requires, and never a command that did not ask for it. The
    lookup stays out of parser construction, where every command would inherit
    the failure as a traceback.
    """

    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: str | Sequence[Any] | None,
        option_string: str | None = None,
    ) -> None:
        try:
            version = distribution_version("task-tracker")
        except PackageNotFoundError:
            version = None
        # A partly removed install can read as no version at all — the
        # dist-info without its METADATA (PR #63 review) — and reports like
        # missing metadata instead of printing `task-tracker None`.
        if version is None:
            _say(
                f"{parser.prog}: error: cannot read the installed version: "
                "the distribution metadata is missing",
                sys.stderr,
            )
            parser.exit(1)
        # `_show` is the module's one way to print and it owns the flush: a
        # reader that closed the pipe ends the version quietly with exit 1, as
        # every other command's output does (PR #63 review).
        parser.exit(_show([f"{parser.prog} {version}"], parser.prog))


class _Once(argparse.Action):
    """A filter option that may be given only once (M15).

    A repeated filter is a bad value even when both values are identical: the
    person means one filter, and keeping the last would hide a slip. argparse
    turns the `ArgumentError` into `parser.error` and exit 2, before any file
    is read. All four filter destinations default to `None`, so `--search ""`
    still counts as given.
    """

    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: str | Sequence[Any] | None,
        option_string: str | None = None,
    ) -> None:
        if getattr(namespace, self.dest) is not None:
            raise argparse.ArgumentError(self, "may be given only once")
        setattr(namespace, self.dest, values)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="task-tracker")
    # The version comes from the installed distribution metadata, so `pyproject.toml`
    # stays the only version source (#59). The action exits during parsing, before
    # the required subcommand is enforced, so the three forms need no command and
    # touch no files.
    parser.add_argument(
        "--version",
        "-V",
        "-v",
        action=_ShowVersion,
        nargs=0,
        default=argparse.SUPPRESS,
        help="show the installed version and exit",
    )
    # On the top-level parser, before the command, on purpose: a location option that
    # a subcommand also accepted would turn a slip such as `add Milk -d 2026-11-02`
    # (for `-D`) into a directory. Here argparse refuses it. The `dest` is explicit
    # because `--global` would default to `global`, a keyword, and no subparser may
    # reuse it: parent and subparser would share one attribute. The two options name
    # a list each, so argparse refuses both together (exit 2).
    location = parser.add_mutually_exclusive_group()
    location.add_argument(
        "--global",
        "-g",
        dest="use_global",
        action="store_true",
        help="use the list in ~/.task-tracker, not the one in the current directory",
    )
    location.add_argument(
        "--dir",
        "-d",
        dest="directory",
        metavar="PATH",
        type=_directory,
        help="use PATH/tasks.json, not the list in the current directory",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="add a task")
    add.add_argument(
        "name",
        help='task name; use double quotes for names with spaces, e.g. "Pay rent"',
    )
    # argparse converts before it checks `choices`, so this accepts case variants
    # without widening the choices. The choices are plain strings because argparse
    # prints each one with `repr`, and `Task` turns the checked string into a `Priority`.
    add.add_argument(
        "--priority",
        "-p",
        type=_enum_label,
        choices=_PRIORITIES,
        default=Priority.LOW,
        help="priority (case-insensitive)",
    )
    add.add_argument("--due", "-D", **_ADD_DUE_OPTION)
    add.add_argument(
        "--description",
        "-m",
        default="",
        help="task description; may contain line breaks",
    )
    add.set_defaults(run=_add)
    listing = commands.add_parser(
        "list",
        help="list the current tasks (all tasks with --all; filters narrow the list)",
    )
    listing.add_argument(
        "--all",
        "-a",
        action="store_true",
        dest="include_done",
        help="also list the done tasks, after the current ones",
    )
    # The four filters of M15, each taking one value and combined with AND.
    # `--status DONE` implies `--all`, so it searches the done half instead of
    # silently matching nothing (#61).
    listing.add_argument(
        "--priority",
        "-p",
        action=_Once,
        type=_enum_label,
        choices=_PRIORITIES,
        help="only tasks with this priority (case-insensitive)",
    )
    listing.add_argument(
        "--status",
        "-s",
        action=_Once,
        type=_enum_label,
        choices=[status.value for status in Status],
        help="only tasks with this status (case-insensitive; DONE implies --all)",
    )
    listing.add_argument(
        "--due-before",
        "-D",
        action=_Once,
        **{
            **_DUE_OPTION,
            "help": "only tasks due before this local date or date and time "
            "(exclusive)",
        },
    )
    listing.add_argument(
        "--search",
        "-S",
        action=_Once,
        metavar="TEXT",
        help="case-insensitive text to find in the name or description",
    )
    listing.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="print the selected tasks as one JSON document",
    )
    listing.set_defaults(run=_list)
    show = commands.add_parser("show", help="show every field of one task")
    show.add_argument("id", type=_task_id, help="ID of the task to show")
    show.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="print the task as one JSON object",
    )
    show.set_defaults(run=_show_task)
    update = commands.add_parser("update", help="change a stored task")
    update.add_argument("id", type=_task_id, help="ID of the task to change")
    # Defaults are `None` so that a missing option is told apart from one given
    # with the default value.
    update.add_argument(
        "--name",
        "-n",
        help='new task name; use double quotes for names with spaces, e.g. "Pay rent"',
    )
    update.add_argument(
        "--priority",
        "-p",
        type=_enum_label,
        choices=_PRIORITIES,
        help="new priority (case-insensitive)",
    )
    update.add_argument(
        "--status",
        "-s",
        type=_enum_label,
        choices=[status.value for status in Status],
        help=(
            "new status (DONE sets the date completed, leaving DONE clears it); "
            "case-insensitive"
        ),
    )
    # Mutually exclusive: a date and "no date" in one command contradict each other.
    due = update.add_mutually_exclusive_group()
    due.add_argument("--due", "-D", **_DUE_OPTION)
    due.add_argument(
        "--clear-due",
        "-C",
        action="store_true",
        help="remove the due date (cannot be used with --due)",
    )
    # Mutually exclusive, as above: new text and "no text" contradict each other.
    description = update.add_mutually_exclusive_group()
    description.add_argument(
        "--description",
        "-m",
        help="new task description; may contain line breaks",
    )
    description.add_argument(
        "--clear-description",
        action="store_true",
        help="remove the description (cannot be used with --description)",
    )
    update.set_defaults(run=_update)
    # `done` is `update --status DONE` with the status already supplied: the
    # same handler, lock, timestamps, output, and no-op behavior (#59). One ID
    # only — a second ID is an argparse error, not a batch request.
    done = commands.add_parser("done", help="mark a task as done")
    done.add_argument("id", type=_task_id, help="ID of the task to mark done")
    done.set_defaults(
        run=_update,
        name=None,
        priority=None,
        status=Status.DONE.value,
        due=None,
        clear_due=False,
        description=None,
        clear_description=False,
    )
    delete = commands.add_parser("delete", help="delete a task, after asking")
    delete.add_argument("id", type=_task_id, help="ID of the task to delete")
    delete.set_defaults(run=_delete)
    return parser


# What the user can do when the home directory cannot be used: `--global` and a `~` in
# `--dir` need it, and a full path to `--dir` does not. `infrastructure` gives the
# reason and this is the advice, so the layer below names no option.
_FULL_PATH_HINT = "; use --dir with a full path"


def main(argv: list[str] | None = None) -> int:
    """Run the command in `argv` (the process arguments by default).

    The return value is the exit code: the console script passes it to
    `sys.exit`. A bad option value exits 2 inside argparse. Anything else that
    goes wrong at runtime prints one line to standard error and returns 1, and so
    does a reader that closes the pipe early, quietly.
    """
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        path = list_path(use_global=args.use_global, directory=args.directory)
        lines = args.run(args, path)
    except (ValueError, OSError) as error:
        # `Task` and `load` raise ValueError for a blank name or a corrupt file
        # (M2 made it the one type); OSError is a file that cannot be read or written.
        hint = _FULL_PATH_HINT if isinstance(error, HomeDirectoryError) else ""
        _release_stdout()
        _say(f"{parser.prog}: error: {error}{hint}", sys.stderr)
        return 1
    return _show(lines, parser.prog)
