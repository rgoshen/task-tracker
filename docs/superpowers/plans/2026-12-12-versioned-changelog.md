# Versioned Changelog Documentation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the existing per-version changelog discoverable from `README.md` and explicitly verified by M9 and issue #13.

**Architecture:** Keep `scripts/bump-version.sh` and the release workflow as the sole producers of `CHANGELOG.md`. This change only adds documentation, a release acceptance criterion, and the corresponding GitHub issue update; it does not implement another notes generator.

**Tech Stack:** Markdown, GitHub Issues, Bash checks, existing uv/pytest and release-automation test tooling.

**Spec:** `docs/superpowers/specs/2026-12-12-versioned-changelog-design.md`

## Global Constraints

- Release automation owns `CHANGELOG.md`; do not hand-edit generated entries or create a placeholder.
- Leave `scripts/bump-version.sh`, `scripts/test_bump_version.sh`, and `.github/workflows/version-bump.yml` unchanged.
- The `README.md` link may have no target on the release branch until the post-merge workflow runs; the link must resolve after release and the merge back to `develop`.
- Update `docs/implementation-plan.md`, issue #13, and `README.md` together.
- Use the existing `release/0.2.0` branch from `develop`, Conventional Commits, and no AI-generation or co-author tags.
- Add the required `TODO.md` entry before editing deliverables and prepend the required `SUMMARY.md` entry before committing.

## Review Focus

- **Prerelease checkout:** the changelog may not exist yet; Step 3 checks the link text, not file existence, while Steps 5 and 6 pin the post-release content check.
- **Deep-link behavior:** the `README.md` link must be the relative link `[Changelog](CHANGELOG.md)` to the repository-root file, not a link to a branch-specific copy; Steps 4 and 7 pin it.
- **Releases with only some change types:** only applicable Added, Fixed, and Changed groups are required, avoiding empty sections; Steps 5, 6, and 8 pin this wording and existing behavior.
- **Chore-only history:** no user-facing version entry should be forced; the existing regression run in Step 8 covers this.
- **Plan/issue drift:** the acceptance criterion must be identical in M9 and issue #13; Steps 5 through 7 use and verify one exact string.

---

### Task 1: Document and expose the generated changelog

**Files:**

- Create: `docs/superpowers/specs/2026-12-12-versioned-changelog-design.md` (already drafted)
- Create: `docs/superpowers/plans/2026-12-12-versioned-changelog.md` (this plan)
- Modify: `README.md:7-9`
- Modify: `docs/implementation-plan.md:433-437`
- Modify: `TODO.md` (new dated M9 entry)
- Modify: `SUMMARY.md` (new first entry)
- Modify externally: GitHub issue #13
- Test unchanged: `scripts/test_bump_version.sh`

**Interfaces:**

- Consumes: the existing `## [X.Y.Z] - YYYY-MM-DD` changelog format and Added/Fixed/Changed groups.
- Produces: the exact `README.md` link `[Changelog](CHANGELOG.md)` and the shared M9 acceptance criterion below.

- [ ] **Step 1: Create the M9 release branch**

With the drafted design and plan uncommitted on `develop`, run `git switch -c release/0.2.0`. Confirm with `git branch --show-current`; expected output is `release/0.2.0`.

- [ ] **Step 2: Record the work in `TODO.md`**

Add `## [2026-12-12] Feature: M9 versioned changelog visibility` using the repository's Objective, Approach, Tests, and Risks & Trade-offs template. Record that the generator stays unchanged, the `README.md` file gains a link, M9 and issue #13 gain the same acceptance criterion, and the link target appears only when the release workflow runs.

- [ ] **Step 3: Run the documentation checks before implementation**

```bash
grep -nF '[Changelog](CHANGELOG.md)' README.md
grep -nF 'After that merge, confirm that the first version entry in `CHANGELOG.md`' docs/implementation-plan.md
```

Expected: each command exits 1 with no match. These are the red checks for the two missing repository-document requirements; neither check requires `CHANGELOG.md` to exist yet.

- [ ] **Step 4: Add the `README.md` link**

After the badge block and before `## Requirements`, add one standalone line:

```markdown
[Changelog](CHANGELOG.md)
```

- [ ] **Step 5: Add the M9 acceptance criterion**

