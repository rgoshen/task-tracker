"""The release workflows must be able to call one another."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import re
from pathlib import Path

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
    # carried the bump; here the version is read, not computed.
    bump = (_WORKFLOWS / "version-bump.yml").read_text(encoding="utf-8")

    assert "uv version --short" in bump
    assert 'git tag "v$VERSION"' in bump
    assert "bump-version.sh" not in bump


def test_the_version_bump_guards_an_existing_tag():
    # A release-shaped PR merged without its cut reads the old version, whose
    # tag already exists: fail loudly instead of re-tagging or releasing.
    bump = (_WORKFLOWS / "version-bump.yml").read_text(encoding="utf-8")

    assert "ls-remote" in bump
    assert "already exists" in bump
