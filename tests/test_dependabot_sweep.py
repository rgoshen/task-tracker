"""The sweep against real git repositories, with only `gh` and two scripts faked."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring,redefined-outer-name

import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import dependabot_rules as rules
import dependabot_sweep as sweep
import pytest

pytestmark = pytest.mark.skipif(
    sys.platform == "win32", reason="the sweep runs only on the ubuntu runner"
)

_BOT = "dependabot[bot]"


def _lock(packages: dict[str, str], young: tuple[str, ...] = ()) -> str:
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    return "".join(
        f'[[package]]\nname = "{name}"\nversion = "{version}"\n'
        f'sdist = {{ upload-time = "{now if name in young else "2000-01-01T00:00:00Z"}" }}\n'
        for name, version in packages.items()
    )


# A fake repository and fake GitHub: each attribute is state a test sets or reads.
class _World:  # pylint: disable=too-many-instance-attributes
    """A clone of a bare `origin` with `main`, `develop` and release v0.1.0."""

    def __init__(self, root: Path) -> None:
        self.origin = root / "origin.git"
        self.clone = root / "clone"
        self.packages = {"ruff": "1.0.0", "pyinstaller": "6.0.0"}
        self.pull_requests: dict[int, dict] = {}
        self.calls: list[list[str]] = []
        self.refused: set[int] = set()
        self.head_prs: list[dict] = []
        self.release_prs: list[dict] = []
        self.released = ["v0.1.0"]
        self.drafts: list[str] = []
        self.git("init", "-q", "--bare", "-b", "main", str(self.origin), cwd=root)
        self.git("clone", "-q", str(self.origin), str(self.clone), cwd=root)
        (self.clone / "pyproject.toml").write_text(
            '[project]\nname = "x"\nversion = "0.1.0"\n', encoding="utf-8"
        )
        self.git("add", "pyproject.toml")
        self.commit("chore: init", "Human", lock=self.packages)
        self.git("tag", "v0.1.0")
        self.git("push", "-q", "origin", "HEAD:main", "HEAD:develop", "v0.1.0")
        self.git("checkout", "-q", "-B", "develop")

    def git(self, *args: str, cwd: Path | None = None) -> str:
        return subprocess.run(
            ["git", "-c", "user.name=T", "-c", "user.email=t@example.com", *args],
            cwd=cwd or self.clone,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    def commit(self, message: str, author: str, lock: dict[str, str] | None = None,
               path: str = "uv.lock") -> str:  # fmt: skip
        content = _lock(lock) if lock is not None else message
        (self.clone / path).write_text(content, encoding="utf-8")
        self.git("add", path)
        self.git("commit", "-q", "-m", message, f"--author={author} <a@example.com>")
        return self.git("rev-parse", "HEAD")

    def develop_update(self, subject: str, author: str = _BOT, **versions: str):
        """A dependency commit already on `develop`."""
        self.packages |= versions
        self.commit(subject, author, lock=self.packages)
        self.git("push", "-q", "origin", "develop")

    def open_pull_request(
        self, number: int, base: str = "develop", young: tuple[str, ...] = (),
        **versions: str,
    ):  # fmt: skip
        self.git("checkout", "-q", "-B", f"pr-{number}", f"origin/{base}")
        lock = _lock(self.packages | versions, young)
        (self.clone / "uv.lock").write_text(lock, encoding="utf-8")
        self.git("add", "uv.lock")
        self.git("commit", "-q", "-m", "chore(deps): bump", f"--author={_BOT} <a@b.c>")
        head = self.git("rev-parse", "HEAD")
        self.git("push", "-q", "origin", f"pr-{number}")
        self.git("checkout", "-q", "develop")
        self.pull_requests[number] = {
            "number": number,
            "author": {"login": "app/dependabot"},
            "baseRefName": base,
            # Dependabot names the target branch unless it is the default one.
            "headRefName": (
                f"dependabot/uv/develop/pr-{number}"
                if base == "develop"
                else f"dependabot/uv/pr-{number}"
            ),
            "reviews": [],
            "headRefOid": head,
            "isCrossRepository": False,
            "commits": [{"authors": [{"login": _BOT}]}],
            "statusCheckRollup": [
                {"name": name, "conclusion": "SUCCESS", "completedAt": "2026-01-01"}
                for name in rules.EXPECTED_CHECKS
            ],
        }
        return head

    def run(self, args: list[str]) -> str:
        self.calls.append(args)
        if args[0] == "git":
            return self.git(*args[1:])
        if args[0].endswith("bump-version.sh"):
            project = self.clone / "pyproject.toml"
            project.write_text(
                project.read_text(encoding="utf-8").replace("0.1.0", "0.1.1"),
                encoding="utf-8",
            )
            (self.clone / "CHANGELOG.md").write_text("## [0.1.1]\n", encoding="utf-8")
            return "0.1.1"
        return self._gh(args[1:])

    # A fake with one answer per command.
    def _gh(self, args: list[str]) -> str:  # pylint: disable=too-many-return-statements
        if args[:2] == ["pr", "list"] and "--head" in args:
            return json.dumps(self.head_prs)
        if args[:2] == ["pr", "list"] and "--author" in args:
            return json.dumps([{"number": n} for n in self.pull_requests])
        if args[:2] == ["pr", "list"]:
            return json.dumps(self.release_prs)
        if args[:2] == ["pr", "view"] and "mergeCommit" in args:
            return self.git("rev-parse", "refs/heads/main", cwd=self.origin)
        if args[:2] == ["pr", "view"]:
            return json.dumps(self.pull_requests[int(args[2])])
        if args[:2] == ["pr", "merge"] and int(args[2]) in self.refused:
            raise subprocess.CalledProcessError(1, args, stderr="not mergeable")
        if args[:3] == ["pr", "merge", "99"]:
            self._merge_into_main(args[args.index("--match-head-commit") + 1])
        if args[:2] == ["pr", "edit"]:
            self.pull_requests[int(args[2])]["baseRefName"] = args[4]
        if args[:2] == ["release", "list"]:
            drafts = [] if "--exclude-drafts" in args else self.drafts
            return json.dumps([{"tagName": tag} for tag in self.released + drafts])
        if args[:2] == ["pr", "create"]:
            return "https://github.com/o/r/pull/99"
        return ""

    def _merge_into_main(self, head: str) -> None:
        """What GitHub does with the pull request, away from the sweep's clone."""
        server = self.clone.parent / f"server-{len(self.calls)}"
        self.git("clone", "-q", str(self.origin), str(server))
        self.git("merge", "-q", "--no-ff", "-m", "Merge", head, cwd=server)
        self.git("push", "-q", "origin", "main", cwd=server)

    def ran(self, *words: str) -> list[list[str]]:
        return [call for call in self.calls if set(words) <= set(call)]

    def writes(self) -> list[list[str]]:
        verbs = {"merge", "edit", "push", "create", "tag", "commit"}
        return [
            call
            for call in self.calls
            if call[0].endswith(".sh") or (len(call) > 1 and call[1] in verbs)
            or (len(call) > 2 and call[2] in verbs)
        ]  # fmt: skip

    def sweep(self, dry_run: bool = False) -> sweep.Sweep:
        return sweep.Sweep(self.run, dry_run=dry_run)


