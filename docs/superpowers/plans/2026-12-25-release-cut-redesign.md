# Release Cut Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move the version bump from merge time to cut time, so every release PR carries a real diff and hotfixes share the same mechanism.

**Architecture:** `cut-release.yml` gains a `base_ref` dispatch input (default `develop`), validates it, runs `scripts/bump-version.sh` as today, and **commits the edits it produces** to the release branch as `chore(release): v$VERSION` under the bot identity, opening a PR with a genuine diff.
For a develop cut that is a new `release/<semver>` branch; for a hotfix cut it is the maintainer's existing `hotfix/*` branch.
`version-bump.yml` keeps its gate, but both head types now read the version from the merged `main`, guard an existing tag, tag, and call `release.yml` — no second bump.
`release.yml` and `scripts/bump-version.sh` stay untouched. The #76 empty-commit mechanism is removed: a real bump commit always creates a diff.

**Tech Stack:** GitHub Actions YAML (bash steps), pytest structural assertions over workflow text (the `tests/test_release_workflows.py` style), the repo docs set.

**Spec:** `docs/superpowers/specs/2026-12-25-release-cut-redesign-design.md`

## Global Constraints

- Merge stays the approval: nothing is tagged or published before the release PR merges (owner decision, 2026-12-16, unchanged).
- `pyproject.toml`, `uv.lock`, and `CHANGELOG.md` are edited only by automation — the cut's commit is authored as `github-actions[bot]`; nobody hand-edits them.
- `scripts/bump-version.sh`, `scripts/test_bump_version.sh`, and `.github/workflows/release.yml` are unchanged; the consistency gate (tag ↔ pyproject ↔ CHANGELOG agree) stays the backstop.
- Bash, git, and uv only — no new actions, dependencies, or secrets; third-party action SHAs stay pinned exactly as they are.
- Conventional Commits; the types used are `ci(release)` and `docs(release)`/`docs(plans)`, all ignored by the bump script.
- Every commit is preceded by a SUMMARY.md entry (merge commits excepted — repo precedent); structural tests are written failing first and watched to fail.
- Prose gates: markdownlint MD013 ≤ 400 characters per line; textlint terminology — write "SemVer" not "semver", "regular expression" not "regex", and keep `TODO`, `ids`, `README`-without-`.md` inside code spans or out of prose entirely.
- Work happens on `feature/release-cut-redesign` in the worktree `.worktrees/release-cut-redesign` (currently at `a210cc2`, carrying the spec).

## Review Focus

1. **A wrong `base_ref`** (a typo like `main`, `fix/critical`, or empty): the cut must fail loudly *before* computing, committing, or pushing anything — the validation step must precede the version computation in step order. Pinned by Task 2's ordering test.
2. **A release-shaped PR merged without its cut** (no bump commit on the branch): `version-bump.yml` must fail loudly at the tag guard — the old version's tag already exists — never re-tag or release. Pinned by Task 3's guard test.
3. **Nothing to release** (no feat/fix since the last tag): the script stays silent and the run must stop with no branch, commit, or PR. Pinned by Task 2's guard-retention test.
4. **A re-dispatch while `release/<semver>` exists**: the existing-branch guard must still fire. Pinned by Task 2's guard-retention test.
5. **A hotfix branch cut before the last tag**: the scan starts from the older tag and over-counts. Software cannot prevent it; the docs must state the maintainer rule (cut hotfix branches from current `main`) explicitly. Checked in Task 4.

## File Structure

- `.github/workflows/cut-release.yml` — dispatch input, validation, the bump commit, mode-aware push, PR (steps rewritten; names pinned below)
- `.github/workflows/version-bump.yml` — read version, tag guard, tag (replaces the script run and the bump commit)
- `tests/test_release_workflows.py` — structural pins: remove the #76 pin, add five tests (exact code in Tasks 2–3)
- `README.md`, `CONTRIBUTING.md`, `CLAUDE.md`, `docs/implementation-plan.md`, `TODO.md`, `SUMMARY.md` — docs (Task 4)
- Unchanged: `.github/workflows/release.yml`, `scripts/bump-version.sh`, `scripts/test_bump_version.sh`

---

### Task 1: Integrate develop

**Files:**
- Modify: `SUMMARY.md` (conflict resolution only)

**Interfaces:**
- Consumes: nothing.
- Produces: a clean base at `origin/develop` (`38f5035`) for Tasks 2–5.

- [ ] **Step 1: Merge origin/develop into the branch**

