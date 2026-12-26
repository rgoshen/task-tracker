"""Merge Dependabot updates, bring `main` up to date, and release when needed.

Run by `.github/workflows/dependabot-sweep.yml`; the decisions are in
`dependabot_rules.py`. Each command reads the repository as it stands, so a run
that died is finished by the next one.

A GITHUB_TOKEN merge or push starts no other workflow, so whatever must follow a
merge happens here.
"""

import argparse
import json
import os
import re
import subprocess
import tomllib
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import dependabot_rules as rules

Run = Callable[[list[str]], str]

_SCRIPTS = Path(__file__).resolve().parent
_BOT = [
    "-c",
    "user.name=github-actions[bot]",
    "-c",
    "user.email=github-actions[bot]@users.noreply.github.com",
]
# The commit types that change the version, as scripts/bump-version.sh reads them.
_UNRELEASED = re.compile(
    r"^(\* |- )?((feat|fix)(\([a-z0-9_-]+\))?!?:|[a-z]+(\([a-z0-9_-]+\))?!:)"
    r"|BREAKING CHANGE:",
    re.MULTILINE,
)
_PR_FIELDS = (
    "author,baseRefName,headRefName,headRefOid,isCrossRepository,commits,"
    "reviews,statusCheckRollup"
)
# In the sweep's bump commit and pull requests, so it can tell its own leftovers
# from a release a maintainer is waiting on.
_MARKER = "Made by dependabot-sweep.yml."
_PR_BODY = f"Dependency updates, verified on this commit. {_MARKER}"
# Dependabot names the target branch in its branches, except for security
# updates, which ignore `target-branch`.
_VERSION_UPDATE = "dependabot/uv/develop/"


