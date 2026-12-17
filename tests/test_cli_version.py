"""Tests for the top-level version option: every form, its exact output, and the
promise that it needs no command and touches no files."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import os
import sys
import tomllib
from importlib.metadata import PackageNotFoundError
from pathlib import Path

import pytest
from helpers import (
    _ERRORS_FILE,
    _assert_one_line_error,
    _run_in_a_new_process,
    _stored,
)

from task_tracker import main
from task_tracker.infrastructure.storage import save

# The expected version comes from the one source, `pyproject.toml`, so the test
# never duplicates a version literal that could drift from it.
with (Path(__file__).parent.parent / "pyproject.toml").open("rb") as pyproject:
    DECLARED_VERSION: str = tomllib.load(pyproject)["project"]["version"]


@pytest.mark.parametrize("option", ["--version", "-V", "-v"])
def test_version_option_needs_no_command_and_touches_no_files(
    option: str, project: Path, capsys: pytest.CaptureFixture[str]
):
    with pytest.raises(SystemExit) as exit_info:
        main([option])

    captured = capsys.readouterr()
    assert exit_info.value.code == 0
    assert captured.out == f"task-tracker {DECLARED_VERSION}\n"
    assert captured.err == ""
    assert not project.exists()
    assert not project.with_name(".tasks.json.lock").exists()


def test_top_level_help_lists_every_version_form(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
):
    # A wide terminal, so argparse does not wrap the row being checked.
    monkeypatch.setenv("COLUMNS", "200")

    with pytest.raises(SystemExit) as exit_info:
        main(["--help"])

    # One option row must name all three forms and say what the option does.
    # `"-v"` alone is a substring of `"--version"`, so the row is checked with
    # that form removed (PR #63 review): a help that lost `-v` fails this
    # filter. The conditions stay one per line so ruff format and black agree.
    rows = [
        line
        for line in capsys.readouterr().out.splitlines()
        if "--version" in line
        and "-V" in line
        and "-v" in line.replace("--version", "")
    ]
    assert exit_info.value.code == 0
    assert len(rows) == 1
    assert "show the installed version" in rows[0]


def _no_metadata(name: str) -> str:
    raise PackageNotFoundError(name)


def _assert_one_version_error(
    exit_info: pytest.ExceptionInfo[SystemExit],
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The version command's failure shape: exit 1, nothing on standard output,
    and the one `task-tracker: error:` line the contract allows."""
    assert exit_info.value.code == 1
    _assert_one_line_error(capsys, "cannot read the installed version")


def test_missing_distribution_metadata_breaks_only_the_version_command(
    project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    # The frozen-build failure mode of #59, closed at the design level: a
    # distribution whose metadata is missing must not stop the commands that
    # never ask for the version, and the version command reports one error
    # line — the contract says never a traceback.
    monkeypatch.setattr("task_tracker.cli.distribution_version", _no_metadata)
    save([_stored(1, "Buy milk")], project)

    exit_code = main(["list"])

    assert exit_code == 0
    assert "Buy milk" in capsys.readouterr().out

    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])

    _assert_one_version_error(exit_info, capsys)


def test_a_version_that_reads_as_none_reports_like_missing_metadata(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    # A partly removed install leaves the dist-info without its METADATA, and
    # `version()` reads that as None (PR #63 review): the error line and exit
    # 1, never `task-tracker None` with exit 0.
    monkeypatch.setattr("task_tracker.cli.distribution_version", lambda name: None)

    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])

    _assert_one_version_error(exit_info, capsys)


@pytest.mark.skipif(
    sys.platform == "win32",
    reason=(
        "Windows maps a write to a dead pipe to an OSError the product "
        "reports; the quiet exit is POSIX SIGPIPE semantics (M3)"
    ),
)
def test_a_pipe_that_is_already_closed_ends_the_version_quietly(tmp_path: Path):
    # The version is one short line that sits in the buffer until the flush,
    # exactly like a short list (PR #63 review): a reader that has gone must
    # end it quietly with exit 1, never "Exception ignored" and exit 120.
    read_end, write_end = os.pipe()
    os.close(read_end)

    with _run_in_a_new_process(tmp_path, ["--version"], write_end) as child:
        os.close(write_end)
        child.wait(timeout=30)

    assert (tmp_path / _ERRORS_FILE).read_text(encoding="utf-8") == ""
    assert child.returncode == 1
