"""A bot commit must pass `Branch Naming` before it reaches a protected branch."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring,redefined-outer-name

import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).parent.parent / "scripts" / "push-checked.sh"

pytestmark = pytest.mark.skipif(
    sys.platform == "win32",
    reason="the windows runner's bare bash is a stub, not Git Bash",
)

# Records every call. `run list` prints a run ID unless the test hides the run,
# and `run watch` exits with the check's result.
_FAKE_GH = """#!/usr/bin/env bash
echo "$@" >>"$GH_LOG"
if [[ "$1 $2" == "run list" && "$RUN_LISTED" == "yes" ]]; then
\techo 4242
fi
if [[ "$1 $2" == "run watch" ]]; then
\texit "$CHECK_EXIT"
fi
"""


class _Scratch:
    """A clone one commit ahead of a bare `origin`, with `gh` faked on PATH."""

    def __init__(self, root: Path) -> None:
        self.origin = root / "origin.git"
        self.clone = root / "clone"
        self.log = root / "gh.log"
        self.log.touch()
        fake = root / "bin" / "gh"
        fake.parent.mkdir()
        fake.write_text(_FAKE_GH, encoding="utf-8")
        fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
        self.path = f"{fake.parent}{os.pathsep}{os.environ['PATH']}"

        self._git(root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        self._git(root, "clone", "-q", str(self.origin), str(self.clone))
        self.base = self._commit("base")
        self._git(self.clone, "push", "-q", "origin", "HEAD:main")
        self.head = self._commit("bot commit")

    def _git(self, cwd: Path, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
        ).stdout.strip()

    def _commit(self, message: str) -> str:
        identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
        self._git(
            self.clone, *identity, "commit", "-q", "--allow-empty", "-m", message
        )
        return self._git(self.clone, "rev-parse", "HEAD")

    def push(
        self, check_exit: int = 0, run_listed: bool = True
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ | {
            "PATH": self.path,
            "GH_LOG": str(self.log),
            "CHECK_EXIT": str(check_exit),
            "RUN_LISTED": "yes" if run_listed else "no",
            "PUSH_CHECKED_DELAY": "0",
            "GITHUB_RUN_ID": "7",
        }
        return subprocess.run(
            [str(_SCRIPT), "HEAD", "main"],
            cwd=self.clone,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def remote_sha(self, branch: str) -> str:
        return self._git(self.origin, "rev-parse", f"refs/heads/{branch}")

    def remote_branches(self) -> set[str]:
        names = self._git(
            self.origin, "for-each-ref", "--format=%(refname:short)", "refs/heads"
        )
        return set(names.split())


@pytest.fixture
def scratch(tmp_path: Path) -> _Scratch:
    return _Scratch(tmp_path)


def test_a_passing_check_moves_the_protected_branch(scratch):
    result = scratch.push()

    assert result.returncode == 0, result.stderr
    assert scratch.remote_sha("main") == scratch.head
    assert scratch.remote_branches() == {"main"}
    log = scratch.log.read_text(encoding="utf-8")
    assert f"workflow run branch-naming.yml --ref bugfix/bot-7-{scratch.head[:7]}" in log
    assert "run watch 4242 --exit-status" in log


def test_a_failing_check_leaves_the_protected_branch_unmoved(scratch):
    assert scratch.push(check_exit=1).returncode != 0
    assert scratch.remote_sha("main") == scratch.base
    assert scratch.remote_branches() == {"main"}


def test_a_run_that_never_appears_fails(scratch):
    result = scratch.push(run_listed=False)

    assert result.returncode != 0
    assert "no Branch Naming run" in result.stderr
    assert scratch.remote_sha("main") == scratch.base
    assert scratch.remote_branches() == {"main"}
