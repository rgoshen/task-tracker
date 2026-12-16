"""Tests for which list file a command works on."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import sys
from pathlib import Path

import pytest
from helpers import _set_home

from task_tracker.infrastructure.location import HomeDirectoryError, list_path


def test_neither_choice_gives_the_list_in_the_current_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.chdir(tmp_path)

    assert list_path(use_global=False, directory=None) == tmp_path / "tasks.json"


def test_global_gives_the_list_in_the_hidden_directory_of_the_home(home: Path):
    expected = home / ".task-tracker" / "tasks.json"

    assert list_path(use_global=True, directory=None) == expected


def test_a_directory_gives_the_list_inside_it(tmp_path: Path):
    chosen = tmp_path / "groceries"

    assert list_path(use_global=False, directory=chosen) == chosen / "tasks.json"


def test_a_relative_directory_is_joined_to_the_current_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.chdir(tmp_path)

    found = list_path(use_global=False, directory=Path("groceries"))

    assert found == tmp_path / "groceries" / "tasks.json"


def test_a_directory_that_starts_with_a_tilde_is_expanded(home: Path):
    found = list_path(use_global=False, directory=Path("~/groceries"))

    assert found == home / "groceries" / "tasks.json"


def test_the_global_list_together_with_a_directory_is_refused():
    # Both would name a list, and one of them would silently lose (the global list
    # won), so the caller finds out. The command line refuses it first, with exit 2.
    with pytest.raises(ValueError, match="together"):
        list_path(use_global=True, directory=Path("/groceries"))


@pytest.mark.skipif(
    sys.platform == "win32",
    reason=(
        "Windows expanduser leaves ~user untouched instead of raising "
        "RuntimeError; the no-home error path is POSIX expanduser semantics"
    ),
)
def test_a_home_directory_that_cannot_be_found_gives_the_reason_and_no_hint():
    # `~name` for a user who does not exist. What the user can do about it depends
    # on how the program was started, so the hint is the caller's to add.
    with pytest.raises(HomeDirectoryError) as caught:
        list_path(use_global=False, directory=Path("~no-such-user-m7/x"))

    assert str(caught.value) == (
        "cannot expand '~no-such-user-m7/x': no home directory found"
    )


def test_a_relative_home_directory_gives_the_reason_and_no_hint(
    monkeypatch: pytest.MonkeyPatch,
):
    _set_home(monkeypatch, "relative/home")

    with pytest.raises(HomeDirectoryError) as caught:
        list_path(use_global=True, directory=None)

    expected = (
        "cannot expand '~/.task-tracker/tasks.json': "
        "the home directory is not an absolute path"
    )
    if sys.platform == "win32":
        # The message quotes the path with repr(), and repr escapes the
        # Windows separators, so each separator appears doubled there.
        expected = expected.replace("/", "\\\\")
    assert str(caught.value) == expected