class Sweep:
    """One run over the repository in the current directory."""

    def __init__(self, run: Run, dry_run: bool = False) -> None:
        self.run = run
        self.dry_run = dry_run
        self.lines: list[str] = []
        self.merged = False

    def note(self, line: str) -> None:
        """Keep a line for the run summary."""
        self.lines.append(line)

    def write(self, args: list[str]) -> str:
        """Run a command that changes something, unless this is a dry run."""
        if self.dry_run:
            self.note(f"would run: {' '.join(args)}")
            return ""
        return self.run(args)

    def _fetch(self) -> None:
        self.run(["git", "fetch", "--quiet", "--prune", "--tags", "origin"])

    def _show(self, rev: str, path: str) -> str:
        return self.run(["git", "show", f"{rev}:{path}"])

    def _version(self, rev: str) -> str:
        return tomllib.loads(self._show(rev, "pyproject.toml"))["project"]["version"]

    def _hold(self, base: str, head: str) -> str | None:
        files = self.run(["git", "diff", "--name-only", base, head]).splitlines()
        return rules.update_hold(
            self._show(base, "uv.lock"),
            self._show(head, "uv.lock"),
            self._show(base, "pyproject.toml"),
            self._show(head, "pyproject.toml"),
            files,
        )

    def merge(self) -> str:
        """Retarget security updates, then merge what needs nobody.

        Returns the `develop` this left, or an empty string if it merged nothing.
        """
        self._fetch()
        self._sync_develop()
        # Merging under a release would leave `develop` unable to fast-forward to
        # the `main` it produces.
        waiting = self._release_in_progress()
        if waiting:
            self.note(f"not merging: {waiting}")
            return ""
        listed = self.run(
            ["gh", "pr", "list", "--state", "open", "--author", "app/dependabot",
             "--limit", "50", "--json", "number"]
        )  # fmt: skip
        for number in sorted(pr["number"] for pr in json.loads(listed)):
            try:
                self._consider(str(number))
            except (subprocess.CalledProcessError, tomllib.TOMLDecodeError) as error:
                reason = (getattr(error, "stderr", "") or str(error)).strip()
                self.note(f"#{number} held: {reason}")
        if not self.merged:
            return ""
        self._fetch()
        return self.run(["git", "rev-parse", "origin/develop"])

    def _maintainer_release(self) -> str:
        """The number of an open release or hotfix pull request not of our making."""
        listed = self.run(
            ["gh", "pr", "list", "--base", "main", "--state", "open", "--limit", "100",
             "--json", "number,headRefName,isCrossRepository,body"]
        )  # fmt: skip
        for pr in json.loads(listed):
            if (
                not pr["isCrossRepository"]
                and pr["headRefName"].startswith(("release/", "hotfix/"))
                and _MARKER not in pr["body"]
            ):
                return str(pr["number"])
        return ""

    def _release_in_progress(self) -> str:
        """Why `develop` and `main` must stay as they are, or an empty string."""
        if self._stranded_release() is not None:
            return "an earlier release is unfinished"
        number = self._maintainer_release()
        return f"release pull request #{number} is open" if number else ""

    def _count(self, commits: str) -> str:
        return self.run(["git", "rev-list", "--count", commits])

    def _sync_develop(self) -> None:
        """Fast-forward `develop` to `main` when nothing on it would be lost."""
        if self._count("origin/develop..origin/main") == "0":
            return
        if self._count("origin/main..origin/develop") != "0":
            return
        try:
            # Never forced: git refuses the push unless it fast-forwards.
            self.write(["git", "push", "origin", "origin/main:refs/heads/develop"])
        except subprocess.CalledProcessError as error:
            self.note(f"develop not brought up to main: {error.stderr or error}")
            return
        self.note("develop brought up to main")
        self._fetch()

    def _consider(self, number: str) -> None:
        data = json.loads(self.run(["gh", "pr", "view", number, "--json", _PR_FIELDS]))
        base_branch, head = data["baseRefName"], data["headRefOid"]
        if base_branch not in ("main", "develop"):
            self.note(f"#{number} held: targets {base_branch}")
            return
        base = self.run(["git", "merge-base", f"origin/{base_branch}", head])
        hold = self._hold(base, head)
        if base_branch == "main":
            # Security updates always open against the default branch.
            if hold:
                self.note(f"#{number} held: {hold}")
                return
            self.write(["gh", "pr", "edit", number, "--base", "develop"])
            self.note(f"#{number} retargeted to develop")
            # Judged again at once, so a security fix does not wait a day. A dry
            # run changed nothing, so there is nothing new to judge.
            if not self.dry_run:
                self._consider(number)
            return
        hold = rules.pull_request_hold(_pull_request(data)) or hold
        locks = self._show(base, "uv.lock"), self._show(head, "uv.lock")
        # A security fix is not made to wait for its own age.
        if not hold and data["headRefName"].startswith(_VERSION_UPDATE):
            hold = rules.young_hold(*locks, datetime.now(UTC))
        if hold:
            self.note(f"#{number} held: {hold}")
            return
        command = ["gh", "pr", "merge", number, "--merge",
                   "--match-head-commit", head]  # fmt: skip
        shipped = [
            f"{change.name} {change.old} to {change.new}"
            for change in rules.changes(*locks)
            if change.name in rules.SHIPPED
        ]
        if shipped:
            # bump-version.sh ignores chore(deps); this is what earns the release.
            command += ["--subject", f"fix(deps): update {', '.join(shipped)}"]
        self.write(command)
        self.merged = self.merged or not self.dry_run
        self.note(f"#{number} merged into develop")

    # One return per rule, tried in order; a result variable would hide that.
    def plan(self) -> tuple[str, str]:  # pylint: disable=too-many-return-statements
        """What `develop` and `main` need next: an action and its commit."""
        self._fetch()
        stranded = self._stranded_release()
        if stranded is not None:
            if stranded[0] == "formula":
                raise SystemExit(
                    f"the formula on main is still {stranded[1]}: open that release's "
                    "run and choose Re-run failed jobs"
                )
            return stranded
        waiting = self._maintainer_release()
        if waiting:
            return self._nothing(f"release pull request #{waiting} is open")
        if not self.run(["git", "diff", "--name-only",
                         "origin/main...origin/develop"]):  # fmt: skip
            return self._nothing("develop holds nothing that main lacks")
        if self._count("origin/develop..origin/main") != "0":
            return self._nothing(
                "main has commits develop lacks; merge main into develop"
            )
        authors = self.run(
            ["git", "log", "--no-merges", "--format=%an", "origin/main..origin/develop"]
        ).splitlines()
        if set(authors) - {rules.DEPENDABOT}:
            return self._nothing("develop holds work that is not Dependabot's")
        base = self.run(["git", "merge-base", "origin/main", "origin/develop"])
        hold = self._hold(base, "origin/develop")
        if hold:
            return self._nothing(f"develop {hold}")
        develop = self.run(["git", "rev-parse", "origin/develop"])
        last = self.run(["git", "describe", "--tags", "--abbrev=0", "origin/main"])
        found = rules.changes(
            self._show(last, "uv.lock"), self._show("origin/develop", "uv.lock")
        )
        if not rules.is_shipped(found):
            return "promote", develop
        subjects = self.run(
            ["git", "log", "--format=%s", f"{last}..origin/develop"]
        ).splitlines()
        if not any(subject.startswith("fix(deps): ") for subject in subjects):
            # A hand-merged major. Holding it would stop every later update too.
            self.note(
                "not releasing: a shipped dependency changed with no fix(deps) commit; "
                "it ships with your next release"
            )
            return "promote", develop
        if self._unreleased_work(last):
            # A release would ship it too, so that is the maintainer's to cut.
            self.note(f"not releasing: unreleased work since {last}; cut it yourself")
            return "promote", develop
        return "release", develop

    def _unreleased_work(self, last: str) -> bool:
        """Whether a release since `last` would ship more than dependencies."""
        log = self.run(
            ["git", "log", "--format=%x01%an%x00%s%x00%B", f"{last}..origin/develop"]
        )
        for entry in log.split("\x01")[1:]:
            author, subject, message = entry.split("\x00", 2)
            # The sweep's own merge of a shipped update carries fix(deps).
            if author == rules.DEPENDABOT or subject.startswith("fix(deps): "):
                continue
            if _UNRELEASED.search(message):
                return True
        return False

    def _nothing(self, reason: str) -> tuple[str, str]:
        self.note(f"not promoting: {reason}")
        return "none", ""

    def _stranded_release(self) -> tuple[str, str] | None:
        """How far the release of `main`'s version got, or None if it needs nothing.

        A release is merged, tagged, published, then written to the formula.
        """
        version = self._version("origin/main")
        tag = f"v{version}"
        # The maintainer's word that a release was pulled and must stay pulled.
        if self._tag_on_origin(f"withdrawn/{tag}"):
            return None
        if self._tag_on_origin(tag):
            released = self.run(
                ["gh", "release", "list", "--exclude-drafts", "--limit", "100",
                 "--json", "tagName"]
            )  # fmt: skip
            if tag not in {release["tagName"] for release in json.loads(released)}:
                return "publish", tag
            formula = self._formula_version()
            return ("formula", formula) if formula not in ("", version) else None
        subject = f"chore(release): v{version}"
        log = self.run(["git", "log", "--format=%H %s", "origin/main"])
        bump = next(
            (
                line.split(" ", 1)[0]
                for line in log.splitlines()
                if line.split(" ", 1)[1] == subject
            ),
            None,
        )
        if bump is None:
            return None
        # The commit that put the bump on main's own line: the oldest one there
        # that descends from it. --first-parent cannot be combined with
        # --ancestry-path, which would then miss a merge of a longer branch.
        main_line = self.run(
            ["git", "rev-list", "--first-parent", "--reverse", f"{bump}..origin/main"]
        ).splitlines()
        descendants = set(
            self.run(
                ["git", "rev-list", "--ancestry-path", f"{bump}..origin/main"]
            ).splitlines()
        )
        commit = next((c for c in main_line if c in descendants), bump)
        messages = self.run(["git", "log", "--format=%B", f"{bump}..{commit}"])
        if _UNRELEASED.search(messages):
            return self._nothing(
                f"v{version} is untagged and has changes after its cut; see the README"
            )
        return "tag", commit

    def _tag_on_origin(self, tag: str) -> str:
        return self.run(["git", "ls-remote", "--tags", "origin", f"refs/tags/{tag}"])

    def _formula_version(self) -> str:
        """The version the Homebrew formula on `main` installs, or an empty string."""
        path = "Formula/task-tracker.rb"
        if not self.run(["git", "ls-tree", "--name-only", "origin/main", path]):
            return ""
        found = re.search(
            r'^\s*version "([^"]+)"', self._show("origin/main", path), re.MULTILINE
        )
        return found.group(1) if found else ""

    def land(self, action: str, sha: str) -> str:
        """Carry out a plan. Returns the tag to release, or an empty string."""
        self._fetch()
        if action == "publish":
            # `sha` is the tag; the release workflow does the rest.
            return "" if self.dry_run else sha
        if action != "tag":
            develop = self.run(["git", "rev-parse", "origin/develop"])
            if develop != sha:
                raise SystemExit(f"develop moved past {sha}; the next run retries")
            # The checks ran on `develop`; anything newer on `main` is untested.
            if self._count("origin/develop..origin/main") != "0":
                raise SystemExit("main moved during the checks; the next run retries")
            waiting = self._maintainer_release()
            if waiting:
                raise SystemExit(f"release pull request #{waiting} was opened")
        if self.dry_run:
            self.note(f"would {action} {sha}")
            return ""
        if action == "tag":
            return self._tag(sha)
        if action == "release":
            return self._release(sha)
        self._publish("develop", sha, "chore(deps): update dependencies")
        self._fetch()
        self._sync_develop()
        self.note("promoted develop to main")
        return ""

    def _publish(self, branch: str, sha: str, title: str) -> str:
        """Merge `branch`, at `sha`, into main through a pull request."""
        listed = self.run(
            ["gh", "pr", "list", "--head", branch, "--base", "main", "--state", "open",
             "--json", "number,isCrossRepository"]
        )  # fmt: skip
        # `--head` matches the branch name in every fork too.
        number = next(
            (
                str(p["number"])
                for p in json.loads(listed)
                if not p["isCrossRepository"]
            ),
            "",
        )
        if not number:
            url = self.write(
                ["gh", "pr", "create", "--base", "main", "--head", branch,
                 "--title", title, "--body", _PR_BODY]
            )  # fmt: skip
            number = url.rsplit("/", 1)[-1]
        self.write(["gh", "pr", "merge", number, "--merge", "--match-head-commit", sha])
        return number

    def _release(self, sha: str) -> str:
        self.run(["git", "checkout", "--quiet", "--detach", sha])
        version = self.run([str(_SCRIPTS / "bump-version.sh")])
        if not version:
            raise SystemExit("bump-version.sh found nothing to release")
        branch = f"release/{version}"
        head = self._reusable_release_head(branch, sha)
        if not head:
            self.write(["git", "add", "pyproject.toml", "uv.lock", "CHANGELOG.md"])
            self.write(
                ["git", *_BOT, "commit", "--quiet", "-m",
                 f"chore(release): v{version}", "-m", _MARKER]
            )  # fmt: skip
            self.write(["git", "push", "origin", f"HEAD:refs/heads/{branch}"])
            head = self.run(["git", "rev-parse", "HEAD"])
        number = self._publish(branch, head, f"Release v{version}")
        merged = self.run(
            ["gh", "pr", "view", number, "--json", "mergeCommit",
             "--jq", ".mergeCommit.oid"]
        )  # fmt: skip
        self._fetch()
        return self._tag(merged)

    def _reusable_release_head(self, branch: str, sha: str) -> str:
        """The head of a release branch a failed run left, if it still applies."""
        listed = self.run(["git", "ls-remote", "origin", f"refs/heads/{branch}"])
        if not listed:
            return ""
        head = listed.split()[0]
        message = self.run(["git", "log", "-1", "--format=%B", head])
        subject = message.split("\n", 1)[0]
        parent = self.run(["git", "rev-parse", f"{head}^"])
        expected = f"chore(release): v{branch.removeprefix('release/')}"
        if subject != expected or _MARKER not in message:
            raise SystemExit(f"{branch} is not this sweep's; finish or delete it")
        if parent == sha:
            return head
        # Only a bot bump on an older develop: nothing on it is worth keeping.
        self.run(["git", "merge-base", "--is-ancestor", parent, sha])
        self.write(["git", "push", "origin", "--delete", branch])
        return ""

    def _tag(self, sha: str) -> str:
        tag = f"v{self._version(sha)}"
        self.write(["git", "tag", tag, sha])
        self.write(["git", "push", "origin", f"refs/tags/{tag}"])
        self.note(f"tagged {tag}")
        return tag


