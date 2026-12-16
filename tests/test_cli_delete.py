"""Tests for the delete command and its confirmation prompt (M6)."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import io
import json
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest
from helpers import (
    _ERRORS_FILE,
    BAD_ID_CASES,
    _answer_with,
    _assert_one_line_error,
    _run_in_a_new_process,
    _stored,
)

from task_tracker import main
from task_tracker.domain.task import Task
from task_tracker.infrastructure.storage import load, save

# --- M6: delete ---


def _save_three(path: Path) -> None:
    save([_stored(1, "Buy milk"), _stored(2, "Walk dog"), _stored(3, "Pay rent")], path)


def _records(path: Path) -> list[dict[str, object]]:
    """The stored records as written, so a comparison is of the file itself."""
    return json.loads(path.read_text(encoding="utf-8"))


def test_delete_yes_removes_only_the_named_task(
    project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    # Given three stored tasks and a person who answers yes
    _save_three(project)
    before = _records(project)
    _answer_with(monkeypatch, "y")

    # When task 2 is deleted
    exit_code = main(["delete", "2"])

    # Then tasks 1 and 3 are stored exactly as they were
    assert exit_code == 0
    assert capsys.readouterr().out == "Deleted task 2: Walk dog\n"
    assert _records(project) == [before[0], before[2]]


def test_delete_no_keeps_every_task_and_leaves_the_file_bytes_alone(
    project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    # Hand-formatted with indent=4, which `save` never writes: a rewrite would change
    # the bytes, so an unchanged file proves the file was not written.
    _save_three(project)
    project.write_text(json.dumps(_records(project), indent=4), encoding="utf-8")
    before = project.read_bytes()
    _answer_with(monkeypatch, "n")

    exit_code = main(["delete", "2"])

    assert exit_code == 0
    assert capsys.readouterr().out == "Kept task 2: Walk dog\n"
    assert project.read_bytes() == before


@pytest.mark.parametrize("reply", ["y", "n"])
def test_delete_asks_with_the_id_and_the_name_before_it_changes_anything(
    project: Path, monkeypatch: pytest.MonkeyPatch, reply: str
):
    _save_three(project)
    prompts = _answer_with(monkeypatch, reply)

    main(["delete", "2"])

    assert prompts == ["Delete task 2: Walk dog? [y/N] "]


@pytest.mark.parametrize(
    ("reply", "deleted"),
    [
        ("y", True),
        ("Y", True),
        ("yes", True),
        ("YES", True),
        ("  yes  ", True),
        ("n", False),
        ("no", False),
        ("", False),
        ("maybe", False),
        ("yy", False),
    ],
    ids=["y", "Y", "yes", "YES", "padded-yes", "n", "no", "empty", "maybe", "yy"],
)
def test_only_a_yes_deletes_the_task(
    project: Path, monkeypatch: pytest.MonkeyPatch, reply: str, deleted: bool
):
    _save_three(project)
    _answer_with(monkeypatch, reply)

    exit_code = main(["delete", "2"])

    assert exit_code == 0
    assert [task.id for task in load(project)] == ([1, 3] if deleted else [1, 2, 3])


def test_a_control_character_in_the_name_is_shown_as_an_escape_on_one_line(
    project: Path, monkeypatch: pytest.MonkeyPatch
):
    save([_stored(1, "Buy\nmilk")], project)
    prompts = _answer_with(monkeypatch, "n")

    main(["delete", "1"])

    assert prompts == ["Delete task 1: Buy\\nmilk? [y/N] "]


def test_deleting_the_only_task_leaves_an_empty_list_that_list_reports(
    project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    save([_stored(1, "Buy milk")], project)
    _answer_with(monkeypatch, "y")

    assert main(["delete", "1"]) == 0
    assert _records(project) == []
    capsys.readouterr()

    assert main(["list"]) == 0
    assert "No current tasks in" in capsys.readouterr().out


def _never_asked(monkeypatch: pytest.MonkeyPatch) -> None:
    """Patch `input` so that any call fails the test."""

    def fail(prompt: str = "") -> str:
        # A plain `raise`, not `pytest.fail`: the CI type checker runs without pytest
        # installed, sees `pytest.fail` as `Any`, and then reports a missing return.
        # `main` catches only `ValueError` and `OSError`, so this reaches the test.
        raise AssertionError(f"input was called with {prompt!r}")

    monkeypatch.setattr("builtins.input", fail)


def test_delete_of_a_missing_id_exits_1_naming_it_and_never_asks(
    project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    _save_three(project)
    before = project.read_bytes()
    _never_asked(monkeypatch)

    exit_code = main(["delete", "99"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "no task with ID 99")
    assert project.read_bytes() == before


def test_delete_with_no_tasks_file_exits_1_and_creates_no_file(
    project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    _never_asked(monkeypatch)

    exit_code = main(["delete", "1"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "no task with ID 1")
    assert not project.exists()


@pytest.mark.parametrize(
    "id_text",
    [text for _, text in BAD_ID_CASES],
    ids=[name for name, _ in BAD_ID_CASES],
)
def test_delete_with_a_bad_id_exits_2_and_never_asks(
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    id_text: str,
):
    _save_three(project)
    before = project.read_bytes()
    _never_asked(monkeypatch)

    with pytest.raises(SystemExit) as exit_info:
        main(["delete", id_text])

    assert exit_info.value.code == 2
    assert "whole number" in capsys.readouterr().err.splitlines()[-1]
    assert project.read_bytes() == before


@pytest.mark.parametrize(
    "error",
    [
        EOFError(),
        KeyboardInterrupt(),
        # Standard input that is not UTF-8: `input` raises a ValueError, which
        # `main` would otherwise print as a codec message with no word on the task.
        UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid start byte"),
    ],
    ids=["end-of-input", "ctrl-c", "not-utf-8"],
)
def test_a_prompt_that_gets_no_answer_deletes_nothing_and_says_so_in_one_line(
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    error: BaseException,
):
    _save_three(project)
    before = project.read_bytes()

    def no_answer(prompt: str = "") -> str:
        raise error

    monkeypatch.setattr("builtins.input", no_answer)

    exit_code = main(["delete", "2"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "task 2 was not deleted")
    assert project.read_bytes() == before


class _Terminal(io.StringIO):
    """Standard input that claims to be a terminal, as it is for a person typing."""

    def isatty(self) -> bool:
        return True


@pytest.mark.parametrize(
    "error", [EOFError(), KeyboardInterrupt()], ids=["ctrl-d", "ctrl-c"]
)
def test_on_a_terminal_the_no_answer_error_starts_on_its_own_line(
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    error: BaseException,
):
    # The terminal echoes `^C` or `^D` after the prompt and leaves the cursor there,
    # so an error written at once would run on from the prompt (checked in a pty).
    _save_three(project)

    def no_answer(prompt: str = "") -> str:
        raise error

    monkeypatch.setattr("builtins.input", no_answer)
    monkeypatch.setattr(sys, "stdin", _Terminal())

    exit_code = main(["delete", "2"])

    assert exit_code == 1
    assert capsys.readouterr().err == (
        "\ntask-tracker: error: no answer to the prompt: task 2 was not deleted\n"
    )


@pytest.mark.parametrize("stream", ["stdin", "stdout", "stderr"])
def test_a_closed_standard_stream_deletes_nothing_without_asking(
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    stream: str,
):
    # With descriptor 0, 1 or 2 closed at start-up the matching `sys` stream is
    # `None`, and the real `input` would raise RuntimeError ("lost sys.stdin").
    _save_three(project)
    before = project.read_bytes()
    _never_asked(monkeypatch)
    errors_are_visible = stream != "stderr"
    monkeypatch.setattr(sys, stream, None)

    exit_code = main(["delete", "2"])

    assert exit_code == 1
    if errors_are_visible:
        _assert_one_line_error(capsys, "task 2 was not deleted")
    assert project.read_bytes() == before


def test_a_runtime_error_that_is_not_a_closed_stream_is_not_called_no_answer(
    project: Path, monkeypatch: pytest.MonkeyPatch
):
    # A bug inside `input` must stay visible as the bug it is, not become a polite
    # "no answer": only the three closed streams are known and handled.
    _save_three(project)

    def broken_input(prompt: str = "") -> str:
        raise RuntimeError("something else broke")

    monkeypatch.setattr("builtins.input", broken_input)

    with pytest.raises(RuntimeError, match="something else broke"):
        main(["delete", "2"])


def test_delete_with_standard_input_at_its_end_gives_one_error_line(tmp_path: Path):
    # A real process with standard input at `/dev/null`, as a script or cron runs it.
    save([Task(1, "Buy milk")], tmp_path / "tasks.json")
    before = (tmp_path / "tasks.json").read_bytes()

    with _run_in_a_new_process(tmp_path, ["delete", "1"], subprocess.DEVNULL) as child:
        child.wait(timeout=30)

    error = (tmp_path / _ERRORS_FILE).read_text(encoding="utf-8")
    assert child.returncode == 1
    expected = "task-tracker: error: no answer to the prompt: task 1 was not deleted\n"
    if sys.platform == "win32":
        # With every standard handle off a console, CPython's Windows input()
        # can route the prompt into the error stream. The product's own output
        # is still exactly one error line, and it ends the file.
        assert error.endswith(expected)
        assert error.count("task-tracker: error:") == 1
    else:
        assert error == expected
    assert (tmp_path / "tasks.json").read_bytes() == before


def test_a_task_added_while_the_prompt_is_open_survives_the_delete(
    project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    # Given another writer that adds task 4 while the prompt waits for a person
    _save_three(project)

    def another_writer_adds_task_4(_prompt: str = "") -> str:
        save([*load(project), _stored(4, "Read book")], project)
        return "y"

    monkeypatch.setattr("builtins.input", another_writer_adds_task_4)

    # When task 2 is deleted after the yes
    exit_code = main(["delete", "2"])

    # Then task 4 is kept and only task 2 is gone
    assert exit_code == 0
    assert capsys.readouterr().out == "Deleted task 2: Walk dog\n"
    assert [task.id for task in load(project)] == [1, 3, 4]


@pytest.mark.parametrize(
    "others_tasks",
    [
        [(1, "Buy milk"), (2, "Walk cat"), (3, "Pay rent")],
        [(1, "Buy milk"), (3, "Pay rent")],
    ],
    ids=["renamed", "removed"],
)
def test_a_task_changed_while_the_prompt_is_open_is_not_deleted(
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    others_tasks: list[tuple[int, str]],
):
    # Given another writer that renames or removes task 2 while the prompt is open
    _save_three(project)
    written: list[bytes] = []

    def another_writer_changes_task_2(_prompt: str = "") -> str:
        save([_stored(number, name) for number, name in others_tasks], project)
        written.append(project.read_bytes())
        return "y"

    monkeypatch.setattr("builtins.input", another_writer_changes_task_2)

    exit_code = main(["delete", "2"])

    # Then the delete refuses, says so in one line, and leaves that writer's file
    assert exit_code == 1
    _assert_one_line_error(
        capsys, "task 2 changed or was removed while the prompt was open"
    )
    assert project.read_bytes() == written[0]


def _make_corrupt(path: Path) -> None:
    path.write_text("not json", encoding="utf-8")


def _make_a_directory(path: Path) -> None:
    path.unlink()
    path.mkdir()


def _snapshot(path: Path) -> bytes | None:
    """The bytes of a list file, or None once it has become a directory."""
    return path.read_bytes() if path.is_file() else None


@pytest.mark.parametrize(
    "break_the_list",
    [_make_corrupt, _make_a_directory],
    ids=["corrupt", "directory"],
)
def test_a_list_that_cannot_be_read_after_the_answer_gives_one_error_line(
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    break_the_list: Callable[[Path], None],
):
    # Given another writer that breaks the list while the prompt is open
    _save_three(project)
    left: list[bytes | None] = []

    def another_writer_breaks_the_list(_prompt: str = "") -> str:
        break_the_list(project)
        left.append(_snapshot(project))
        return "y"

    monkeypatch.setattr("builtins.input", another_writer_breaks_the_list)

    exit_code = main(["delete", "2"])

    # Then the second read fails like any other: one line, and that file is left
    assert exit_code == 1
    _assert_one_line_error(capsys, "tasks.json")
    assert _snapshot(project) == left[0]


def test_a_save_that_fails_leaves_the_list_as_it_was_and_gives_one_error_line(
    project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    _save_three(project)
    before = project.read_bytes()
    _answer_with(monkeypatch, "y")

    def full_disk(_tasks: list[Task], _path: Path) -> None:
        raise OSError("disk full")

    monkeypatch.setattr("task_tracker.cli.save", full_disk)

    exit_code = main(["delete", "2"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "disk full")
    assert project.read_bytes() == before


@pytest.mark.parametrize(
    ("deleted", "expected_ids", "new_id"),
    [(3, [1, 2, 3], 3), (2, [1, 3, 4], 4)],
    ids=["highest-reused", "gap-not-reused"],
)
def test_add_after_a_delete_numbers_the_new_task_from_the_highest_remaining_id(
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
    deleted: int,
    expected_ids: list[int],
    new_id: int,
):
    # Deleting the highest ID frees it for reuse; deleting a middle one leaves a gap
    # that `add` does not fill (D5). Only the gap case tells "highest + 1" from a
    # count: after deleting 2, a count gives 3 and collides with the stored task 3.
    _save_three(project)
    _answer_with(monkeypatch, "y")
    main(["delete", str(deleted)])

    exit_code = main(["add", "New"])

    stored = load(project)
    assert exit_code == 0
    assert [task.id for task in stored] == expected_ids
    assert (stored[-1].id, stored[-1].name) == (new_id, "New")


def test_a_script_can_answer_the_prompt_on_standard_input(tmp_path: Path):
    # `echo y | task-tracker delete 1`: the prompt reads standard input, so a script
    # does not need a `--yes` flag to delete a task, only an answer to read.
    save([Task(1, "Buy milk"), Task(2, "Walk dog")], tmp_path / "tasks.json")
    read_end, write_end = os.pipe()

    with _run_in_a_new_process(
        tmp_path, ["delete", "1"], write_end, stdin=subprocess.PIPE
    ) as child:
        os.close(write_end)
        assert child.stdin is not None
        child.stdin.write("y\n")
        child.stdin.close()
        child.wait(timeout=30)

    # A pipe on Windows carries CRLF; the contract is the text lines, and the
    # platform's line endings are not part of it.
    output = os.read(read_end, 4096).decode("utf-8").replace("\r\n", "\n")
    os.close(read_end)
    assert child.returncode == 0
    assert output == "Delete task 1: Buy milk? [y/N] Deleted task 1: Buy milk\n"
    assert (tmp_path / _ERRORS_FILE).read_text(encoding="utf-8") == ""
    assert [task.id for task in load(tmp_path / "tasks.json")] == [2]


def test_delete_with_standard_output_closed_gives_one_error_line(tmp_path: Path):
    # With descriptor 1 closed, `sys.stdout` is None and `input` cannot prompt.
    save([Task(1, "Buy milk")], tmp_path / "tasks.json")
    before = (tmp_path / "tasks.json").read_bytes()

    with _run_in_a_new_process(
        tmp_path, ["delete", "1"], subprocess.DEVNULL, close_stdout=True
    ) as child:
        child.wait(timeout=30)

    error = (tmp_path / _ERRORS_FILE).read_text(encoding="utf-8")
    assert child.returncode == 1
    assert error.count("\n") == 1
    assert error.startswith("task-tracker: error: ")
    assert "Traceback" not in error
    assert (tmp_path / "tasks.json").read_bytes() == before