@pytest.fixture
def world(tmp_path: Path) -> _World:
    return _World(tmp_path)


def test_merge_pins_the_checked_head(world):
    head = world.open_pull_request(5, ruff="1.0.1")

    world.sweep().merge()

    assert world.ran("merge", "5", "--merge", "--match-head-commit", head)
    assert not world.ran("--subject")


def test_a_shipped_update_merges_as_a_fix(world):
    world.open_pull_request(5, pyinstaller="6.1.0")

    world.sweep().merge()

    subject = world.ran("merge", "--subject")[0]
    assert subject[subject.index("--subject") + 1] == (
        "fix(deps): update pyinstaller 6.0.0 to 6.1.0"
    )


def test_a_major_update_is_not_merged(world):
    world.open_pull_request(5, ruff="2.0.0")
    summary = world.sweep()

    summary.merge()

    assert not world.ran("merge")
    assert any("major" in line for line in summary.lines)


def test_a_refused_merge_is_reported_and_the_rest_continue(world):
    world.open_pull_request(5, ruff="1.0.1")
    world.open_pull_request(6, ruff="1.0.2")
    world.refused.add(5)
    driver = world.sweep()

    driver.merge()

    assert world.ran("merge", "6")
    assert any("#5" in line and "not mergeable" in line for line in driver.lines)


