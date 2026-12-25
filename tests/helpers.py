"""Clock constants, and the helpers the command test modules share."""

# Private helpers: their names, the tests that use them, and their own docstrings
# carry the intent.
# pylint: disable=missing-function-docstring

import json
import os
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import pytest

from task_tracker import main
from task_tracker.domain.priority import Priority
from task_tracker.domain.status import Status
from task_tracker.domain.task import Task
from task_tracker.infrastructure.locking import locked
from task_tracker.infrastructure.storage import load, save

# D6 chose naive local time on purpose, so DTZ001 does not apply to these values.
CLOCK = datetime(2026, 10, 31, 9, 30, 0)  # noqa: DTZ001
NOV_1 = datetime(2026, 11, 1)  # noqa: DTZ001
NOV_2 = datetime(2026, 11, 2)  # noqa: DTZ001
NOV_3 = datetime(2026, 11, 3)  # noqa: DTZ001
NOV_2_TIMED = datetime(2026, 11, 2, 10, 30, 45)  # noqa: DTZ001
OCT_1 = datetime(2026, 10, 1)  # noqa: DTZ001
OCT_5 = datetime(2026, 10, 5)  # noqa: DTZ001
OCT_5_MORNING = datetime(2026, 10, 5, 9, 0)  # noqa: DTZ001
OCT_5_EVENING = datetime(2026, 10, 5, 17, 0)  # noqa: DTZ001
OCT_10 = datetime(2026, 10, 10)  # noqa: DTZ001
OCT_1_NINE = datetime(2026, 10, 1, 9, 0)  # noqa: DTZ001
DEC_1 = datetime(2026, 12, 1)  # noqa: DTZ001


def _case_variants(text: str) -> list[str]:
    alternating = "".join(
        character.upper() if index % 2 else character.lower()
        for index, character in enumerate(text)
    )
    return [text.lower(), text.upper(), text.capitalize(), alternating]


def _assert_name_and_enum_help(
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    argv: list[str],
):
    monkeypatch.setenv("COLUMNS", "200")

    with pytest.raises(SystemExit) as exit_info:
        main(argv)

    help_text = capsys.readouterr().out
    assert exit_info.value.code == 0
    assert "double quotes" in help_text
    assert '"Pay rent"' in help_text
    assert "case-insensitive" in help_text


def _top_level_subcommand_line(
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    command: str,
) -> str:
    """Return the one-line description the top-level help shows for `command`.

    A wide terminal keeps argparse from wrapping the line being checked. The
    usage block and the subcommand summary never contain the command in spaced
    form, so the first match is the subcommand's own row below them.
    """
    monkeypatch.setenv("COLUMNS", "200")

    with pytest.raises(SystemExit) as exit_info:
        main(["--help"])

    assert exit_info.value.code == 0
    return next(
        line for line in capsys.readouterr().out.splitlines() if f" {command} " in line
    )


def _table_rows(output: str) -> list[list[str]]:
    rows = []
    for line in output.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if cells[0] != "ID":
            rows.append(cells)
    return rows


def _listed_names(capsys: pytest.CaptureFixture[str]) -> list[str]:
    return [row[-1] for row in _table_rows(capsys.readouterr().out)]


# One keyword per field a test seeds, each optional, so the count is not a burden.
def _stored(  # pylint: disable=too-many-arguments
    task_id: int,
    name: str,
    *,
    description: str = "",
    priority: Priority = Priority.LOW,
    due: datetime | None = None,
    date_completed: datetime | None = None,
) -> Task:
    """A task stored on 2026-10-01 at 09:00, DONE when it has a date completed."""
    # The field list comes from the dataclass, so a new field needs no change here.
    # Every stamp is on or before the date completed, as `restore` requires.
    record = asdict(Task(task_id, name)) | {
        "created": OCT_1_NINE,
        "updated": OCT_1_NINE,
        "start": OCT_1_NINE,
        "stop": OCT_1_NINE,
        "description": description,
        "priority": priority,
        "status": Status.TO_DO if date_completed is None else Status.DONE,
        "due": due,
        "date_completed": date_completed,
    }
    return Task.restore(record)


def _done(
    task_id: int, name: str, completed: datetime, due: datetime | None = None
) -> Task:
    """A DONE task completed on `completed`. Only `restore` can build a past one."""
    return _stored(task_id, name, due=due, date_completed=completed)