Immediately after the M9 item about opening the release PR and tagging `v0.2.0`, insert this exact unchecked item:

```markdown
- [ ] After that merge, confirm that the first version entry in `CHANGELOG.md` matches `## [0.2.0] - YYYY-MM-DD`, using the actual release date, and that its applicable Added, Fixed, and Changed sections list the feature, fix, and breaking-change commits since `v0.1.0`.
```

Do not alter the existing item that merges `main` back into `develop`.

- [ ] **Step 6: Mirror the criterion in issue #13**

Use the GitHub issue editing tool to insert the same unchecked item from Step 5 immediately after the corresponding release-PR item in issue #13. Read the issue back and confirm the criterion appears exactly once with wording identical to `docs/implementation-plan.md`.

- [ ] **Step 7: Run the documentation checks again**

Repeat Step 3. Expected: each command exits 0 and prints exactly one match. Also confirm the `README.md` link remains outside the badge block and before `## Requirements`.

- [ ] **Step 8: Verify the existing release generator behavior**

Run `./scripts/test_bump_version.sh`. Expected: `All bump-version tests passed.` This covers Added, Fixed, Changed, and the chore-only no-entry behavior without modifying the generator or its tests.

- [ ] **Step 9: Run the project checks**

Run `uv run pytest`; expected: all tests pass with total coverage at least 95. Run `uv run pre-commit run --all-files`; expected: every hook passes. If a formatting hook changes Markdown, inspect the changes and rerun both documentation checks from Step 3.

- [ ] **Step 10: Run the full lint workflow**

When `act` is available, run this preferred command:

```bash
act push -j build --container-architecture linux/amd64 --env RUN_LOCAL=true --env DEFAULT_BRANCH=main
```

When `act` is unavailable, the accepted fallback is a direct run of the same pinned Super Linter v8.7.0 image. The specification requires verified Markdown quality, not Act itself.
In this checkout, the worktree's `.git` file references the common Git directory through a host absolute path, so mount that directory read-only at the same path for Git to work in the container.
Mask the host-local `.venv` with a tmpfs mount so directory-wide Biome checks see the clean-checkout file set instead of installed dependencies. From the repository root, run:

```bash
docker run --rm --platform linux/amd64 \
  -e RUN_LOCAL=true \
  -e DEFAULT_BRANCH=main \
  -e FILTER_REGEX_EXCLUDE='\.serena/|\.claude/' \
  -e LOG_LEVEL=DEBUG \
  -v "$PWD:/tmp/lint" \
  -v "/Users/rickgoshen/workspaces/python_workspace/task-tracker/.git:/Users/rickgoshen/workspaces/python_workspace/task-tracker/.git:ro" \
  --mount type=tmpfs,destination=/tmp/lint/.venv \
  ghcr.io/super-linter/super-linter:v8.7.0 \
  > .superpowers/sdd/2026-12-12-versioned-changelog/step-10-super-linter-postcommit.log 2>&1
```

The original successful fallback log is `.superpowers/sdd/2026-12-12-versioned-changelog/step-10-super-linter-postcommit.log`.

Expected: the preferred Act build job completes successfully, or the Docker fallback exits 0. Run the fallback after the commit being verified, or repeat it after that commit, so the checked committed file set contains all committed documents.
Inspect the log for the versioned-changelog plan and specification and for `Captured exit code: 0`. Markdown linting, formatting, spelling, and terminology checks must succeed.
Act-specific workflow emulation remains unverified in the fallback.

- [ ] **Step 11: Prepend the commit summary**

Add a `SUMMARY.md` entry with Change Type `Docs`; scope listing the changed documentation and issue #13; the single-source-of-truth rationale; actual results from Steps 7 through 10; and references to the new `TODO.md` entry and issue #13.

- [ ] **Step 12: Commit the synchronized documentation**

```bash
git add README.md docs/implementation-plan.md TODO.md SUMMARY.md docs/superpowers/specs/2026-12-12-versioned-changelog-design.md docs/superpowers/plans/2026-12-12-versioned-changelog.md
git commit -m "docs(release): require visible versioned changelog"
```

Expected: one atomic commit containing only the files above. Leave the new M9 acceptance box unchecked until the actual release workflow has produced and verified `v0.2.0`; the later M9 release work owns that final verification and the merge back to `develop`.