def test_a_security_update_against_main_is_retargeted(world):
    world.open_pull_request(5, base="main", ruff="1.0.1")
    world.open_pull_request(6, base="main", ruff="2.0.0")

    world.sweep().merge()

    assert world.ran("edit", "5", "--base", "develop")
    assert world.ran("gh", "merge", "5")
    assert not world.ran("edit", "6")
    assert not world.ran("gh", "merge", "6")


def test_nothing_new_on_develop_does_nothing(world):
    assert world.sweep().plan() == ("none", "")


def test_a_tooling_change_promotes(world):
    world.develop_update("chore(deps): bump ruff", ruff="1.0.1")

    assert world.sweep().plan() == ("promote", world.git("rev-parse", "develop"))


def test_a_feature_commit_on_develop_blocks_promotion(world):
    world.develop_update("chore(deps): bump ruff", ruff="1.0.1")
    world.commit("feat(cli): more", "Human", path="notes.txt")
    world.git("push", "-q", "origin", "develop")

    assert world.sweep().plan()[0] == "none"


def test_a_hand_merged_major_blocks_promotion(world):
    world.develop_update("chore(deps): bump ruff", ruff="2.0.0")

    assert world.sweep().plan()[0] == "none"


def test_a_shipped_change_with_a_fix_commit_releases(world):
    world.develop_update("fix(deps): update pyinstaller", pyinstaller="6.1.0")

    assert world.sweep().plan()[0] == "release"


def test_a_shipped_change_without_a_fix_commit_promotes_without_a_release(world):
    # Holding it would stop every later update from reaching `main`.
    world.develop_update("chore(deps): bump pyinstaller", pyinstaller="6.1.0")
    driver = world.sweep()

    assert driver.plan()[0] == "promote"
    assert any("fix(deps)" in line for line in driver.lines)


def _merge_release_into_main(world: _World, *after_bump: str) -> str:
    """`main` as it stands when a run died between the merge and the tag."""
    world.git("checkout", "-q", "-B", "release/0.1.1", "origin/develop")
    project = world.clone / "pyproject.toml"
    project.write_text(
        project.read_text(encoding="utf-8").replace("0.1.0", "0.1.1"), encoding="utf-8"
    )
    world.git("add", "pyproject.toml")
    world.git("commit", "-q", "-m", "chore(release): v0.1.1")
    for message in after_bump:
        world.commit(message, "Human", path="notes.txt")
    world.git("checkout", "-q", "-B", "main", "origin/main")
    world.git("merge", "-q", "--no-ff", "-m", "Merge release", "release/0.1.1")
    world.git("push", "-q", "origin", "main")
    world.git("checkout", "-q", "develop")
    return world.git("rev-parse", "main")


def test_an_untagged_release_commit_on_main_is_tagged(world):
    merged = _merge_release_into_main(world)

    assert world.sweep().plan() == ("tag", merged)


def test_an_untagged_release_with_later_fixes_is_left_alone(world):
    # version-bump.yml refuses this release; the sweep must not overrule it.
    _merge_release_into_main(world, "fix(cli): after the cut")

    assert world.sweep().plan()[0] == "none"


def test_land_refuses_when_develop_moved(world):
    world.develop_update("chore(deps): bump ruff", ruff="1.0.1")
    stale = world.git("rev-parse", "origin/main")

    with pytest.raises(SystemExit):
        world.sweep().land("promote", stale)

    assert not world.writes()


