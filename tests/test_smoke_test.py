"""The smoke test must compare the reported version with the expected one
exactly, and refuse to run a task command until it does."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import stat
import subprocess
import sys
from pathlib import Path

import pytest

_SCRIPTS = Path(__file__).parent.parent / "scripts"
_SMOKE = _SCRIPTS / "smoke-test.sh"

# The windows-latest runner resolves a bare `bash` to a stub, not Git Bash: it
# exits 1 with a UTF-16 install message and runs nothing. The release pipeline
# exercises the script on Windows through Git Bash (`shell: bash`), and the
# text contract below pins it on every platform.
_NEEDS_BASH = pytest.mark.skipif(
    sys.platform == "win32",
    reason="the windows runner's bare bash is a stub, not Git Bash",
)


def _fake_cli(tmp_path: Path, log: Path) -> Path:
    """A CLI that reports version 9.9.8 and records every other call in `log`.

    The log is the proof that the version check runs first: a command the script
    ran after it would appear here, and the 99 exit would change the result.
    """
    cli = tmp_path / "task-tracker"
    cli.write_text(
        "#!/usr/bin/env bash\n"
        'if [[ "$1" == "--version" ]]; then\n'
        '\techo "task-tracker 9.9.8"\n'
        "\texit 0\n"
        "fi\n"
        f'echo "$@" >>"{log}"\n'
        "exit 99\n",
        encoding="utf-8",
    )
    cli.chmod(cli.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return cli


@_NEEDS_BASH
def test_a_version_mismatch_fails_before_any_task_command(tmp_path: Path):
    log = tmp_path / "calls.log"
    cli = _fake_cli(tmp_path, log)

    result = subprocess.run(
        ["bash", _SMOKE, str(cli), "9.9.9"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1
    # One diagnostic line naming the complete expected and actual outputs.
    lines = result.stderr.splitlines()
    assert len(lines) == 1
    assert "task-tracker 9.9.9" in lines[0]
    assert "task-tracker 9.9.8" in lines[0]
    # The check comes before --help, add, and every other command.
    assert not log.exists()


@_NEEDS_BASH
def test_a_missing_expected_version_is_a_usage_error(tmp_path: Path):
    cli = _fake_cli(tmp_path, tmp_path / "calls.log")

    result = subprocess.run(
        ["bash", _SMOKE, str(cli)],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "usage: smoke-test.sh COMMAND EXPECTED_VERSION" in result.stderr


def test_the_script_completes_a_second_task_with_done_and_keeps_update():
    # #59: the packaged-command coverage must prove `done` works in a real
    # executable, with the exact output it shares with `update`, and the
    # rename through `update` stays so the underlying path keeps its coverage.
    script = _SMOKE.read_text(encoding="utf-8")

    assert '"$cli" add "Finish report"' in script
    done_check = (
        '"$cli" done 2 | tr -d "\\r" | grep -qx "Updated task 2: Finish report"'
    )
    assert done_check in script
    assert '"$cli" list --all | grep -q "DONE"' in script
    assert '"$cli" update 1 -n "Buy oat milk"' in script
    # The Windows pipes of the release leg carry \r\n; the exact comparison
    # must not fail on them.
    assert 'actual=$("$cli" --version | tr -d "\\r")' in script


@_NEEDS_BASH
def test_a_carriage_return_in_the_version_output_still_matches(tmp_path: Path):
    # The same promise as the wiring above, exercised: a version line ending
    # in \r\n must still match the expected version exactly.
    cli = tmp_path / "task-tracker"
    cli.write_text(
        "#!/usr/bin/env bash\n"
        'if [[ "$1" == "--version" ]]; then\n'
        '\tprintf "task-tracker 9.9.9\\r\\n"\n'
        "\texit 0\n"
        "fi\n"
        "exit 99\n",
        encoding="utf-8",
    )
    cli.chmod(cli.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    result = subprocess.run(
        ["bash", _SMOKE, str(cli), "9.9.9"],
        capture_output=True,
        text=True,
        check=False,
    )

    # The version gate passed: the script moved on, and the fake rejected the
    # next command with its own 99 instead of the mismatch exit 1.
    assert result.returncode == 99
