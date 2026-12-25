"""Tests for the one-line error contract: corrupt files, hostile keys, closed
stderr, bad names, and a directory where the list belongs."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import json
import sys
from pathlib import Path

import pytest
from helpers import _assert_one_line_error

from task_tracker import main
from task_tracker.domain.task import Task
from task_tracker.infrastructure.storage import save


@pytest.mark.parametrize(
    "argv",
    [
        ["list"],
        ["list", "--all"],
        ["list", "--priority", "HIGH"],
        ["add", "Buy milk"],
        ["update", "1", "--name", "x"],
        ["done", "1"],
        ["delete", "1"],
        ["show", "1"],
    ],
    ids=[
        "list",
        "list-all",
        "list-filter",
        "add",
        "update",
        "done",
        "delete",
        "show",
    ],
)
@pytest.mark.parametrize(
    "text",
    ["not json", '[{"cls": 1}]', "[" * 200_000],
    ids=["not-json", "field-named-cls", "nested-too-deeply"],
)
def test_a_corrupt_list_file_gives_a_one_line_error_and_is_left_alone(
    project: Path, capsys: pytest.CaptureFixture[str], argv: list[str], text: str
):
    # The last two used to escape as a TypeError and a RecursionError.
    project.write_text(text, encoding="utf-8")

    exit_code = main(argv)

    assert exit_code == 1
    _assert_one_line_error(capsys, "tasks.json")
    assert project.read_text(encoding="utf-8") == text


def test_a_key_in_a_stored_record_cannot_drive_the_terminal_through_the_error(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    # "unknown field(s)" repeats the record's own keys. The file may be shared, so a
    # key with an escape sequence and a line break must not reach the terminal raw.
    save([Task(1, "x")], project)
    records = json.loads(project.read_text(encoding="utf-8"))
    records[0]["key\x1b[2J\nsecond line"] = 1
    project.write_text(json.dumps(records), encoding="utf-8")

    exit_code = main(["list"])

    assert exit_code == 1
    error = _assert_one_line_error(capsys, "unknown field")
    assert "\x1b" not in error
    assert "key\\x1b[2J\\nsecond line" in error


def test_an_error_has_nowhere_to_go_when_standard_error_is_closed(
    project: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    # `print(file=None)` writes to standard output, which would put an error into
    # the output that another program is reading.
    project.write_text("not json", encoding="utf-8")
    monkeypatch.setattr(sys, "stderr", None)

    exit_code = main(["list"])

    assert exit_code == 1
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize(
    ("name", "mention"),
    [("", "name must not be blank"), ("bad \udcff", "name must be valid UTF-8 text")],
    ids=["blank", "not-valid-utf-8"],
)
def test_add_with_a_name_that_cannot_be_kept_gives_a_one_line_error_and_writes_nothing(
    project: Path, capsys: pytest.CaptureFixture[str], name: str, mention: str
):
    # A byte that is not valid UTF-8 on the command line reaches Python as a lone
    # surrogate, and `save` writes UTF-8, so the name is refused before any file.
    exit_code = main(["add", name])

    assert exit_code == 1
    _assert_one_line_error(capsys, mention)
    assert not project.exists()


@pytest.mark.parametrize(
    "argv",
    [
        ["list"],
        ["list", "--priority", "HIGH"],
        ["update", "1", "--name", "x"],
        ["done", "1"],
        ["delete", "1"],
        ["show", "1"],
    ],
    ids=["list", "list-filter", "update", "done", "delete", "show"],
)
def test_a_directory_where_the_list_should_be_gives_a_one_line_error(
    project: Path, capsys: pytest.CaptureFixture[str], argv: list[str]
):
    project.mkdir()

    exit_code = main(argv)

    assert exit_code == 1
    _assert_one_line_error(capsys, "tasks.json")
