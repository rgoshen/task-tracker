"""Holding one task list while a command reads it, changes it and writes it back.

#27: two commands that load and save at the same moment each write the whole
file, and the second save replaces the first, so a task is lost. The lock below
serialises them. A holder that dies lets the lock go: the kernel releases it on
POSIX, and the operating system releases it with the process's handles on
Windows.
"""

import contextlib
import os
import sys
import time
from collections.abc import Iterator
from pathlib import Path

# Windows waits this long between attempts. `msvcrt.locking(LK_LOCK)` gives up
# after 10 attempts of a second, and a burst of 20 adds must all get through,
# so the retry loop below does not cap the wait.
_RETRY_SECONDS = 0.05


@contextlib.contextmanager
def locked(path: Path) -> Iterator[None]:
    """Hold the list at `path` exclusively for the block.

    The lock file is a hidden sibling of the resolved target, so two names for
    one list share one lock, as `load` and `save` resolve. The directory above
    it is created with mode 0o700, like `save`, and the lock file itself is
    owner-only. The lock file is never deleted: removing it could let two
    processes hold locks on different inodes of one name.
    """
    target = path.resolve()
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    descriptor = os.open(
        target.with_name(f".{target.name}.lock"), os.O_RDWR | os.O_CREAT, 0o600
    )
    try:
        _lock(descriptor)
        try:
            yield
        finally:
            _unlock(descriptor)
    finally:
        os.close(descriptor)


# The platform imports sit inside their functions so that this module imports on
# every platform: `fcntl` does not exist on Windows and `msvcrt` nowhere else;
# the `import-outside-toplevel` suppressions below are for that reason. The
# guards in the two Windows functions are for the type checkers, which run on
# Linux and macOS and resolve `msvcrt` to nothing there (verified with pyright
# and mypy 2.1.0 on 2026-12-08); the tests replace `sys.platform` to drive that
# path anywhere.


def _lock(descriptor: int) -> None:
    """Take the exclusive lock, waiting as long as the holder lives."""
    if sys.platform == "win32":
        _lock_windows(descriptor)
    else:
        _lock_posix(descriptor)


def _unlock(descriptor: int) -> None:
    """Give the lock up; the caller closes the descriptor right after."""
    if sys.platform == "win32":
        _unlock_windows(descriptor)
    else:
        _unlock_posix(descriptor)


def _lock_posix(descriptor: int) -> None:
    import fcntl  # pylint: disable=import-outside-toplevel

    fcntl.flock(descriptor, fcntl.LOCK_EX)


def _unlock_posix(descriptor: int) -> None:
    import fcntl  # pylint: disable=import-outside-toplevel

    fcntl.flock(descriptor, fcntl.LOCK_UN)


def _lock_windows(descriptor: int) -> None:
    if sys.platform == "win32":
        # The locked region starts at the current position, so the descriptor
        # goes back to the start before every attempt.
        import msvcrt  # pylint: disable=import-outside-toplevel

        os.lseek(descriptor, 0, os.SEEK_SET)
        while True:
            try:
                msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
            except OSError:
                time.sleep(_RETRY_SECONDS)
                os.lseek(descriptor, 0, os.SEEK_SET)
            else:
                return


def _unlock_windows(descriptor: int) -> None:
    if sys.platform == "win32":
        import msvcrt  # pylint: disable=import-outside-toplevel

        os.lseek(descriptor, 0, os.SEEK_SET)
        msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)