def test_land_promotes_through_a_pull_request(world):
    world.develop_update("chore(deps): bump ruff", ruff="1.0.1")
    head = world.git("rev-parse", "develop")

    assert world.sweep().land("promote", head) == ""

    assert world.ran("merge", "99", "--match-head-commit", head)
    assert world.ran("git", "push", "origin", "origin/main:refs/heads/develop")


def test_land_releases_and_tags(world):
    world.develop_update("fix(deps): update pyinstaller", pyinstaller="6.1.0")
    head = world.git("rev-parse", "develop")

    assert world.sweep().land("release", head) == "v0.1.1"

    assert world.git("ls-remote", "origin", "refs/heads/release/0.1.1")
    assert world.git("ls-remote", "--tags", "origin", "v0.1.1")


def _leave_a_release_branch(world: _World) -> str:
    """A release run whose pull request GitHub refused to merge."""
    world.develop_update("fix(deps): update pyinstaller", pyinstaller="6.1.0")
    head = world.git("rev-parse", "develop")
    world.refused.add(99)
    with pytest.raises(subprocess.CalledProcessError):
        world.sweep().land("release", head)
    world.refused.clear()
    world.git("checkout", "-q", "develop")
    world.calls.clear()
    return head


def test_land_reuses_an_existing_release_branch_and_pull_request(world):
    head = _leave_a_release_branch(world)
    world.head_prs = [{"number": 99, "isCrossRepository": False}]

    assert world.sweep().land("release", head) == "v0.1.1"

    assert not world.ran("git", "push", "origin", "HEAD:refs/heads/release/0.1.1")
    assert not world.ran("pr", "create")


def test_land_replaces_a_stale_release_branch(world):
    _leave_a_release_branch(world)
    world.develop_update("chore(deps): bump ruff", ruff="1.0.1")
    head = world.git("rev-parse", "develop")

    assert world.sweep().land("release", head) == "v0.1.1"

    assert world.git("rev-parse", "origin/release/0.1.1^") == head


def test_land_tags_a_stranded_release(world):
    merged = _merge_release_into_main(world)

    assert world.sweep().land("tag", merged) == "v0.1.1"
    assert world.git("ls-remote", "--tags", "origin", "v0.1.1")


def _commit_on_main(world: _World, message: str) -> None:
    """A commit that reaches `main` through a merge and never reaches `develop`."""
    world.git("checkout", "-q", "-B", "side", "origin/main")
    world.commit(message, "Human", path="main-only.txt")
    world.git("checkout", "-q", "-B", "main", "origin/main")
    world.git("merge", "-q", "--no-ff", "-m", "Merge side", "side")
    world.git("push", "-q", "origin", "main")
    world.git("checkout", "-q", "develop")


def _merge_fix_into_develop(world: _World) -> None:
    """What the sweep's own merge of a shipped update leaves on `develop`."""
    world.git("checkout", "-q", "-B", "update", "develop")
    world.commit(
        "chore(deps): bump pyinstaller",
        _BOT,
        lock=world.packages | {"pyinstaller": "6.1.0"},
    )
    world.git("checkout", "-q", "develop")
    world.git("merge", "-q", "--no-ff", "-m", "fix(deps): update pyinstaller", "update")
    world.git("push", "-q", "origin", "develop")


def test_the_sweeps_own_merge_commit_releases(world):
    _merge_fix_into_develop(world)

    assert world.sweep().plan()[0] == "release"


def test_unreleased_features_already_on_main_stop_a_release(world):
    # A release would ship them; only the maintainer may decide that.
    world.commit("feat(cli): more", "Human", path="notes.txt")
    world.git("push", "-q", "origin", "develop", "develop:main")
    world.develop_update("fix(deps): update pyinstaller", pyinstaller="6.1.0")
    driver = world.sweep()

    assert driver.plan()[0] == "promote"
    assert any("unreleased" in line for line in driver.lines)


def test_merge_brings_develop_up_to_main(world):
    _commit_on_main(world, "docs: note")

    world.sweep().merge()

    assert world.ran("git", "push", "origin", "origin/main:refs/heads/develop")


