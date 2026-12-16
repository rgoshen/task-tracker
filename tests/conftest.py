"""Fixtures shared by the command test modules.

Fixtures are discovered by pytest and injected by name, so no module imports this
file. The values and helpers the modules do import live in `helpers.py`, which
`[tool.pytest.ini_options] pythonpath` in `pyproject.toml` puts on `sys.path` in
every import mode.
"""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import os
from pathlib import Path

import pytest
from helpers import CLOCK


@pytest.fixture(name="project")
def _project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Run from an empty directory and return where its task list will live."""
    monkeypatch.chdir(tmp_path)
    return tmp_path / "tasks.json"


@pytest.fixture(name="home", autouse=True)
def _home(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> Path:
    """Point the home lookup at an empty directory outside the cwd; return it.

    Autouse, so no test in any module can reach the real home directory.
    `Path.home()` reads HOME first on POSIX (via `os.path.expanduser`);
    Windows reads USERPROFILE first, so the fixture sets both there. The gap
    M7 documented as uncovered on Windows is now covered on every platform
    the matrix runs.
    """
    home = tmp_path_factory.mktemp("home")
    monkeypatch.setenv("HOME", str(home))
    if os.name == "nt":
        monkeypatch.setenv("USERPROFILE", str(home))
    return home


@pytest.fixture(autouse=True)
def _plain_help(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep argparse from colouring its output, whatever the developer's shell sets.

    Python 3.14 colours `--help` when `FORCE_COLOR` or `PYTHON_COLORS` is set, even
    into a pipe, and the help tests look for a line that starts with an option name.
    `PYTHON_COLORS` is read before `NO_COLOR`, which is read before `FORCE_COLOR`.
    """
    monkeypatch.setenv("PYTHON_COLORS", "0")


@pytest.fixture
def fixed_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    # Two runs of `add` a moment apart must stamp the same time, or comparing
    # the tasks they store would fail on whichever second the clock ticked over.
    monkeypatch.setattr("task_tracker.domain.task._now", lambda: CLOCK)
