"""Fixtures, clock constants, and helpers shared by the command test modules."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import pytest

from task_tracker.domain.priority import Priority
from task_tracker.domain.status import Status
from task_tracker.domain.task import Task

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


@pytest.fixture(name="project")
def _project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Run from an empty directory and return where its task list will live."""
    monkeypatch.chdir(tmp_path)
    return tmp_path / "tasks.json"


@pytest.fixture(name="home", autouse=True)
def _home(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> Path:
    """Point HOME at an empty directory outside the cwd and return it.

    Autouse, so no test in any module can reach the real home directory.
    `Path.home()` reads HOME first on POSIX (via `os.path.expanduser`).
    """
    home = tmp_path_factory.mktemp("home")
    monkeypatch.setenv("HOME", str(home))
    return home


@pytest.fixture(autouse=True)
def _plain_help(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep argparse from colouring its output, whatever the developer's shell sets.

    Python 3.14 colours `--help` when `FORCE_COLOR` or `PYTHON_COLORS` is set, even
    into a pipe, and the help tests look for a line that starts with an option name.
    `PYTHON_COLORS` is read before `NO_COLOR`, which is read before `FORCE_COLOR`.
    """
    monkeypatch.setenv("PYTHON_COLORS", "0")


@pytest.fixture
def fixed_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    # Two runs of `add` a moment apart must stamp the same time, or comparing
    # the tasks they store would fail on whichever second the clock ticked over.
    monkeypatch.setattr("task_tracker.domain.task._now", lambda: CLOCK)


def _listed_names(capsys: pytest.CaptureFixture[str]) -> list[str]:
    # Each line ends with the task's name, and the names used here are one word.
    return [line.split()[-1] for line in capsys.readouterr().out.splitlines()]


def _stored(
    task_id: int,
    name: str,
    *,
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


# Each (name, text) pair is an ID that `_task_id` refuses. Shared by `update` and
# `delete`, so both commands are checked against one list.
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


def _answer_with(monkeypatch: pytest.MonkeyPatch, reply: str) -> list[str]:
    """Patch `input` to answer `reply`; return the list that collects each prompt."""
    prompts: list[str] = []

    def fake_input(prompt: str = "") -> str:
        prompts.append(prompt)
        return reply

    monkeypatch.setattr("builtins.input", fake_input)
    return prompts
