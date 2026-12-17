"""Tests for concurrent commands (issue #27)."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import io
import subprocess
import sys
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from pathlib import Path

import pytest
from helpers import _answer_with, _stored

from task_tracker import main
from task_tracker.domain.status import Status
from task_tracker.domain.task import Task
from task_tracker.infrastructure.locking import locked
from task_tracker.infrastructure.storage import load, save

# --- #27: concurrent commands ---


@contextmanager
def _commands_at_once(
    folder: Path, commands: list[list[str]]
) -> Iterator[list[subprocess.Popen[bytes]]]:
    """Start one child process per command line in `folder`, at the same moment.

    Each child's standard error goes to its own `errors-<n>.txt` in `folder`:
    children sharing one errors file would overwrite it, and none of them may
    block on a pipe nobody reads. A file never blocks, and a failing child's
    error line survives for the assertion to show. The block ends with every
    child killed and reaped, so a command that never ends fails the test
    instead of hanging the run.
    """
    # The console script does the same: it passes the return value to sys.exit.
    code = "import sys, task_tracker; sys.exit(task_tracker.main(sys.argv[1:]))"
    with ExitStack() as stack:
        children = []
        for number, command in enumerate(commands, 1):
            error_file = stack.enter_context(
                (folder / f"errors-{number}.txt").open("w", encoding="utf-8")
            )
            children.append(
                stack.enter_context(
                    subprocess.Popen(
                        [sys.executable, "-c", code, *command],
                        cwd=folder,
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=error_file,
                    )
                )
            )
        try:
            yield children
        finally:
            for child in children:
                child.kill()
                child.wait(timeout=30)


def test_twenty_adds_at_once_store_twenty_tasks_with_twenty_ids(tmp_path: Path):
    # #27, its first acceptance criterion. Without the lock each child reads the
    # same list and the last save replaces the others: the issue's script kept
    # 13 of 20 tasks in one run of 2026-12-08, and 17, 16 and 14 in earlier
    # ones. Every ID must be its own too: two commands that read the same list
    # compute the same next ID.
    with _commands_at_once(
        tmp_path, [["add", f"task {number}"] for number in range(1, 21)]
    ) as children:
        for child in children:
            child.wait(timeout=60)

        codes = [child.returncode for child in children]
        # A failing child's error line is the diagnosis; without it an
        # intermittent exit 1 is a blind flake (the Windows finding of
        # 2026-12-15).
        diagnostic = "\n".join(
            f"child {number} (exit {code}): "
            + (tmp_path / f"errors-{number}.txt").read_text(encoding="utf-8").strip()
            for number, code in enumerate(codes, 1)
            if code != 0
        )
        assert codes == [0] * 20, diagnostic

    tasks = load(tmp_path / "tasks.json")

    assert len(tasks) == 20
    assert {task.id for task in tasks} == set(range(1, 21))


def test_a_lock_holder_that_died_does_not_block_the_next_add(tmp_path: Path):
    # #27, its second acceptance criterion: a process that died while holding
    # the lock must not make the next command wait forever. The child takes the
    # lock through `locked` itself and is SIGKILLed while it holds it, the
    # hardest death a process can have. The add waits with a timeout, so a lock
    # the kernel never released fails the test instead of hanging the run.
    path = tmp_path / "tasks.json"
    code = (
        "import sys, time\n"
        "from pathlib import Path\n"
        "from task_tracker.infrastructure.locking import locked\n"
        "with locked(Path(sys.argv[1])):\n"
        "    print('ready', flush=True)\n"
        "    time.sleep(60)\n"
    )
    with subprocess.Popen(
        [sys.executable, "-c", code, str(path)],
        cwd=tmp_path,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    ) as child:
        assert child.stdout is not None
        assert child.stdout.readline().strip() == "ready"
        child.kill()
        child.wait(timeout=30)

    with _commands_at_once(tmp_path, [["add", "task 1"]]) as children:
        children[0].wait(timeout=30)

        assert children[0].returncode == 0

    tasks = load(tmp_path / "tasks.json")

    # The lock file outlives its holder; the lock itself did not.
    assert [task.name for task in tasks] == ["task 1"]
    assert (tmp_path / ".tasks.json.lock").exists()


def test_list_takes_no_lock_and_creates_no_lock_file(tmp_path: Path):
    # #27: readers need no lock — `save` replaces the file in one step, so a
    # list is always read whole — and a read-only command should not leave a
    # lock file behind. Wrapping `_list` in the lock would fail this test.
    save([Task(1, "Buy milk")], tmp_path / "tasks.json")

    exit_code = main(["list"])

    assert exit_code == 0
    assert not (tmp_path / ".tasks.json.lock").exists()


def test_two_updates_at_once_keep_both_changes(tmp_path: Path):
    # #27 on `update`: the same read-modify-write window, so a concurrent update
    # replaces the other's change while both commands still report success. The
    # children start at the same moment, as in the `add` test above.
    save(
        [Task(1, "Buy milk"), Task(2, "File taxes")],
        tmp_path / "tasks.json",
    )

    with _commands_at_once(
        tmp_path,
        [
            ["update", "1", "--name", "Buy oat milk"],
            ["update", "2", "--name", "File taxes early"],
        ],
    ) as children:
        for child in children:
            child.wait(timeout=60)

        assert [child.returncode for child in children] == [0, 0]

    tasks = load(tmp_path / "tasks.json")

    assert {task.id: task.name for task in tasks} == {
        1: "Buy oat milk",
        2: "File taxes early",
    }


def test_delete_locks_the_list_between_its_last_read_and_its_save(
    project: Path, monkeypatch: pytest.MonkeyPatch
):
    # #27 wiring: the re-read after the prompt and the save that follows it must
    # happen under one hold of the lock, or an `add` stored between the two
    # reads is lost. The first read, which feeds the prompt, stays outside the
    # lock: holding one across a person was rejected in M6.
    _answer_with(monkeypatch, "y")
    save([_stored(1, "Buy milk")], project)
    events: list[str] = []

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

    exit_code = main(["delete", "1"])

    assert exit_code == 0
    assert events == ["load", "lock", "load", "save", "unlock"]
    assert not load(project)


@pytest.mark.parametrize(
    "argv",
    [["update", "1", "--status", "DONE"], ["done", "1"]],
    ids=["update", "done"],
)
def test_update_and_done_take_the_lock_in_the_same_order(
    project: Path, monkeypatch: pytest.MonkeyPatch, argv: list[str]
):
    # #59: `done` must hold the lock over the same load-to-save window as
    # `update`, or two completions at the same moment would each write the
    # list from the same read and the second save would replace the first.
    save([_stored(1, "Buy milk")], project)
    events: list[str] = []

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

    exit_code = main(argv)

    assert exit_code == 0
    assert load(project)[0].status is Status.DONE
    assert events == ["lock", "load", "save", "unlock"]


def test_a_task_added_while_delete_asks_stays_when_the_answer_is_yes(
    tmp_path: Path,
):
    # M6's promise as a process test, and #27's window closed for `delete`: the
    # add below lands while the prompt waits, and the re-read under the lock
    # then sees it, so the answer "y" removes only the task that was shown.
    save([Task(1, "Buy milk")], tmp_path / "tasks.json")
    # The console script does the same: it passes the return value to sys.exit.
    # `-u` is what puts the prompt in the pipe at all: `input` writes it to a
    # stdout the test cannot promise is flushed, and a block-buffered pipe
    # would hold it until the process ends.
    code = "import sys, task_tracker; sys.exit(task_tracker.main(sys.argv[1:]))"
    with subprocess.Popen(
        [sys.executable, "-u", "-c", code, "delete", "1"],
        cwd=tmp_path,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    ) as deleter:
        # `read1` on the raw pipe, not `readline`: the prompt ends in a space,
        # not a newline, and readline waits for a line break that never comes.
        # read1 returns as soon as any bytes are there, which is all the test
        # needs to know the prompt is open.
        assert isinstance(deleter.stdout, io.BufferedReader)
        assert deleter.stdout.read1(256).startswith(b"Delete task 1: Buy milk?")

        with _commands_at_once(tmp_path, [["add", "New task"]]) as children:
            children[0].wait(timeout=60)

            assert children[0].returncode == 0

        if deleter.stdin is not None:
            deleter.stdin.write(b"y\n")
            deleter.stdin.close()
        deleter.wait(timeout=30)

    tasks = load(tmp_path / "tasks.json")

    assert [task.name for task in tasks] == ["New task"]