def _run_id(url: str) -> str:
    found = re.search(r"/actions/runs/(\d+)", url)
    return found.group(1) if found else ""


def _pull_request(data: dict) -> rules.PullRequest:
    return rules.PullRequest(
        author=data["author"]["login"],
        cross_repository=data["isCrossRepository"],
        commit_authors=[
            author["login"]
            for commit in data["commits"]
            for author in commit["authors"]
        ],
        reviews=[
            (review["author"]["login"], review["authorAssociation"], review["state"])
            for review in data["reviews"]
        ],
        checks=[
            (
                check.get("name") or check.get("context", ""),
                check.get("conclusion") or check.get("state", ""),
                # An unfinished re-run has no completion time, and must still
                # count as newer than the result it replaces.
                check.get("startedAt") or check.get("completedAt") or "",
                _run_id(check.get("detailsUrl", "")),
            )
            for check in data["statusCheckRollup"]
        ],
    )


def _run(args: list[str]) -> str:
    return subprocess.run(
        args, check=True, capture_output=True, text=True
    ).stdout.strip()


def _append(variable: str, lines: list[str]) -> None:
    path = os.environ.get(variable)
    if path and lines:
        with open(path, "a", encoding="utf-8") as file:
            file.write("".join(f"{line}\n" for line in lines))


def main() -> None:
    """Run one command from the workflow."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("merge", "plan", "land"))
    parser.add_argument("--action", choices=("promote", "release", "tag", "publish"))
    parser.add_argument("--sha")
    parser.add_argument("--dry-run", action="store_true")
    options = parser.parse_args()
    if options.command == "land" and not (options.action and options.sha):
        parser.error("land needs --action and --sha")
    driver = Sweep(_run, dry_run=options.dry_run)
    try:
        if options.command == "merge":
            _append("GITHUB_OUTPUT", [f"merged={driver.merge()}"])
        elif options.command == "plan":
            action, sha = driver.plan()
            _append("GITHUB_OUTPUT", [f"action={action}", f"sha={sha}"])
            driver.note(f"plan: {action} {sha}".rstrip())
        else:
            tag = driver.land(options.action, options.sha)
            _append("GITHUB_OUTPUT", [f"tag={tag}"])
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"{' '.join(error.cmd)} failed: {error.stderr}") from error
    finally:
        print("\n".join(driver.lines))
        _append("GITHUB_STEP_SUMMARY", [f"- {line}" for line in driver.lines])


if __name__ == "__main__":
    main()
