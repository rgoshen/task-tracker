"""Tests for failures while writing the output (review of PR #26)."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring
# The delete module's stdin-at-EOF test pins the same one-error-line contract
# through a different stdin failure, so the two ends look alike on purpose.
# pylint: disable=duplicate-code

import io
import json
import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace

import pytest
from helpers import _ERRORS_FILE, _run_in_a_new_process

from task_tracker import main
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
@pytest.mark.parametrize("argv", [["list"], ["list", "--json"]], ids=["table", "json"])
def test_a_pipe_that_is_already_closed_ends_a_short_list_quietly(
    tmp_path: Path, argv: list[str]
):
    # A short list sits in the buffer until the flush, so this is the flush's test.
    save([Task(1, "Buy milk")], tmp_path / "tasks.json")
    read_end, write_end = os.pipe()
    os.close(read_end)

    with _run_in_a_new_process(tmp_path, argv, write_end) as child:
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
        (["list", "--json"], ["first"]),
        (["add", "second"], ["first", "second"]),
        (["show", "1"], ["first"]),
        (["show", "1", "--json"], ["first"]),
    ],
    ids=["list", "list-json", "add", "show", "show-json"],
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


# --- M16 (#62): writing the JSON document ---

# One task name carrying everything the writer must survive: text that is not
# ASCII, a quote, a literal backslash, the table delimiter, a line break, and
# the three characters the terminal-safety escapes must replace.
_TRICKY_NAME = 'café 🎉 "quoted" \\ pipe| a\nline \x1b esc \x85 nel \u202e bidi'

_CHILD_CODE = "import sys, task_tracker; sys.exit(task_tracker.main(sys.argv[1:]))"


def _run_child(
    tmp_path: Path, argv: list[str], *, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[bytes]:
    """Run one command in a child process; stdout and stderr come back as bytes."""
    return subprocess.run(
        [sys.executable, "-c", _CHILD_CODE, *argv],
        cwd=tmp_path,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        env=env,
        timeout=30,
        check=False,
    )


def test_list_json_writes_utf_8_bytes_when_stdout_is_configured_ascii(
    tmp_path: Path,
):
    # PYTHONIOENCODING=ascii: the document must not pass through the ascii text
    # layer, which would escape or refuse every non-ASCII character.
    save([Task(1, _TRICKY_NAME)], tmp_path / "tasks.json")

    completed = _run_child(
        tmp_path,
        ["list", "--json"],
        env={**os.environ, "PYTHONIOENCODING": "ascii"},
    )

    assert completed.returncode == 0
    assert completed.stderr == b""
    # café and the emoji stay literal UTF-8, as in the storage file.
    assert "café".encode() in completed.stdout
    assert "🎉".encode() in completed.stdout
    # ESC, NEL and the bidi mark never reach the wire as raw bytes.
    assert b"\x1b" not in completed.stdout
    assert "\x85".encode() not in completed.stdout
    assert "\u202e".encode() not in completed.stdout
    # One line plus the trailing newline, and the name parses back exactly.
    assert completed.stdout.count(b"\n") == 1
    document = json.loads(completed.stdout.decode("utf-8"))
    assert document[0]["name"] == _TRICKY_NAME


class _TextOnlyStdout:
    """A stdout stand-in with no binary buffer and no descriptor.

    The document reaches it as the decoded string, written directly: a text
    stream configured for another encoding would escape or refuse the
    document, and the document is already terminal-safe.
    """

    def __init__(self) -> None:
        self.parts: list[str] = []
        self.flushed = False

    def write(self, text: str) -> int:
        self.parts.append(text)
        return len(text)

    def flush(self) -> None:
        self.flushed = True


def test_list_json_writes_the_decoded_document_to_a_text_only_stdout(
    project: Path, monkeypatch: pytest.MonkeyPatch
):
    save([Task(1, _TRICKY_NAME)], project)
    capture = _TextOnlyStdout()
    monkeypatch.setattr(sys, "stdout", capture)

    exit_code = main(["list", "--json"])

    assert exit_code == 0
    assert capture.flushed
    text = "".join(capture.parts)
    assert "café" in text
    assert "🎉" in text
    assert "\x1b" not in text
    assert "\x85" not in text
    assert "\u202e" not in text
    assert json.loads(text)[0]["name"] == _TRICKY_NAME


class _CountingBinarySink:  # pylint: disable=too-few-public-methods
    """A binary sink that accepts at most `max_per_write` bytes per write.

    With `refuses` set, every write after the first returns `refusal` (0 or
    None) instead of a count: a sink that stops accepting is an output failure,
    not a retry loop. `refusal` may be None, so `refuses` says whether to
    refuse at all. One public method is the point: the double's whole contract
    is a `write` that may accept nothing, and a second method would be scenery.
    """

    def __init__(
        self, max_per_write: int, refusal: int | None = None, *, refuses: bool = False
    ) -> None:
        self.max_per_write = max_per_write
        self.refusal = refusal
        self.refuses = refuses
        self.collected = bytearray()
        self.writes = 0

    def write(self, data: bytes) -> int | None:
        self.writes += 1
        if self.refuses and self.writes > 1:
            return self.refusal
        accepted = min(self.max_per_write, len(data))
        self.collected.extend(data[:accepted])
        return accepted


class _BinaryStdout:
    """A stdout stand-in whose only writable surface is a binary buffer."""

    def __init__(self, sink: _CountingBinarySink) -> None:
        self.buffer = sink
        self.flushed = False

    def flush(self) -> None:
        self.flushed = True

    def write(self, data: bytes) -> int:
        raise AssertionError(
            "human text reached a binary-only stdout: the JSON path is missing"
        )


def test_list_json_advances_through_a_slow_binary_sink_to_the_full_document(
    project: Path, monkeypatch: pytest.MonkeyPatch
):
    save([Task(1, "Buy milk")], project)
    sink = _CountingBinarySink(max_per_write=3)
    stdout = _BinaryStdout(sink)
    monkeypatch.setattr(sys, "stdout", stdout)

    exit_code = main(["list", "--json"])
    document = sink.collected.decode("utf-8")

    assert exit_code == 0
    assert stdout.flushed
    assert sink.writes > 1  # the sink really did accept only three bytes a write
    assert document.count("\n") == 1
    assert document.endswith("\n")
    assert [task["id"] for task in json.loads(document)] == [1]


@pytest.mark.parametrize("refusal", [0, None], ids=["zero", "none"])
def test_a_binary_sink_that_stops_accepting_ends_the_json_with_one_error(
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    refusal: int | None,
):
    save([Task(1, "Buy milk")], project)
    sink = _CountingBinarySink(max_per_write=3, refusal=refusal, refuses=True)
    stdout = _BinaryStdout(sink)
    monkeypatch.setattr(sys, "stdout", stdout)

    exit_code = main(["list", "--json"])
    captured = capsys.readouterr()

    assert exit_code == 1
    # The accepted prefix is all that got through, and the refusal was not retried.
    assert bytes(sink.collected) == b'[{"'
    assert sink.writes == 2
    assert captured.out == ""
    assert captured.err.startswith("task-tracker: error: cannot write the output: ")
    assert len(captured.err.splitlines()) == 1


class _UnencodableStdout:
    """A text-only stdout whose write fails: the document cannot be encoded."""

    def write(self, text: str) -> int:
        raise UnicodeEncodeError("ascii", "café", 3, 4, "ordinal not in range(128)")

    def flush(self) -> None:
        pass


def test_a_text_stdout_that_cannot_encode_the_json_document_exits_1_without_a_traceback(
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
):
    save([Task(1, "café")], project)
    monkeypatch.setattr(sys, "stdout", _UnencodableStdout())

    exit_code = main(["list", "--json"])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert captured.out == ""
    assert captured.err.startswith("task-tracker: error: cannot write the output: ")
    assert len(captured.err.splitlines()) == 1


def test_a_reader_that_stops_early_ends_the_json_list_quietly(tmp_path: Path):
    # `task-tracker list --json | head -c 16`: the whole document is one line, so
    # the reader takes a small prefix and leaves. 3000 tasks are more than a pipe
    # holds, so the writer is still mid-document when the reader goes.
    save(
        [Task(number, f"task {number}") for number in range(1, 3001)],
        tmp_path / "tasks.json",
    )

    with (
        (tmp_path / _ERRORS_FILE).open("w", encoding="utf-8") as error_file,
        subprocess.Popen(
            [sys.executable, "-c", _CHILD_CODE, "list", "--json"],
            cwd=tmp_path,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=error_file,
        ) as child,
    ):
        assert isinstance(child.stdout, io.BufferedReader)
        prefix = child.stdout.read1(16)
        child.stdout.close()
        child.wait(timeout=30)

    assert prefix.startswith(b"[")
    assert (tmp_path / _ERRORS_FILE).read_text(encoding="utf-8") == ""
    # Python's own exit code for a broken pipe (the `signal` module's SIGPIPE note).
    assert child.returncode == 1