def test_nothing_is_landed_while_develop_lacks_commits_on_main(world):
    _commit_on_main(world, "docs: note")
    world.develop_update("fix(deps): update pyinstaller", pyinstaller="6.1.0")
    driver = world.sweep()

    assert driver.plan()[0] == "none"
    assert any("main has commits" in line for line in driver.lines)


def test_a_stranded_release_after_a_sync_merge_tags_the_release_merge(world):
    world.develop_update("fix(deps): update pyinstaller", pyinstaller="6.1.0")
    _commit_on_main(world, "docs: note")
    merged = _merge_release_into_main(world)

    assert world.sweep().plan() == ("tag", merged)


def test_a_tag_without_a_release_is_published(world):
    world.released = []
    driver = world.sweep()

    assert driver.plan() == ("publish", "v0.1.0")
    world.calls.clear()
    assert driver.land("publish", "v0.1.0") == "v0.1.0"
    assert not world.writes()


def test_land_leaves_a_release_branch_it_did_not_cut(world):
    world.develop_update("fix(deps): update pyinstaller", pyinstaller="6.1.0")
    head = world.git("rev-parse", "develop")
    world.git("checkout", "-q", "-B", "release/0.1.1", "develop")
    world.commit("chore(release): v0.1.1", "Human", path="CHANGELOG.md")
    world.git("push", "-q", "origin", "release/0.1.1")
    world.git("checkout", "-q", "develop")

    with pytest.raises(SystemExit):
        world.sweep().land("release", head)

    assert not world.ran("push", "--delete")
    assert not world.ran("gh", "merge")


def test_a_red_run_from_another_trigger_holds_the_merge(world):
    world.open_pull_request(5, ruff="1.0.1")
    rollup = world.pull_requests[5]["statusCheckRollup"]
    for check in rollup:
        check["detailsUrl"] = "https://github.com/o/r/actions/runs/2/job/1"
    rollup.append(
        {
            "name": "Lint",
            "conclusion": "FAILURE",
            "startedAt": "2025-12-31",
            "detailsUrl": "https://github.com/o/r/actions/runs/1/job/2",
        }
    )

    world.sweep().merge()

    assert not world.ran("merge", "5")


@pytest.mark.parametrize("action", ["merge", "promote", "release"])
def test_dry_run_writes_nothing(world, action):
    world.open_pull_request(5, ruff="1.0.1")
    world.open_pull_request(6, base="main", ruff="1.0.2")
    world.develop_update("fix(deps): update pyinstaller", pyinstaller="6.1.0")
    head = world.git("rev-parse", "develop")
    world.calls.clear()
    driver = world.sweep(dry_run=True)

    if action == "merge":
        driver.merge()
    else:
        driver.land(action, head)

    assert not world.writes()


def _release_pr(number: int, head: str, body: str = "", fork: bool = False) -> dict:
    return {
        "number": number,
        "headRefName": head,
        "body": body,
        "isCrossRepository": fork,
    }


def test_requested_changes_stop_an_update(world):
    world.open_pull_request(5, ruff="1.0.1")
    world.pull_requests[5]["reviews"] = [
        {
            "author": {"login": "owner"},
            "authorAssociation": "OWNER",
            "state": "CHANGES_REQUESTED",
        }
    ]

    world.sweep().merge()

    assert not world.ran("merge", "5")


def test_an_unreadable_lock_holds_only_its_own_pull_request(world):
    world.open_pull_request(5, ruff="1.0.1")
    world.git("checkout", "-q", "pr-5")
    world.commit("<<<<<<< conflict", _BOT)
    world.pull_requests[5]["headRefOid"] = world.git("rev-parse", "HEAD")
    world.git("push", "-q", "origin", "pr-5")
    world.git("checkout", "-q", "develop")
    world.open_pull_request(6, ruff="1.0.2")
    driver = world.sweep()

    driver.merge()

    assert world.ran("merge", "6")
    assert not world.ran("merge", "5")
    assert any("#5 held" in line for line in driver.lines)