Run: `git fetch origin && git merge origin/develop`
Expected: a conflict in `SUMMARY.md` only — both sides prepended entries (develop: #76's and #77's; branch: the two spec entries). Every other file auto-merges; the branch touched only the spec and SUMMARY.

- [ ] **Step 2: Resolve SUMMARY.md chronologically**

Interleave all entries from both sides newest-first by their `[YYYY-MM-DD HH:MM]` headers; neither side's entry text changes. Verify: `grep '^## \[' SUMMARY.md | head -8` shows strictly descending timestamps.

- [ ] **Step 3: Verify the merged base**

Run: `uv run pytest --cov=task_tracker --cov-fail-under=95 -q` → Expected: 738 passed, 2 skipped, 100% coverage.
Run: `npx -y markdownlint-cli --config .github/linters/.markdown-lint.yml SUMMARY.md` → Expected: clean.

- [ ] **Step 4: Commit the merge**

Run: `git add SUMMARY.md && git commit --no-edit`
Expected: a merge commit; no new SUMMARY entry (repo precedent: merge commits add none).

---

### Task 2: The cut carries the bump (`cut-release.yml`)

**Files:**
- Modify: `.github/workflows/cut-release.yml`
- Modify: `tests/test_release_workflows.py` (remove `test_the_cut_survives_a_main_that_is_already_synced`; add the three tests below)

**Interfaces:**
- Consumes: Task 1's merged base.
- Produces: a `workflow_dispatch` input `base_ref` (default `develop`); step names exactly `Checkout the base ref`, `Validate the base ref`, `Compute the next version` (kept), `Commit and push the bump` (id `commit`, output `head_ref`), `Open the release pull request` (kept);
  commit message exactly `chore(release): v$VERSION`; PR title `Release v$VERSION`. Task 3 assumes the merged branch always carries that commit.

- [ ] **Step 1: Write the failing tests**

In `tests/test_release_workflows.py`, delete `test_the_cut_survives_a_main_that_is_already_synced` and add:

```python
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
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `uv run pytest tests/test_release_workflows.py -q`
Expected: the three new tests FAIL (the strings are not in the workflow yet); the rest pass.

- [ ] **Step 3: Rewrite `cut-release.yml`**

Exact changes (everything else in the file stays):

1. The trigger block becomes:

```yaml
on: # yamllint disable-line rule:truthy
  workflow_dispatch:
    inputs:
      base_ref:
        description: "develop for a release cut; a hotfix/* branch for a hotfix cut"
        default: develop
        type: string
```

2. Rename the step `Checkout develop` to `Checkout the base ref` and set `ref: ${{ github.event.inputs.base_ref }}` (keep `fetch-depth: 0` and `persist-credentials: true` and the pinned action SHA).

3. Add a step `Validate the base ref` immediately after the checkout:

```yaml
      - name: Validate the base ref
        env:
          BASE_REF: ${{ github.event.inputs.base_ref }}
        run: |
          if [[ "$BASE_REF" != "develop" && ! "$BASE_REF" =~ ^hotfix/[a-z0-9][a-z0-9._-]*$ ]]; then
            echo "cut-release: error: base_ref must be 'develop' or a hotfix/* branch, not '$BASE_REF'" >&2
            exit 1
          fi
```

(The slug shape matches the Branch Naming convention's `hotfix/` prefix. A comment above it may say: a dispatch is not an approval; main would push the bump onto the protected branch; a base outside the gate's `release/*`/`hotfix/*` heads would merge a PR nothing tags.)

4. In `Compute the next version`: keep the name, `id: version`, the script call, and the capture; **delete** the two discard lines (`git checkout -- .`, `git clean -fd`) and the comment that says the edits are scratch.

5. Replace `Create and push the release branch` with `Commit and push the bump`, `id: commit`, keeping `if: steps.version.outputs.version != ''`:

```yaml
        env:
          VERSION: ${{ steps.version.outputs.version }}
          BASE_REF: ${{ github.event.inputs.base_ref }}
        run: |
          if [[ "$BASE_REF" == "develop" ]]; then
            if git ls-remote --exit-code --heads origin "release/$VERSION" >/dev/null 2>&1; then
              echo "cut-release: error: branch release/$VERSION already exists" >&2
              exit 1
            fi
            git checkout -b "release/$VERSION"
          fi
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add pyproject.toml uv.lock CHANGELOG.md
          git commit -m "chore(release): v$VERSION"
          if [[ "$BASE_REF" == "develop" ]]; then
            git push origin "release/$VERSION"
            echo "head_ref=release/$VERSION" >> "$GITHUB_OUTPUT"
          else
            git push origin "$BASE_REF"
            echo "head_ref=$BASE_REF" >> "$GITHUB_OUTPUT"
          fi
```

(The hotfix push is a plain fast-forward: a moved remote rejects it loudly; never force.)

6. In `Open the release pull request`: add `HEAD_REF: ${{ steps.commit.outputs.head_ref }}` to its env and pass `--head "$HEAD_REF"` (the body stays one single-line string, updated so its first sentence reads):
   "Automated release cut carrying the version bump. Merging this PR triggers version-bump.yml (the tag), which invokes release.yml (consistency gate, four-platform builds, smoke tests, checksums) and publishes the GitHub Release. Merging is the approval: the release goes public with no further step."

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest tests/test_release_workflows.py -q` → all pass.
Run: `uv run pytest --cov=task_tracker --cov-fail-under=95 -q` → Expected: 740 passed, 2 skipped, 100% (738 − 1 removed + 3 new).
Run: `python3 -c "import yaml; yaml.safe_load(open('.github/workflows/cut-release.yml'))"` → no output, exit 0.

- [ ] **Step 5: Commit**

Prepend a SUMMARY.md entry (type CI, scope cut-release), then:
`git add .github/workflows/cut-release.yml tests/test_release_workflows.py SUMMARY.md && git commit -m "ci(release): let the cut carry the bump commit"`

---

### Task 3: Tag at merge, never re-bump (`version-bump.yml`)

**Files:**
- Modify: `.github/workflows/version-bump.yml`
- Modify: `tests/test_release_workflows.py` (add the two tests below)

**Interfaces:**
- Consumes: Task 2's cut — the merged release/hotfix branch always carries `chore(release): v$VERSION`; the bump script is no longer run here.
- Produces: step `Read the version and guard the tag` (id `bump`, output `version`) and step `Tag the release`; the `release` job's contract (`needs.bump.outputs.version`) is unchanged.

- [ ] **Step 1: Write the failing tests**

```python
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
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `uv run pytest tests/test_release_workflows.py -k version_bump -q`
Expected: both FAIL against the current workflow.

- [ ] **Step 3: Rewrite the two steps**

Replace `Bump version and update changelog` and `Commit and tag` with (both keep `if: steps.gate.outputs.should_run == 'true'`; `Check trigger conditions`, `Checkout code`, and `Install uv` are unchanged):

```yaml
      - name: Read the version and guard the tag
        if: steps.gate.outputs.should_run == 'true'
        id: bump
        run: |
          VERSION=$(uv version --short)
          if git ls-remote --exit-code --tags origin "v$VERSION" >/dev/null 2>&1; then
            echo "version-bump: error: tag v$VERSION already exists; was the PR merged without its cut?" >&2
            exit 1
          fi
          echo "version=$VERSION" >> "$GITHUB_OUTPUT"

      - name: Tag the release
        if: steps.gate.outputs.should_run == 'true'
        env:
          VERSION: ${{ steps.bump.outputs.version }}
        run: |
          git tag "v$VERSION"
          git push origin "v$VERSION"
```

The tag lands on the checked-out `main` HEAD — the merge commit that carries the cut's bump commit. A comment may say so, and may note that the identity config the old commit step needed is gone because nothing is committed here. The `release` job stays exactly as it is.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `uv run pytest --cov=task_tracker --cov-fail-under=95 -q` → Expected: 742 passed, 2 skipped, 100%.
Run: `python3 -c "import yaml; yaml.safe_load(open('.github/workflows/version-bump.yml'))"` → no output, exit 0.

- [ ] **Step 5: Commit**

Prepend a SUMMARY.md entry (type CI, scope version-bump), then:
`git add .github/workflows/version-bump.yml tests/test_release_workflows.py SUMMARY.md && git commit -m "ci(release): tag at merge instead of bumping again"`

---

### Task 4: Document the new flow

**Files:**
- Modify: `README.md`, `CONTRIBUTING.md`, `CLAUDE.md`, `docs/implementation-plan.md`, `TODO.md`, `SUMMARY.md`

**Interfaces:**
- Consumes: Tasks 2–3's workflows (the docs describe what they now do).
- Produces: nothing for later tasks — the last content change before verification.

- [ ] **Step 1: README.md — "How a release is cut"**

Rewrite steps 1–2: the cut computes the version **and commits it with the changelog entry to the release branch**; the PR shows what ships; merging tags and publishes.
Delete the synced-main/empty-commit sentence (the one PR #76 added).
Add a hotfix paragraph: cut a `hotfix/*` branch from current `main` carrying the fix, dispatch Cut Release with `base_ref` set to that branch — the bump rides on top of the fix — and merge to release; `base_ref` must be `develop` or `hotfix/*`, anything else fails the run before anything lands.
State the maintainer rule: a hotfix branch cut before the last tag scans from the older tag (Review Focus 5).

- [ ] **Step 2: CONTRIBUTING.md — "## Releases"**

Keep its short contributor shape; change "computes the next version" to say it computes the version **and commits it to the release branch**, and add one sentence: hotfixes are cut the same way from a `hotfix/*` branch via the workflow's `base_ref` input.

- [ ] **Step 3: CLAUDE.md — "Release automation (spans three files)"**

Rewrite the mechanism: the cut commits the bump as `github-actions[bot]` on the release branch; `version-bump.yml` reads `uv version --short` from the merged `main`, fails loudly if the tag exists, tags the merge commit, and calls `release.yml`; `release/*` and `hotfix/*` heads take the same path. Keep the never-hand-edit rule and note the workflow owns the cut-time commit too.

- [ ] **Step 4: docs/implementation-plan.md — superseding note**

In the M11-era Decided block that describes the bump-on-merge trigger, append a dated note (2026-12-25) superseding it: the bump now happens at cut time and the merge tags, per `docs/superpowers/specs/2026-12-25-release-cut-redesign-design.md`. Do not rewrite the original wording (the M14 precedent).

- [ ] **Step 5: TODO.md entry + gates**

Add the TODO.md entry (type Fix) for this change. Then:
`npx -y markdownlint-cli --config .github/linters/.markdown-lint.yml README.md CONTRIBUTING.md CLAUDE.md TODO.md SUMMARY.md docs/implementation-plan.md` → clean.
Watch the terminology list in Global Constraints while writing (the #77 repro caught "semver" and "regex" in prose).

- [ ] **Step 6: Commit**

`git add README.md CONTRIBUTING.md CLAUDE.md docs/implementation-plan.md TODO.md SUMMARY.md && git commit -m "docs(release): document the cut-carries-the-bump flow"`

---

### Task 5: Verify, reproduce, publish, and open the PR

**Files:**
- No new files; a fix commit only if verification finds one.

- [ ] **Step 1: Full gates**

`uv run pytest --cov=task_tracker --cov-fail-under=95 -q` → 742 passed, 2 skipped, 100%.
`uv run ruff check .` and `uv run ruff format --check .` → clean. `uv run pyright` → 0 errors.
`uv run pre-commit run --all-files` → 8 hooks passed. `./scripts/test_bump_version.sh` → passes (the script is unchanged; the suite proves it).

- [ ] **Step 2: Super-linter image repro (must exit 0 before pushing)**

The mechanics that worked for #76/#77: snapshot to a world-readable path (`/tmp/sl-redesign-check` — the var/folders sandbox is 700 and the container cannot traverse it), `rsync -a` excluding `.git .venv .coverage __pycache__ .superpowers`, `git init -q -b main` + one snapshot commit, then:

```bash
docker run --rm -e RUN_LOCAL=true -e VALIDATE_ALL_CODEBASE=true -e DEFAULT_BRANCH=main \
  -e FILTER_REGEX_EXCLUDE='\.serena/|\.claude/' -e LOG_LEVEL=ERROR -e CREATE_LOG_FILE=false \
  -v /tmp/sl-redesign-check:/tmp/lint ghcr.io/super-linter/super-linter:v8.7.0
echo "EXIT: ${pipestatus[1]}"   # zsh pipestatus — $? after a pipe is tail's, not the image's
```

Expected: exit 0. If not: fix, re-run; do not push on red.

- [ ] **Step 3: Push and open the PR**

`git push -u origin feature/release-cut-redesign`, then open the PR with `gh pr create --base develop`, titled `ci(release): move the version bump from merge to cut`.
Body in house style (What / Why / Changes / Testing / Risk): the spec link, the #68 evidence behind the hotfix/release-PR behavior, the removal of #76's mechanism, and the three approved judgment calls (base_ref validation; hotfix cuts may carry synced-but-untagged features — today's scan semantics; docs scope).

- [ ] **Step 4: Watch CI to completion**

`gh pr checks <n> --repo rgoshen/task-tracker --watch --interval 20 > <logfile> 2>&1; rc=$?; echo "WATCH EXIT: $rc"` — the exit code must come from `gh`, never from a pipeline's last command (#73's lesson). Expected: all pass, including Branch Naming on the conforming branch name.

- [ ] **Step 5: Report**

Summarize for the owner: commits, gates, repro exit, PR link, CI result. The merge and the first live cut under the new flow are the owner's call; the first cut is the flow's real exam — nothing to release should stop it cleanly, and a release PR should merge with the Branch Naming check reported and passing.

---

## Out of scope (deliberately)

- CHANGELOG entry dedupe (PR titles in merge bodies scanned alongside commit subjects) — a separate `ci(release)` change if the owner wants it.
- Any change to `release.yml`, `scripts/bump-version.sh`, or the publish/formula/fast-forward steps.
- A GitHub issue mirroring this decision (the spec and the PR body carry the record; the owner can ask for one).