def _assert_one_line_error(capsys: pytest.CaptureFixture[str], mention: str) -> str:
    """Check the error that was printed and return it for further checks."""
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("task-tracker: error: ")
    assert mention in captured.err
    # One line, and no traceback.
    assert len(captured.err.splitlines()) == 1
    return captured.err


_ERRORS_FILE = "errors.txt"


@contextmanager
def _run_in_a_new_process(
    folder: Path,
    argv: list[str],
    stdout: int,
    *,
    close_stdout: bool = False,
    stdin: int = subprocess.DEVNULL,
) -> Iterator[subprocess.Popen[str]]:
    """Run `task-tracker` with `argv` in `folder`; wait for it when the block ends.

    Its standard error goes to `errors.txt` in `folder`, so a test reads exactly
    what a terminal would have shown. Its standard input is empty unless `stdin`
    says otherwise. With `close_stdout` the shell closes descriptor 1 before it
    starts the program, as cron and some service managers do, and `stdout` is not
    used.
    """
    # The console script does the same: it passes the return value to sys.exit.
    code = "import sys, task_tracker; sys.exit(task_tracker.main(sys.argv[1:]))"
    command = [sys.executable, "-c", code, *argv]
    if close_stdout:
        command = ["sh", "-c", 'exec "$@" >&-', "sh", *command]
    with (
        (folder / _ERRORS_FILE).open("w", encoding="utf-8") as error_file,
        subprocess.Popen(
            command,
            cwd=folder,
            stdin=stdin,
            stdout=stdout,
            stderr=error_file,
            text=True,
        ) as child,
    ):
        yield child


# Each (name, text) pair is an ID that `_task_id` refuses. Shared by the tests for
# `show`, `update`, `done`, and `delete`.
BAD_ID_CASES = [
    ("id-word", "one"),
    ("id-part", "1.5"),
    ("id-plus-sign", "+1"),
    ("id-underscore", "0_1"),
    ("id-spaces", " 1 "),
    ("id-arabic-indic-digit", "\u0661"),
    ("id-negative", "-1"),
    ("id-zero", "0"),
]


def _set_home(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    """Point the platform's home lookup at `value`.

    POSIX `expanduser` reads HOME; Windows reads USERPROFILE first (the gap
    M7 documented). A test that simulates a home directory must set both, so
    the same premise holds on every platform the matrix runs.
    """
    monkeypatch.setenv("HOME", value)
    if os.name == "nt":
        monkeypatch.setenv("USERPROFILE", value)


def _answer_with(monkeypatch: pytest.MonkeyPatch, reply: str) -> list[str]:
    """Patch `input` to answer `reply`; return the list that collects each prompt."""
    prompts: list[str] = []

    def fake_input(prompt: str = "") -> str:
        prompts.append(prompt)
        return reply

    monkeypatch.setattr("builtins.input", fake_input)
    return prompts


def _record_lock_seams(monkeypatch: pytest.MonkeyPatch, events: list[str]) -> None:
    """Patch the `cli.load`, `cli.save`, and `cli.locked` seams to record order.

    The delete and the update/done locking tests prove the same window, so the
    three recorders are one definition instead of a copy, and each test keeps
    its own event-order assertion.
    """

    def recording_load(path: Path) -> list[Task]:
        events.append("load")
        return load(path)

    def recording_save(tasks: list[Task], path: Path) -> None:
        events.append("save")
        save(tasks, path)

    @contextmanager
    def recording_locked(path: Path) -> Iterator[None]:
        events.append("lock")
        with locked(path):
            yield
        events.append("unlock")

    monkeypatch.setattr("task_tracker.cli.load", recording_load)
    monkeypatch.setattr("task_tracker.cli.save", recording_save)
    monkeypatch.setattr("task_tracker.cli.locked", recording_locked)


def _rewrite_by_hand(path: Path) -> bytes:
    """Rewrite the stored records with indent=4, which `save` never writes.

    A file `save` wrote would come out the same if a command rewrote it, so a
    no-op test could not tell the difference. The hand-formatted bytes make an
    unchanged file proof that nothing was written. Returns them for the test
    to compare against.
    """
    records = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps(records, indent=4), encoding="utf-8")
    return path.read_bytes()
