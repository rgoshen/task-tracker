"""Tests for what a task name can do to the terminal (review of PR #26)."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import io
import sys
from pathlib import Path

import pytest
from helpers import _table_rows

from task_tracker import main
from task_tracker.cli import _printable
from task_tracker.domain.task import Task
from task_tracker.infrastructure.storage import load, save

# --- review of PR #26: what a name can do to the terminal ---


@pytest.mark.parametrize(
    ("name", "shown"),
    [
        ("a\nb", "a\\nb"),
        ("evil\x1b[31mRED", "evil\\x1b[31mRED"),
        ("tab\there", "tab\\there"),
        ("del\x7fchar", "del\\x7fchar"),
        ("next\x85line", "next\\x85line"),
        ("split\u2028here", "split\\u2028here"),
        ("a\u202eb", "a\\u202eb"),
        ("a\u2066b", "a\\u2066b"),
        ("a\u200eb", "a\\u200eb"),
        ("a\u061cb", "a\\u061cb"),
    ],
    ids=[
        "newline",
        "escape-sequence",
        "tab",
        "delete",
        "c1-control",
        "line-separator",
        "right-to-left-override",
        "isolate",
        "left-to-right-mark",
        "arabic-letter-mark",
    ],
)
def test_control_characters_in_a_name_are_shown_as_escapes_on_one_line(
    project: Path, capsys: pytest.CaptureFixture[str], name: str, shown: str
):
    # A name can come from a shared file (README: lists may be shared or synced),
    # and a raw one could split a line or send an escape sequence to the terminal.
    save([Task(1, name)], project)

    main(["list"])
    listed = capsys.readouterr().out

    assert _table_rows(listed) == [["1", "TO_DO", "LOW", "-", "-", shown]]
    assert len(listed.splitlines()) == 5
    assert "\x1b" not in listed


def test_a_table_delimiter_in_a_name_is_escaped_inside_six_cells(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    save([Task(1, "a|b")], project)

    main(["list"])

    listed = capsys.readouterr().out
    assert _table_rows(listed) == [["1", "TO_DO", "LOW", "-", "-", r"a\x7cb"]]
    assert "a|b" not in listed


@pytest.mark.parametrize(
    "char",
    [
        "\x00",
        "\x1f",
        "\x7f",
        "\x80",
        "\x9f",
        "\u2028",
        "\u2029",
        "\u061c",
        "\u200e",
        "\u200f",
        "\u202a",
        "\u202e",
        "\u2066",
        "\u2069",
    ],
    ids=[
        "nul",
        "unit-separator",
        "delete",
        "first-c1",
        "last-c1",
        "line",
        "paragraph",
        "arabic-letter-mark",
        "left-to-right-mark",
        "right-to-left-mark",
        "first-embedding",
        "last-override",
        "first-isolate",
        "last-isolate",
    ],
)
def test_the_first_and_last_character_of_each_escaped_range_is_escaped(char: str):
    escape = char.encode("unicode_escape").decode("ascii")

    assert _printable(f"a{char}b", io.StringIO()) == f"a{escape}b"


@pytest.mark.parametrize(
    "char",
    [" ", "~", "\xa0", "\u2027", "\u202f", "\u061b", "\u061d", "\u200d", "\u2010"],
    ids=[
        "space",
        "tilde",
        "no-break-space",
        "hyphenation-point",
        "narrow-no-break",
        "arabic-semicolon",
        "arabic-end-of-text",
        "zero-width-joiner",
        "hyphen",
    ],
)
def test_the_character_next_to_an_escaped_range_is_left_alone(char: str):
    assert _printable(f"a{char}b", io.StringIO()) == f"a{char}b"


def test_add_shows_a_name_with_a_line_break_as_an_escape(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    main(["add", "a\nb"])

    assert capsys.readouterr().out == "Added task 1: a\\nb\n"
    assert load(project)[0].name == "a\nb"


@pytest.mark.parametrize(
    "name",
    ["Café ☕", "family 👨\u200d👩", "full\u3000width"],
    ids=["accent-and-symbol", "zero-width-joiner", "ideographic-space"],
)
def test_names_with_text_that_only_looks_unusual_are_shown_as_they_are(
    project: Path, capsys: pytest.CaptureFixture[str], name: str
):
    # Only what breaks a line or drives the terminal is escaped. A joiner inside
    # an emoji sequence and a wide space are text, and escaping them would damage
    # names that are written in other languages.
    save([Task(1, name)], project)

    main(["list"])

    listed = capsys.readouterr().out
    assert _table_rows(listed) == [["1", "TO_DO", "LOW", "-", "-", name]]


def test_text_that_standard_output_cannot_encode_is_shown_as_escapes(
    project: Path, monkeypatch: pytest.MonkeyPatch
):
    # PYTHONIOENCODING=ascii, or a legacy Windows code page: `print` would raise
    # UnicodeEncodeError partway through the listing.
    save([Task(1, "Zoë ☕")], project)
    buffer = io.BytesIO()
    stdout = io.TextIOWrapper(buffer, encoding="ascii")
    monkeypatch.setattr(sys, "stdout", stdout)

    exit_code = main(["list"])

    stdout.flush()
    listed = buffer.getvalue().decode("ascii")
    assert exit_code == 0
    assert _table_rows(listed) == [["1", "TO_DO", "LOW", "-", "-", r"Zo\xeb \u2615"]]


def test_show_text_that_standard_output_cannot_encode_is_shown_as_escapes(
    project: Path, monkeypatch: pytest.MonkeyPatch
):
    save([Task(1, "Zoë ☕", description="Café ☕")], project)
    buffer = io.BytesIO()
    stdout = io.TextIOWrapper(buffer, encoding="ascii")
    monkeypatch.setattr(sys, "stdout", stdout)

    exit_code = main(["show", "1"])

    stdout.flush()
    shown = buffer.getvalue().decode("ascii").splitlines()
    assert exit_code == 0
    # The word cut short by the escape is not a typo.
    assert shown[1:3] == [
        r"Name: Zo\xeb \u2615",
        r"Description: Caf\xe9 \u2615",  # codespell:ignore caf
    ]


def test_show_leaves_a_joiner_and_a_wide_space_in_a_description_as_they_are(
    project: Path, capsys: pytest.CaptureFixture[str]
):
    description = "family 👨\u200d👩 full\u3000width"
    save([Task(1, "x", description=description)], project)

    main(["show", "1"])

    assert capsys.readouterr().out.split("\n")[2] == f"Description: {description}"