def test_a_young_version_update_waits(world):
    world.open_pull_request(5, young=("ruff",), ruff="1.0.1")
    driver = world.sweep()

    driver.merge()

    assert not world.ran("merge", "5")
    assert any("7 days" in line for line in driver.lines)


def test_a_young_security_update_does_not_wait(world):
    world.open_pull_request(5, base="main", young=("ruff",), ruff="1.0.1")

    world.sweep().merge()

    assert world.ran("gh", "merge", "5")


def test_merge_reports_the_develop_it_changed(world):
    assert world.sweep().merge() == ""

    world.open_pull_request(5, ruff="1.0.1")

    assert world.sweep().merge() == world.git("rev-parse", "origin/develop")


def test_nothing_lands_when_main_moved_during_the_checks(world):
    world.develop_update("chore(deps): bump ruff", ruff="1.0.1")
    head = world.git("rev-parse", "develop")
    _commit_on_main(world, "fix(cli): while the checks ran")

    with pytest.raises(SystemExit):
        world.sweep().land("promote", head)

    assert not world.writes()


def test_a_fork_cannot_stand_in_for_the_sweeps_pull_request(world):
    world.develop_update("chore(deps): bump ruff", ruff="1.0.1")
    head = world.git("rev-parse", "develop")
    world.head_prs = [{"number": 7, "isCrossRepository": True}]

    world.sweep().land("promote", head)

    assert not world.ran("merge", "7")
    assert world.ran("merge", "99", "--match-head-commit", head)


@pytest.mark.parametrize("head", ["release/0.2.0", "hotfix/urgent"])
def test_an_open_release_pull_request_stops_everything(world, head):
    world.develop_update("chore(deps): bump ruff", ruff="1.0.1")
    tip = world.git("rev-parse", "develop")
    world.open_pull_request(5, ruff="1.0.2")
    world.release_prs = [_release_pr(70, head)]
    driver = world.sweep()

    driver.merge()

    assert not world.ran("merge", "5")
    assert driver.plan()[0] == "none"
    with pytest.raises(SystemExit):
        driver.land("promote", tip)


@pytest.mark.parametrize(
    "other",
    [
        _release_pr(70, "release/0.2.0", "Made by dependabot-sweep.yml."),
        _release_pr(70, "release/0.2.0", fork=True),
        _release_pr(70, "develop"),
    ],
    ids=["its own leftover", "a fork", "not a release"],
)
def test_other_pull_requests_into_main_do_not_stop_it(world, other):
    world.develop_update("chore(deps): bump ruff", ruff="1.0.1")
    world.release_prs = [other]

    assert world.sweep().plan()[0] == "promote"


def test_nothing_merges_while_a_release_is_unpublished(world):
    world.open_pull_request(5, ruff="1.0.1")
    world.released = []

    world.sweep().merge()

    assert not world.ran("merge", "5")


def test_a_draft_is_not_a_release(world):
    world.released, world.drafts = [], ["v0.1.0"]

    assert world.sweep().plan() == ("publish", "v0.1.0")


def test_a_withdrawn_release_is_not_published_again(world):
    world.released = []
    world.git("push", "-q", "origin", "v0.1.0:refs/tags/withdrawn/v0.1.0")

    assert world.sweep().plan()[0] == "none"


def test_a_withdrawn_release_is_not_tagged_again(world):
    _merge_release_into_main(world)
    world.git("push", "-q", "origin", "main:refs/tags/withdrawn/v0.1.1")

    assert world.sweep().plan()[0] != "tag"


def test_a_formula_left_behind_fails_the_run(world):
    (world.clone / "Formula").mkdir()
    (world.clone / "Formula" / "task-tracker.rb").write_text(
        '  version "0.0.9"\n', encoding="utf-8"
    )
    world.git("add", "Formula")
    world.git("commit", "-q", "-m", "chore(brew): old")
    world.git("push", "-q", "origin", "develop", "develop:main")
    world.open_pull_request(5, ruff="1.0.1")

    world.sweep().merge()

    assert not world.ran("merge", "5")
    with pytest.raises(SystemExit, match="Re-run failed jobs"):
        world.sweep().plan()
