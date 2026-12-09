"""Tests for the lock that keeps concurrent commands from losing a change.

#27: two commands that load and save at the same moment each write the whole
file, and the second save replaces the first. `locked` is what serialises them.
"""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from task_tracker.infrastructure.locking import locked

# How long a "must still be waiting" assertion gives a broken lock to take it.
_GRACE_SECONDS = 0.5
# How long a "must get through" assertion waits for the holder to let go.
_WAIT_SECONDS = 10


def _acquire_in_the_background(path: Path) -> threading.Event:
    """Start a thread that takes `locked(path)`; the event is set when it does.

    The acquisition runs off the test thread so a lock that never comes free
    fails the waiting assertion instead of hanging the run.
    """
    taken = threading.Event()

    def acquire():
        with locked(path):
            taken.set()

    thread = threading.Thread(target=acquire, daemon=True)
    thread.start()
    return taken


def test_the_lock_file_is_a_hidden_sibling_of_the_list(tmp_path: Path):
    # Hidden, like the temporary files `save` leaves behind after a failure, and
    # never deleted: two processes could then hold locks on different inodes of
    # one name. Locking creates the lock only, not the list.
    with locked(tmp_path / "tasks.json"):
        pass

    assert (tmp_path / ".tasks.json.lock").exists()
    assert not (tmp_path / "tasks.json").exists()


def test_the_lock_file_is_owner_only(tmp_path: Path):
    # The list is owner-only (M2); its lock says nothing about the tasks but
    # sits beside them, and takes the same care.
    with locked(tmp_path / "tasks.json"):
        pass

    mode = (tmp_path / ".tasks.json.lock").stat().st_mode & 0o777

    assert mode == 0o600


def test_a_missing_directory_above_the_list_is_created_for_its_owner(tmp_path: Path):
    # The first `add` on a fresh `--dir` locks before it loads, so the lock
    # creates what `save` would have created, with the same mode (M7).
    with locked(tmp_path / "nested" / "dir" / "tasks.json"):
        pass

    mode = (tmp_path / "nested" / "dir").stat().st_mode & 0o777

    assert mode == 0o700


def test_the_lock_follows_the_resolved_path(tmp_path: Path):
    # `load` and `save` resolve the path, so `missing/../x` is `x` to both
    # (review of PR #31). The lock must agree, or a stray `missing/` appears and
    # the two names of one list get locks of their own.
    chosen = tmp_path / "missing" / ".." / "tasks.json"

    with locked(chosen):
        pass

    assert (tmp_path / ".tasks.json.lock").exists()
    assert not (tmp_path / "missing").exists()


def test_a_second_holder_in_the_same_process_waits_until_the_first_exits(
    tmp_path: Path,
):
    # flock treats each open descriptor on its own, even inside one process, so
    # this pins exclusion without a second process. A lock that is shared, or
    # given up before the block ends, lets the second holder through at once.
    path = tmp_path / "tasks.json"
    entered = threading.Event()
    release = threading.Event()

    def first():
        with locked(path):
            entered.set()
            release.wait(timeout=_WAIT_SECONDS)

    holder = threading.Thread(target=first)
    holder.start()
    assert entered.wait(timeout=_WAIT_SECONDS)

    second = _acquire_in_the_background(path)
    time.sleep(_GRACE_SECONDS)
    assert not second.is_set()

    release.set()
    holder.join(timeout=_WAIT_SECONDS)

    assert second.wait(timeout=_WAIT_SECONDS)


def test_a_holder_in_another_process_blocks_the_next_one_until_it_exits(
    tmp_path: Path,
):
    # The shape of #27: one command holds the list while another wants it. The
    # child takes the lock through `locked` itself, says so, and holds it until
    # its standard input ends.
    path = tmp_path / "tasks.json"
    with subprocess.Popen(
        [
            sys.executable,
            "-c",
            (
                "import sys\n"
                "from pathlib import Path\n"
                "from task_tracker.infrastructure.locking import locked\n"
                "with locked(Path(sys.argv[1])):\n"
                "    print('ready', flush=True)\n"
                "    sys.stdin.readline()\n"
            ),
            str(path),
        ],
        cwd=tmp_path,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as child:
        assert child.stdout is not None
        assert child.stdout.readline().strip() == "ready"

        second = _acquire_in_the_background(path)
        time.sleep(_GRACE_SECONDS)
        assert not second.is_set()

        # Closing standard input ends the child, and the lock with it. A failed
        # assertion above still gets here: the context manager closes the
        # streams on its way out, so the child sees the end of its input too.
        if child.stdin is not None:
            child.stdin.close()
        child.wait(timeout=_WAIT_SECONDS * 3)

        assert second.wait(timeout=_WAIT_SECONDS)


def test_the_lock_is_released_when_the_block_raises(tmp_path: Path):
    # A command that fails after the lock (a blank name, a missing task) must
    # not leave the next command waiting on a lock nobody holds.
    path = tmp_path / "tasks.json"

    with pytest.raises(ValueError, match="boom"), locked(path):
        raise ValueError("boom")

    second = _acquire_in_the_background(path)

    assert second.wait(timeout=_WAIT_SECONDS)
