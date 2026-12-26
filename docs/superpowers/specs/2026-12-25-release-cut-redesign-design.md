# Release cut redesign: the cut carries the bump

Date: 2026-12-25
Status: proposed (awaiting owner approval)
Supersedes: the empty-commit mechanism merged in PR #76 (this design removes it)

## Intent and why

The Cut Release workflow cannot open a release PR when `main` already carries `develop`: GitHub refuses a pull request with no commits between the branches, and every release file (`pyproject.toml`, `uv.lock`, `CHANGELOG.md`) is automation-owned after merge.
The v0.7.0 cut hit exactly this — run 51846608893 computed 0.7.0, pushed `release/0.7.0`, then failed at "Open the release pull request" ("No commits between main and release/0.7.0"); a maintainer finished it by hand (PR #75, one `--allow-empty` commit).
PR #76 codified that empty commit as a conditional workaround. The owner judged the workaround hacky and chose the standard, release-please-style shape instead: **the release branch carries the real bump commit, the PR always has a diff, and the merge-time workflow tags and publishes.**

## Goals

- The Cut Release workflow finishes on its own in every situation — synced or not — with no human workaround and no order dependence between "sync main" and "cut a release".
- The release PR carries the version bump and the changelog entry as real commits: what the maintainer reviews is exactly what ships.
- Merging stays the approval (owner decision, 2026-12-16): nothing is tagged or published before the release PR merges.
- Hotfixes use the same shape — one mechanism for every release.
- The consistency gate (tag ↔ `pyproject.toml` ↔ CHANGELOG agree) survives as the backstop.

## Non-goals

- No changes to `release.yml`'s build, smoke-test, publish, formula, or fast-forward steps.
- No changes to `bump-version.sh`'s scanning or output format; its regression suite (`scripts/test_bump_version.sh`) keeps gating it. The CHANGELOG entry-duplication cosmetic (PR titles in merge bodies scanned alongside commit subjects) is deferred to a separate change.
- No new tooling or dependencies — Bash, Git, and uv, as today.

## Anti-goals

- Do not re-litigate the approval model: a dispatch is not an approval; the merged PR is.
- Do not hand-edit version files anywhere in the new flow — the workflow commits them as `github-actions[bot]`, exactly as the repository rule requires.
- Do not keep the #76 empty-commit mechanism as a fallback: with a real bump commit on every release branch, the empty-diff situation cannot arise, and two mechanisms for one problem is how the last one rotted.

## Constraints

- GitHub refuses PR creation with no commits between the branches; no flag exists.
- `version-bump.yml` fires only on a merged PR with base `main` and head `release/*` or `hotfix/*` (the gate stays).
- The hotfix branch's history sets the scan range (`git describe --tags --abbrev=0` from the branch head): a hotfix branch cut before the last tag would scan from an older tag and over-count. Maintainer rule: cut hotfix branches from current `main`; the PR diff shows the full changelog entry for review.
- A hotfix cut releases everything in the branch's history since the last tag — including synced-but-untagged content when `main` already carries unreleased `feat` commits (the normal state right after a develop→main sync).
  The scan computes the honest level (a `feat` in range makes it a minor), and the PR shows the full changelog entry before merging. This is today's on-merge semantics unchanged — release-please/semantic-release-style tools behave the same way —
  and the maintainer sees and approves it at merge time, so it is a visible choice, not a silent failure.
- Release automation ships artifacts: a failure must be loud and must happen before anything is published.

## Approaches considered

1. **Keep PR #76's conditional empty commit.** Minimal, already merged, but a purposeless commit in `main`'s history whenever a cut follows a sync. The owner judged it hacky. Rejected as the end state.
2. **Process rule only** ("cut before you sync main"). Zero code, but order-dependent — the failure returns the moment someone syncs first, and it fails confusingly. Rejected.
3. **New trigger on `version-bump.yml`** (dispatch or tag push instead of a merged PR). Loses the PR as the approval artifact and audit trail, and adds cross-workflow trigger machinery. Rejected.
4. **Chosen — the cut carries the bump** (this design): `cut-release.yml` commits `bump-version.sh`'s output to the release branch as a real `chore(release): v<X.Y.Z>` commit; the PR has a genuine diff in every situation; at merge, `version-bump.yml` verifies and tags instead of re-bumping, then calls `release.yml`.

Within option 4, the hotfix path was an open decision (the empty-PR problem is unique to post-sync release cuts — hotfix PRs always carry their fix commit). Three options were put to the owner: leave the hotfix on-merge bump as-is; unify (hotfixes get the cut-style flow); or drop hotfix auto-bumping. **The owner chose to unify**: one mechanism for every release.

## The design

### `cut-release.yml` — one workflow, two bases

- Gains a `workflow_dispatch` input **`base_ref`** (default `develop`): the branch the cut starts from. `develop` means a release cut; any other value means a hotfix cut on a maintainer-prepared branch.
- **Validates `base_ref` before anything else:** only `develop` (release mode) or a `hotfix/*` branch (hotfix mode) is accepted; everything else — including `main`, `bugfix/*`, or a ref that does not exist — fails loudly with a message naming the accepted values.
  The holes it closes: a `main` base would push the bump commit straight onto `main` (the rulesets' non-fast-forward rule does not stop a fast-forward push, and a dispatch is not an approval), and a base outside the gate's
  `release/*`/`hotfix/*` head patterns would open a PR whose merge `version-bump.yml` ignores — a silent no-release. `bugfix/*` is excluded on purpose: those branches have never triggered the release gate, and their fixes ride the next cut's versioning.
- Checks out `base_ref` at full depth (today: `develop` hardcoded).
- Runs `./scripts/bump-version.sh` and captures stdout as `VERSION` — **the file edits are kept, not discarded**. Empty output means "nothing to release" and the run stops, as today.
- Commits the edited files (`pyproject.toml`, `uv.lock`, `CHANGELOG.md`) as `chore(release): v$VERSION`, authored by `github-actions[bot]` (the identity pattern `version-bump.yml` already uses).
- Pushes: when `base_ref` is `develop`, create and push `release/$VERSION` from it (the existing "branch already exists" guard stays); otherwise push `base_ref` itself — the bump commit rides on top of the maintainer's fix, no new branch is created.
- Opens the PR: base `main`, head `release/$VERSION` or `$BASE_REF`, title `Release v$VERSION`, body the current automation text.
- **Removed:** PR #76's fetch/rev-list/empty-commit step and the test pinning it. The bump commit always creates a diff, so the synced-main failure mode ceases to exist.

### `version-bump.yml` — verify and tag, no second bump

- The gate is unchanged (merged, base `main`, head `release/*` or `hotfix/*`), and both head types now take the same path:
  - checkout `main` at full depth;
  - read the version with `uv version --short` (the bump commit is on `main` after the merge);
  - guard: if `v$VERSION` already exists on the remote, fail loudly — this also catches a release-shaped PR merged without going through the cut, which would otherwise re-tag the old version;
  - `git tag v$VERSION`, push the tag;
  - call `release.yml` with the tag, as today (`release` job contract unchanged).
- The `bump-version.sh` run is removed from this workflow: the bump happened at cut time, and re-running it after the merge would double-bump — the `feat`/`fix` commits since the last tag are still in `main`'s history.

### `release.yml` — unchanged

The consistency gate (tag ↔ `pyproject.toml` ↔ CHANGELOG agree) stays as the backstop if a cut ever commits a mismatch; build, smoke, publish, formula, and fast-forward are untouched.

### Docs

- **`README.md` "How a release is cut"**: the cut now commits the version and changelog entry to the release branch; the PR shows what ships; the merge tags and publishes. A new hotfix paragraph: cut a hotfix branch from current `main`, carry the fix, dispatch Cut Release with `base_ref` set to that branch, merge to release. The #76 synced-main/empty-commit sentence goes away.
- **CONTRIBUTING.md "Releases"**: its description of the cut mechanism goes stale under the new flow — rewrite it to the cut-carries-the-bump shape, including the hotfix paragraph and the `base_ref` validation rule.
- **CLAUDE.md "Release automation (spans three files)"**: rewrite the mechanism — bump at cut time, tag at merge time — keeping the "never hand-edit the version or CHANGELOG.md" rule, which this design strengthens (the workflow owns the cut-time commit too).
- **docs/implementation-plan.md**: the repository convention updates the plan, the matching issue, and README.md together when a decision changes.
  The M11-era Decided block describes the old bump-on-merge shape; add a dated superseding note rather than rewriting history (the M14 precedent).
  No GitHub issue mirrors release tooling, so the PR body and this spec carry the record; the owner can ask for an issue if they want one mirrored.
- **`TODO.md`** entry and **`SUMMARY.md`** entries per repository convention.

### Tests (`tests/test_release_workflows.py`, structural style, written failing first)

- Remove `test_the_cut_survives_a_main_that_is_already_synced` and the mechanism it pins.
- Pin: `cut-release.yml` commits the bump (the `chore(release)` commit over the three files; the scratch-discard `git checkout -- .` is gone); it takes a `base_ref` input defaulting to `develop`;
  it validates `base_ref` (accepts `develop` and `hotfix/*`, rejects `main`, `bugfix/*`, and everything else); `version-bump.yml` tags without running `bump-version.sh`
  (contains `git tag`, does not contain `bump-version.sh`); `version-bump.yml` guards an existing tag.
- The existing pins (release.yml smoke/verify wiring, package.yml, the reusable-workflow concurrency group) stay as they are.

## What's left to the builder

- Exact step ordering and names inside the two workflows; the tag-exists guard's error wording; the PR body's hotfix-mode line (if any); TODO/SUMMARY wording; whether the hotfix-mode push needs `--force-with-lease` safety (it should not — the bump commit is a fast-forward on top of the pushed branch).

## Risks and mitigations

- **The first live cut exercises the new flow.** Nothing is "to release" until the next `feat`/`fix` lands, so the timing is natural. Failure is safe: publishing is `release.yml`'s last step behind the consistency gate and four-platform builds; a broken cut errors before any tag exists.
- **A hotfix merged without its cut** now fails loudly at the tag-exists guard instead of silently shipping an untagged fix — the `README.md` flow states the cut step for hotfixes explicitly.
- **A hotfix branch cut before the last tag** scans from an older tag and over-counts — documented maintainer rule (branch from current `main`), plus the PR diff shows the whole changelog entry before merging.
- **Two mechanisms during migration:** after this PR merges and before the next cut, the old mechanism is gone and the new one is unexercised — the repository is between releases (nothing pending to release), so no cut depends on the transition.
