"""Tests for failures while writing the output (review of PR #26)."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring
# The delete module's stdin-at-EOF test pins the same one-error-line contract
# through a different stdin failure, so the two ends look alike on purpose.
# pylint: disable=duplicate-code

import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace

import pytest
from helpers import _ERRORS_FILE, _run_in_a_new_process

from task_tracker.cli import _discard_stdout
from task_tracker.domain.task import Task
from task_tracker.infrastructure.storage import load, save

# --- review of PR #26: failures while writing the output ---


def test_a_reader_that_stops_early_ends_the_list_quietly(tmp_path: Path):
    # `task-tracker list | head -1`: the reader leaves while the list is still being
    # written. 3000 lines are more than a pipe holds, so the writer notices.
    save(
        [Task(number, f"task {number}") for number in range(1, 3001)],
        tmp_path / "tasks.json",
    )

    with _run_in_a_new_process(tmp_path, ["list"], subprocess.PIPE) as child:
        assert child.stdout is not None
        first_line = child.stdout.readline()
        child.stdout.close()
        child.wait(timeout=30)

    assert first_line.startswith("+")
    assert first_line.rstrip("\n").strip("+-") == ""
    assert (tmp_path / _ERRORS_FILE).read_text(encoding="utf-8") == ""
    # Python's own exit code for a broken pipe (the `signal` module's SIGPIPE note).
    assert child.returncode == 1


@pytest.mark.skipif(
    sys.platform == "win32",
    reason=(
        "Windows maps a write to a dead pipe to an OSError the product "
        "reports; the quiet exit is POSIX SIGPIPE semantics (M3)"
    ),
)
def test_a_pipe_that_is_already_closed_ends_a_short_list_quietly(tmp_path: Path):
    # A short list sits in the buffer until the flush, so this is the flush's test.
    save([Task(1, "Buy milk")], tmp_path / "tasks.json")
    read_end, write_end = os.pipe()
    os.close(read_end)

    with _run_in_a_new_process(tmp_path, ["list"], write_end) as child:
        os.close(write_end)
        child.wait(timeout=30)

    assert (tmp_path / _ERRORS_FILE).read_text(encoding="utf-8") == ""
    assert child.returncode == 1


def test_an_error_after_a_prompt_nobody_could_read_still_exits_1_without_a_second_error(
    tmp_path: Path,
):
    # `input` writes the prompt to a pipe whose reader has gone, swallows the flush
    # error, and leaves the bytes in the buffer. When the command then ends with an
    # error, the flush at exit failed again: "Exception ignored" and exit code 120.
    save([Task(1, "Buy milk")], tmp_path / "tasks.json")
    read_end, write_end = os.pipe()
    os.close(read_end)

    with _run_in_a_new_process(tmp_path, ["delete", "1"], write_end) as child:
        os.close(write_end)
        child.wait(timeout=30)

    error = (tmp_path / _ERRORS_FILE).read_text(encoding="utf-8")
    assert child.returncode == 1
    expected = "task-tracker: error: no answer to the prompt: task 1 was not deleted"
    if sys.platform == "win32":
        # Writing the prompt to a pipe whose reader is gone leaves platform
        # noise (a leading blank line) before the product's error; the
        # one-error-line contract is the non-blank lines of the file.
        lines = [line for line in error.splitlines() if line.strip()]
        assert lines == [expected]
    else:
        assert error == f"{expected}\n"


# Each command, and the task names the file holds after it ran: `add` saves.
_OUTPUT_COMMANDS = pytest.mark.parametrize(
    ("argv", "stored"),
    [
        (["list"], ["first"]),
        (["add", "second"], ["first", "second"]),
        (["show", "1"], ["first"]),
    ],
    ids=["list", "add", "show"],
)


@pytest.mark.skipif(sys.platform == "win32", reason="needs a read-only descriptor")
@_OUTPUT_COMMANDS
def test_a_write_that_fails_ends_with_one_error_line_and_exit_1(
    tmp_path: Path, argv: list[str], stored: list[str]
):
    # Standard output is a descriptor opened for reading only, so every write to it
    # fails with EBADF: an OSError that is not a broken pipe. A fake `sys.stdout`
    # would have no buffer for Python to flush again at exit, which is where exit
    # code 120 and the "Exception ignored" lines came from.
    save([Task(1, "first")], tmp_path / "tasks.json")
    sink = tmp_path / "sink.txt"
    sink.write_text("", encoding="utf-8")
    read_only = os.open(sink, os.O_RDONLY)
    try:
        with _run_in_a_new_process(tmp_path, argv, read_only) as child:
            child.wait(timeout=30)
    finally:
        os.close(read_only)

    error_lines = (tmp_path / _ERRORS_FILE).read_text(encoding="utf-8").splitlines()
    assert child.returncode == 1
    assert len(error_lines) == 1
    assert error_lines[0].startswith("task-tracker: error: cannot write the output: ")
    # `add` saves before it prints, and the task stays saved.
    assert [task.name for task in load(tmp_path / "tasks.json")] == stored


@pytest.mark.skipif(sys.platform == "win32", reason="needs sh to close descriptor 1")
@_OUTPUT_COMMANDS
def test_a_closed_standard_output_is_not_an_error(
    tmp_path: Path, argv: list[str], stored: list[str]
):
    # With descriptor 1 closed, `sys.stdout` is None. `print` takes that to mean
    # "nowhere to write", so the command has nothing to complain about.
    save([Task(1, "first")], tmp_path / "tasks.json")

    with _run_in_a_new_process(
        tmp_path, argv, subprocess.DEVNULL, close_stdout=True
    ) as child:
        child.wait(timeout=30)

    assert (tmp_path / _ERRORS_FILE).read_text(encoding="utf-8") == ""
    assert child.returncode == 0
    assert [task.name for task in load(tmp_path / "tasks.json")] == stored


@pytest.fixture(name="stdout_file")
def _stdout_file(tmp_path: Path) -> Iterator[tuple[int, Path]]:
    """A real descriptor on a file that the test can read."""
    path = tmp_path / "stdout.txt"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT)
    yield descriptor, path
    os.close(descriptor)


def _become_stdout(monkeypatch: pytest.MonkeyPatch, descriptor: int) -> None:
    # Call this in the test body, not in a fixture: pytest's capture puts its own
    # stream back into `sys.stdout` when the body starts, which would replace this
    # one, and the helper would redirect the capture file instead.
    monkeypatch.setattr(sys, "stdout", SimpleNamespace(fileno=lambda: descriptor))


def test_discarding_standard_output_sends_later_writes_to_devnull(
    stdout_file: tuple[int, Path], monkeypatch: pytest.MonkeyPatch
):
    descriptor, path = stdout_file
    _become_stdout(monkeypatch, descriptor)

    _discard_stdout()
    os.write(descriptor, b"the flush at exit")

    assert path.read_bytes() == b""


def test_discarding_standard_output_leaves_no_descriptor_open(
    stdout_file: tuple[int, Path], monkeypatch: pytest.MonkeyPatch
):
    descriptor, _ = stdout_file
    _become_stdout(monkeypatch, descriptor)
    # `dup` returns the lowest free number, which is where `os.open` would put the
    # helper's own descriptor. If the helper keeps it, the lowest free number moves.
    lowest_free = os.dup(descriptor)
    os.close(lowest_free)

    _discard_stdout()

    still_lowest = os.dup(descriptor)
    os.close(still_lowest)
    assert still_lowest == lowest_free
