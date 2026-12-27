"""The release workflows must be able to call one another."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import re
from pathlib import Path

import dependabot_rules as rules
import pytest

_WORKFLOWS = Path(__file__).parent.parent / ".github" / "workflows"


def test_a_reusable_workflow_does_not_group_by_the_callers_name():
    # Inside a called workflow `github.workflow` is the caller's name. A group
    # built from it can equal the caller's own group, and GitHub then cancels
    # the call as a deadlock: v0.3.0 was tagged and got no release.
    reusable = [
        text
        for path in _WORKFLOWS.glob("*.yml")
        if "workflow_call:" in (text := path.read_text(encoding="utf-8"))
    ]
    groups = [
        group
        for text in reusable
        for group in re.findall(r"^\s*group:(.*)$", text, re.MULTILINE)
    ]

    assert groups
    assert not [group for group in groups if "github.workflow" in group]


def test_the_release_is_published_without_a_manual_step():
    # Owner decision 2026-12-16, replacing M11's draft gate: merging the release
    # pull request is the approval. A draft is invisible to the public, so it
    # leaves them only the source archives until someone clicks.
    release = (_WORKFLOWS / "release.yml").read_text(encoding="utf-8")

    assert "gh release create" in release
    assert "--draft" not in release


def test_the_release_smoke_step_checks_the_gate_version():
    # A smoke test that only has to succeed does not prove the artifact is the
    # release version (#59): the step must receive the gate's version and pass
    # it to the script as the expected one. A tag cut before the check has the
    # one-argument script, which refuses it (PR #63 review): the step asks the
    # script's own usage which interface it speaks. GitHub runs these steps
    # with `bash -eo pipefail`, so the probe's usage-error exit would poison
    # the pipeline — its output is captured before the grep (the first v0.5.0
    # release run failed on all four platforms without the capture).
    release = (_WORKFLOWS / "release.yml").read_text(encoding="utf-8")
    step = release.split("- name: Smoke-test the built CLI")[1].split(
        "\n      - name:"
    )[0]

    assert "VERSION: ${{ needs.gate.outputs.version }}" in step
    assert "usage=$(./scripts/smoke-test.sh 2>&1 || true)" in step
    assert 'if grep -q EXPECTED_VERSION <<<"$usage"; then' in step
    assert './scripts/smoke-test.sh "$GITHUB_WORKSPACE/$ARTIFACT" "$VERSION"' in step
    assert './scripts/smoke-test.sh "$GITHUB_WORKSPACE/$ARTIFACT"\n' in step


def test_every_package_verifier_gets_the_expected_version():
    # Both workflows install a package and verify it; each must tell the
    # verifier which version the installed command has to report (#59). The
    # release workflow checks the checked-out script's own usage first: a tag
    # cut before the check has the two-argument verifier (PR #63 review), and
    # the probe's output is captured before the grep, for the pipefail reason
    # above.
    release = (_WORKFLOWS / "release.yml").read_text(encoding="utf-8")
    package = (_WORKFLOWS / "package.yml").read_text(encoding="utf-8")

    assert './scripts/verify-package.sh "$os" dist "$VERSION"' in release
    assert "usage=$(./scripts/verify-package.sh 2>&1 || true)" in release
    assert './scripts/verify-package.sh "$os" dist\n' in release
    assert './scripts/verify-package.sh "$os" dist "$version"' in package


def test_the_contributor_install_and_formula_checks_use_the_shared_smoke_script():
    # One command sequence checks every install path, with the exact version
    # from the checkout, instead of a second hand-written smoke sequence (#59).
    package = (_WORKFLOWS / "package.yml").read_text(encoding="utf-8")

    assert './scripts/smoke-test.sh task-tracker "$(uv version --short)"' in package
    assert './scripts/verify-formula.sh dist/task-tracker.rb "$VERSION"' in package


def test_the_cut_commits_the_bump_and_never_discards_it():
    # The v0.7.0 cut proved the gap: a bump written after the merge left the
    # release PR with no diff when main was already synced. The cut now keeps
    # the script's own edits — the PR shows what ships.
    cut = (_WORKFLOWS / "cut-release.yml").read_text(encoding="utf-8")

    assert "git add pyproject.toml uv.lock CHANGELOG.md" in cut
    assert 'git commit -m "chore(release): v$VERSION"' in cut
    assert "git checkout -- ." not in cut


def test_the_cut_validates_base_ref_before_anything_lands():
    # A dispatch is not an approval: a main base would push the bump straight
    # onto the protected branch, and a base outside the gate's head patterns
    # would merge a PR nothing tags. Validation runs before the commit step.
    cut = (_WORKFLOWS / "cut-release.yml").read_text(encoding="utf-8")

    assert "default: develop" in cut
    assert "hotfix/*" in cut
    assert cut.index("Validate the base ref") < cut.index(
        'git commit -m "chore(release): v$VERSION"'
    )


def test_the_cut_keeps_the_no_work_and_exists_guards():
    # Nothing to release still stops the run; a re-dispatch over an existing
    # release branch still fails; and the #76 empty-commit workaround is gone —
    # the bump commit always creates the diff.
    cut = (_WORKFLOWS / "cut-release.yml").read_text(encoding="utf-8")

    assert "steps.version.outputs.version != ''" in cut
    assert "already exists" in cut
    assert "--allow-empty" not in cut
    assert "git rev-list origin/main..HEAD" not in cut


def test_the_version_bump_tags_without_bumping_again():
    # Re-running the script at merge would double-bump: the feat/fix commits
    # since the last tag are still in main's history after the merge. The cut
    # carried the bump; here the version is read, not computed. The pin is the
    # invocation — a comment citing the script is how the scan stays honest
    # about the patterns it mirrors.
    bump = (_WORKFLOWS / "version-bump.yml").read_text(encoding="utf-8")

    assert "uv version --short" in bump
    assert 'git tag "v$VERSION"' in bump
    assert "./scripts/bump-version.sh" not in bump


def test_the_version_bump_guards_an_existing_tag():
    # A release-shaped PR merged without its cut reads the old version, whose
    # tag already exists: fail loudly instead of re-tagging or releasing.
    bump = (_WORKFLOWS / "version-bump.yml").read_text(encoding="utf-8")

    assert "ls-remote" in bump
    assert "already exists" in bump


def test_the_version_bump_checks_out_the_approved_merge():
    # ref: main is wherever main is when the job runs: a re-run after another
    # merge, or a merge landing before the checkout, would tag a later commit
    # and ship work the approval never covered. The merge commit SHA is the
    # commit the approval landed on.
    bump = (_WORKFLOWS / "version-bump.yml").read_text(encoding="utf-8")

    assert "github.event.pull_request.merge_commit_sha" in bump
    assert "ref: main" not in bump


def test_the_version_bump_scans_for_unreleased_work():
    # An existing tag means either a docs/ci-only merge — the old flow skipped
    # those, and every past hotfix merge was one — or a release PR merged
    # without its cut; the scan tells them apart. And a version without its
    # tag checks what landed after the cut's bump: post-cut feat/fix would
    # ship without a changelog entry and under the wrong bump level. The
    # patterns mirror scripts/bump-version.sh, the source of truth.
    bump = (_WORKFLOWS / "version-bump.yml").read_text(encoding="utf-8")

    assert "BREAKING CHANGE:" in bump
    assert "v$VERSION..HEAD" in bump
    assert "$BUMP..HEAD" in bump


def test_the_version_bump_tag_step_needs_a_version():
    # The nothing-to-release notice leaves version empty; the tag step must
    # stand down on it, as the old flow did for docs/ci-only hotfix merges.
    bump = (_WORKFLOWS / "version-bump.yml").read_text(encoding="utf-8")

    assert "steps.bump.outputs.version != ''" in bump


def test_the_version_bump_names_the_recovery():
    # A fix merged from a hand-opened hotfix PR now stops at the guard, and
    # the repository deletes branches on merge, so the error must carry the
    # way round: a new hotfix branch from main, cut with Cut Release.
    bump = (_WORKFLOWS / "version-bump.yml").read_text(encoding="utf-8")

    assert "hotfix/" in bump
    assert "run Cut Release" in bump


def test_the_cut_requires_the_base_to_contain_main():
    # The version is computed from the base branch's history now. A base
    # missing the last release re-computes a shipped version: develop without
    # the hotfix release scans from the older tag, conflicts in the version
    # files, and dies at the tag guard on merge. The ancestor check also
    # enforces the README rule that hotfix branches come from current main.
    cut = (_WORKFLOWS / "cut-release.yml").read_text(encoding="utf-8")

    assert "git merge-base --is-ancestor origin/main HEAD" in cut
    assert "+refs/heads/main:refs/remotes/origin/main" in cut
    assert cut.index("merge-base") < cut.index("Compute the next version")


def test_the_cut_stops_when_a_bump_is_already_waiting():
    # Re-running a hotfix cut after a failed PR step bumps the already-bumped
    # version a second time and skips a release: 0.7.1 then 0.7.2, the same
    # fix under both, and the consistency gate passes. An untagged current
    # version means a bump is waiting for release — stop before computing.
    cut = (_WORKFLOWS / "cut-release.yml").read_text(encoding="utf-8")

    assert "uv version --short" in cut
    assert "a bump is already waiting for release" in cut
    assert cut.index("already waiting") < cut.index("Compute the next version")


def test_the_cut_updates_an_existing_pull_request():
    # Every past hotfix PR here was opened by hand, and `gh pr create` fails
    # when a PR from that head already exists — after the bump is already
    # pushed. Look for an open PR first, then edit it instead.
    cut = (_WORKFLOWS / "cut-release.yml").read_text(encoding="utf-8")

    assert "gh pr list --head" in cut
    assert "gh pr edit" in cut
    assert "gh pr create" in cut


def test_the_cut_warns_about_an_open_release_pull_request():
    # Shipping a hotfix while a release cut is open leaves that pull request
    # conflicted in pyproject.toml, uv.lock, and CHANGELOG.md, with no way to
    # refresh it. A warning, not a gate: hotfixes are urgent, and the README
    # carries the recovery.
    cut = (_WORKFLOWS / "cut-release.yml").read_text(encoding="utf-8")

    assert "::warning::" in cut
    assert "gh pr list --base main --state open" in cut


def test_nothing_dispatches_a_check_to_satisfy_a_branch_rule():
    # GitHub does not count a `workflow_dispatch` run toward a required check,
    # so starting one only looks like it unblocks a merge or a push.
    for path in (*_WORKFLOWS.glob("*.yml"), *_WORKFLOWS.parents[1].glob("scripts/*")):
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="ignore")
            assert "gh workflow run" not in text, path.name
            assert '"workflow", "run"' not in text, path.name


@pytest.mark.parametrize("workflow", ["tests", "package"])
def test_tests_and_packaging_can_verify_a_given_commit(workflow):
    # The sweep verifies the merged `develop` before anything reaches `main`. A
    # called workflow checks out the caller's ref unless it is told otherwise,
    # and two calls sharing one concurrency group cancel each other.
    text = (_WORKFLOWS / f"{workflow}.yml").read_text(encoding="utf-8")

    assert "workflow_call:" in text
    assert text.count("ref: ${{ inputs.ref }}") == text.count("actions/checkout@")
    assert f"group: {workflow}-${{{{ inputs.ref || github.ref }}}}\n" in text


def _job(workflow: str, name: str) -> str:
    found = re.search(rf"^  {name}:\n((?:    .*\n|\n)+)", workflow, re.MULTILINE)
    assert found, name
    return found.group(1)


def test_the_sweep_runs_daily_and_never_beside_a_release_cut():
    sweep = (_WORKFLOWS / "dependabot-sweep.yml").read_text(encoding="utf-8")

    assert 'cron: "17 9 * * *"' in sweep
    assert re.search(r"dry_run:\n(.*\n){1,3}\s+type: boolean", sweep)
    assert "group: cut-release\n  cancel-in-progress: false\n" in sweep


def test_the_sweep_lands_only_what_it_verified():
    sweep = (_WORKFLOWS / "dependabot-sweep.yml").read_text(encoding="utf-8")

    for name in ("tests", "package"):
        job = _job(sweep, name)
        assert f"uses: ./.github/workflows/{name}.yml" in job
        assert (
            "ref: ${{ needs.merge.outputs.sha || needs.merge.outputs.merged }}" in job
        )
    land = _job(sweep, "land")
    assert "needs: [merge, tests, package]" in land
    assert "needs.tests.result == 'success'" in land
    assert "needs.package.result == 'success'" in land
    release = _job(sweep, "release")
    assert "uses: ./.github/workflows/release.yml" in release
    assert "tag: ${{ needs.land.outputs.tag }}" in release


def test_the_sweep_never_installs_a_dependency_with_a_write_token():
    sweep = (_WORKFLOWS / "dependabot-sweep.yml").read_text(encoding="utf-8")

    assert "uv sync" not in sweep
    assert "uv run" not in sweep


def test_dependabot_waits_a_week_and_targets_develop():
    config = (_WORKFLOWS.parent / "dependabot.yml").read_text(encoding="utf-8")
    entries = config.split("- package-ecosystem: ")[1:]

    assert [entry.split()[0] for entry in entries] == ["uv", "github-actions"]
    for entry in entries:
        assert "target-branch: develop\n" in entry
        assert "interval: weekly\n" in entry
        assert "default-days: 7\n" in entry
    shipped, tooling = entries[0].split("shipped:")[1].split("tooling:")
    for group in (shipped, tooling):
        assert "update-types: [minor, patch]\n" in group
    tooling, zero_x = tooling.split("zero-x:")
    excluded = tooling.split("exclude-patterns:")[1]
    for name in ("pyinstaller", "pyinstaller-hooks-contrib"):
        assert f"- {name}\n" in shipped
        assert f"- {name}\n" in excluded
    # A 0.x minor can break, and one held package holds its whole group.
    for name in ("ruff", "shellcheck-py"):
        assert f"- {name}\n" in excluded
        assert f"- {name}\n" in zero_x
    assert "- uv_build\n" in excluded
    assert "update-types: [patch]\n" in zero_x


def test_the_sweep_waits_for_the_locked_ruff():
    # A 0.x minor merges unattended, and no other job runs the ruff in uv.lock.
    job = _job((_WORKFLOWS / "tests.yml").read_text(encoding="utf-8"), "ruff")

    assert "name: Run locked ruff\n" in job
    assert "uv sync --locked\n" in job
    assert "uv run ruff check .\n" in job
    assert "uv run ruff format --check .\n" in job
    assert "Run locked ruff" in rules.EXPECTED_CHECKS


def test_a_job_that_writes_restores_no_dependency_cache():
    # The sweep's test jobs run new dependencies on `main`'s cache scope.
    for name in ("cut-release", "version-bump", "dependabot-sweep", "release"):
        text = (_WORKFLOWS / f"{name}.yml").read_text(encoding="utf-8")
        steps = text.count("astral-sh/setup-uv@")
        assert steps and text.count("enable-cache: false") == steps, name


def test_the_sweep_publishes_a_tag_that_has_no_release():
    sweep = (_WORKFLOWS / "dependabot-sweep.yml").read_text(encoding="utf-8")

    assert "needs.merge.outputs.action == 'publish'" in _job(sweep, "land")


def test_the_sweep_can_read_the_run_behind_each_check():
    # `gh pr view --json statusCheckRollup` asks for the workflow run too.
    sweep = (_WORKFLOWS / "dependabot-sweep.yml").read_text(encoding="utf-8")

    assert "actions: read" in _job(sweep, "merge")


def test_the_sweep_verifies_whatever_it_merged():
    # Its merges start no `push` workflow, so nothing else would test them.
    sweep = (_WORKFLOWS / "dependabot-sweep.yml").read_text(encoding="utf-8")

    for job in ("tests", "package"):
        assert "needs.merge.outputs.merged" in _job(sweep, job), job
    land = _job(sweep, "land")
    assert "needs.merge.outputs.action == 'promote'" in land
    assert "needs.merge.outputs.action == 'release'" in land


def test_windows_is_built_before_a_release_is_tagged():
    package = (_WORKFLOWS / "package.yml").read_text(encoding="utf-8")
    windows = _job(package, "windows")

    assert "runs-on: windows-latest" in windows
    assert "build-artifact.sh" in windows and "smoke-test.sh" in windows
    assert "Build the Windows executable" in windows
    sweep = (_WORKFLOWS.parents[1] / "scripts" / "dependabot_rules.py").read_text(
        encoding="utf-8"
    )
    assert '"Build the Windows executable"' in sweep
