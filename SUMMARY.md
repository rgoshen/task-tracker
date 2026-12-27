# Summary

## [2026-12-27 14:20] Commit Summary (ruff DTZ rules)

**Change Type:** Fix

**Scope:** lint

**Summary:** Selects the `DTZ` rules in both ruff configs and moves the pre-commit hook to ruff 0.17.8.

**Rationale:** Ruff 0.17 no longer enables them by default. Selecting them keeps the existing suppressions meaningful; deleting the comments would fail ruff 0.16, which CI still runs.

**Bugfix Context:** The project took its date rules from ruff's defaults, so an upgrade changed the lint policy.

**References:**

- `TODO.md`: Keep the `DTZ` rules under ruff 0.17
- Pull request 87

## [2026-12-27 13:50] Commit Summary (0.x minor updates)

**Change Type:** Fix

**Scope:** release

**Summary:** The Dependabot sweep treats a new minor of a `0.x` package as minor, and requires a new `Run locked ruff` check.

**Rationale:** The maintainer asked that only major updates wait for review. No CI job ran the ruff in `uv.lock`, so the old rule was the only thing between a breaking ruff and `develop`; the new job replaces it. A step in the pytest job was rejected: pull requests opened before it would have merged on their old green checks.

**Bugfix Context:** `level` returned `major` for any minor step under `0.x`, a definition the maintainer had not knowingly approved.

**References:**

- `TODO.md`: Merge `0.x` minor updates without review
- Pull requests 87 and 88

## [2026-12-27 12:15] Commit Summary (setup-uv jscpd)

**Change Type:** Fix

**Scope:** lint

**Summary:** Excludes the setup steps of the `package.yml` install job from `jscpd`.

**Rationale:** The steps repeat `tests.yml` at 49 tokens, one under the minimum. The `setup-uv` 10.4.2 SHA lexes as one token more, so the bump reported a duplicate it did not add. The other two jobs already exclude the same steps; raising the threshold would hide duplication in code.

**Bugfix Context:** `jscpd` counts tokens, and the number of tokens in a commit SHA depends on its characters.

**References:**

- `TODO.md`: Make Lint pass on the setup-uv 10.4.2 update
- Issue: GH-92

## [2026-12-27 11:50] Commit Summary (docs)

**Change Type:** Docs

**Scope:** lint

**Summary:** Records the new linter versions in `CLAUDE.md` and `AGENTS.md`, and gives the three entries below distinct headings.

**Rationale:** The documented check commands named the old `ruff`. Entries written in the same minute had identical headings, which markdownlint rejects.

**References:**

- `TODO.md`: Make Lint pass on super-linter 9.0.0
- Issue: GH-92

## [2026-12-27 11:46] Commit Summary (zizmor)

**Change Type:** Fix

**Scope:** lint

**Summary:** Suppresses `zizmor`'s `self-repository` audit on the four local reusable workflow calls.

**Rationale:** The suggested `$/` syntax is rejected by `actionlint` 1.7.12, which the same super-linter release runs. `./` still resolves to the caller's commit, so behavior is unchanged.

**References:**

- `TODO.md`: Make Lint pass on super-linter 9.0.0
- Issue: GH-92

## [2026-12-27 11:46] Commit Summary (jscpd)

**Change Type:** Fix

**Scope:** lint

**Summary:** Excludes `.claude/`, `SUMMARY.md`, and `TODO.md` from `jscpd`.

**Rationale:** `jscpd` 5.3.0 reads files that 5.0.10 skipped. The logs repeat one entry template by design, and `.claude/` is already excluded from super-linter. Raising the threshold would have hidden duplication in code.

**References:**

- `TODO.md`: Make Lint pass on super-linter 9.0.0
- Issue: GH-92

## [2026-12-27 11:46] Commit Summary (ruff)

**Change Type:** Fix

**Scope:** lint

**Summary:** Declares `target-version` in the CI Ruff config.

**Rationale:** Ruff does not infer it from `pyproject.toml` when the config is passed with `--config`. Ruff 0.16.8 then sorts `tomllib` as third-party.

**References:**

- `TODO.md`: Make Lint pass on super-linter 9.0.0
- Issue: GH-92

## [2026-12-26 00:18] Commit Summary

**Change Type:** Fix

**Scope:** lint

**Summary:** Wraps one more long specification line.

**Rationale:** markdownlint in CI allows 400 characters.

**References:**

- `TODO.md`: Dependabot automation
- Issue: GH-80 (review)

## [2026-12-26 00:16] Commit Summary

**Change Type:** Fix

**Scope:** lint

**Summary:** Wraps two long Markdown lines.

**Rationale:** markdownlint in CI allows 400 characters.

**References:**

- `TODO.md`: Dependabot automation
- Issue: GH-80 (review)

## [2026-12-26 00:12] Commit Summary

**Change Type:** Fix

**Scope:** lint

**Summary:** Spells out the regular expression flag.

**Rationale:** ruff rejects the short alias, and CI runs ruff.

**References:**

- `TODO.md`: Dependabot automation
- Issue: GH-80 (review)

## [2026-12-26 00:08] Commit Summary

**Change Type:** Fix

**Scope:** docs

**Summary:** Documents what holds the sweep, how to withdraw a release, and how to recover a stale formula.

**Rationale:** A maintainer needs these before the first live run.

**References:**

- `TODO.md`: Dependabot automation
- Issue: GH-80 (review)

## [2026-12-26 00:07] Commit Summary

**Change Type:** Fix

**Scope:** release

**Summary:** The sweep waits for unfinished and open releases, respects withdrawn tags and requested changes, checks version age, survives unreadable files and fork pull requests, and tests whatever it merges.

**Rationale:** Each was a way for the sweep to publish, block, or leave untested something it should not. A tag marks a withdrawal because it survives deleting the release and tag and reverting the formula.

**References:**

- `TODO.md`: Dependabot automation
- Issue: GH-80 (review)

## [2026-12-26 00:06] Commit Summary

**Change Type:** Fix

**Scope:** release

**Summary:** Builds the Windows executable on every change, and the release jobs restore no cache.

**Rationale:** A Windows break surfaced only after the tag; a cache written by new dependency code reached the release build.

**References:**

- `TODO.md`: Dependabot automation
- Issue: GH-80 (review)

## [2026-12-26 00:05] Commit Summary

**Change Type:** Fix

**Scope:** deps

**Summary:** Declares `pyinstaller-hooks-contrib` in the `native` group. Locked versions are unchanged.

**Rationale:** Version updates cover only declared dependencies, so Dependabot never proposed it.

**References:**

- `TODO.md`: Dependabot automation
- Issue: GH-80 (review)

## [2026-12-25 23:25] Commit Summary

**Change Type:** Fix

**Scope:** release

**Summary:** Removes the dispatched branch naming check and the checked push built on it. Bots push and merge with plain `git` and `gh`. `release.yml` is back to its `develop` version.

**Rationale:** A `workflow_dispatch` run does not satisfy a required check. The maintainer chose to stop requiring `Branch Naming` rather than have the workflow post its own status or add a GitHub App key.

**Bugfix Context:** Both rulesets required the check with no bypass, so bot commits could not reach `main` or `develop`. Removing the requirement is the maintainer's step, outside this repository.

**References:**

- `TODO.md`: Dependabot automation

## [2026-12-25 22:55] Commit Summary

**Change Type:** Chore

**Scope:** lint

**Summary:** Accepts pylint's attribute count on the sweep test's fake, with the reason beside it.

**Rationale:** The fake holds the state each test sets or reads; splitting it would only move it.

**References:**

- `TODO.md`: Dependabot automation

## [2026-12-25 22:50] Commit Summary

**Change Type:** Fix

**Scope:** release

**Summary:** Fixes from the branch review. A release is held when other unreleased work is waiting or `develop` lacks commits on `main`; `develop` is fast-forwarded first. A tagged but unpublished version is published. Security updates merge in the run that retargets them. A red check on any run holds a merge. Jobs that write restore no dependency cache. `0.x` minors no longer block the tooling group.

**Rationale:** The sweep releases everything since the last tag, not only what `develop` adds to `main`, so it must look at that whole range.

**Bugfix Context:** The review also found that checks from a dispatched run do not satisfy a required check, confirmed in GitHub's documentation. That is not fixed here.

**References:**

- `TODO.md`: Dependabot automation

## [2026-12-25 22:35] Commit Summary

**Change Type:** CI

**Scope:** release

**Summary:** The sweep verifies packaging only after tests pass, the identical setup steps in `package.yml` are marked as an accepted duplicate, and one plan table is realigned.

**Rationale:** The duplicate-code check in CI allows no clones. Running packaging after tests also saves four runners when tests fail.

**References:**

- `TODO.md`: Dependabot automation

## [2026-12-25 22:25] Commit Summary

**Change Type:** Chore

**Scope:** lint

**Summary:** Fixes what the super-linter image reported on the branch: Markdown line length and table style, spelling and terminology, pylint docstrings and return counts, a mypy typing error in a test, and YAML formatting.

**Rationale:** CI runs this image, and local hooks do not cover these linters.

**References:**

- `TODO.md`: Dependabot automation

## [2026-12-25 22:10] Commit Summary

**Change Type:** CI

**Scope:** deps

**Summary:** Adds `.github/dependabot.yml` with a 7 day wait, and documents what merges alone and what waits.

**Rationale:** Majors always require human review. GitHub Actions updates are proposed but merged by hand, because the workflow token cannot change workflow files.

**References:**

- `TODO.md`: Dependabot automation, task 6

## [2026-12-25 22:00] Commit Summary

**Change Type:** Feature

**Scope:** release

**Summary:** `dependabot-sweep.yml` runs daily: merge, plan, verify the merged `develop`, promote or release.

**Rationale:** One run avoids relying on events that a `GITHUB_TOKEN` merge never raises. Jobs that hold a write token install no dependency.

**References:**

- `TODO.md`: Dependabot automation, task 5

## [2026-12-25 21:55] Commit Summary

**Change Type:** CI

**Scope:** release

**Summary:** The tests and packaging workflows can be called on a chosen commit.

**Rationale:** The sweep must verify the merged `develop`; a bot merge starts no workflow. Each has its own concurrency group so two calls do not cancel each other.

**References:**

- `TODO.md`: Dependabot automation, task 4

## [2026-12-25 21:50] Commit Summary

**Change Type:** Feature

**Scope:** release

**Summary:** `scripts/dependabot_sweep.py` merges eligible updates, retargets security updates, promotes `develop` through a checked pull request, and releases and tags when a shipped dependency changed.

**Rationale:** Every step reads the repository as it stands, so a failed run is finished by the next one. Tests use real Git repositories and fake only `gh` and the two shell scripts.

**References:**

- `TODO.md`: Dependabot automation, task 3

## [2026-12-25 21:35] Commit Summary

**Change Type:** Feature

**Scope:** release

**Summary:** `scripts/dependabot_rules.py` decides which dependency updates merge unattended and which change what users download.

**Rationale:** Levels come from the old and new versions in `uv.lock`, because Dependabot's past commits carry no `update-type`. Anything unreadable is held.

**References:**

- `TODO.md`: Dependabot automation, task 2

## [2026-12-25 21:25] Commit Summary

**Change Type:** Fix

**Scope:** release

**Summary:** `release.yml` pushes the Homebrew formula commit through `scripts/push-checked.sh`, which gets the `Branch Naming` check to pass on the commit before pushing it to `main` or `develop`.

**Rationale:** Both branches require the check on every pushed commit, and a commit made in a workflow has none. Adding a ruleset bypass was rejected because it needs a settings change.

**Bugfix Context:** The rulesets were last updated after the v0.7.0 formula push, so the next release was expected to fail at that step. Not reproduced against GitHub.

**References:**

- `TODO.md`: Dependabot automation, task 1

## [2026-12-25 21:15] Commit Summary

**Change Type:** Docs

**Scope:** release

**Summary:** Implementation plan for Dependabot automation in six tasks, the bot push fix first. The design now records the seven day wait on all ecosystems, that majors always need review, and Python for the decision rules.

**Rationale:** The push fix stands alone because the next release needs it. Rules that parse TOML are clearer and better tested in Python than in Bash.

**References:**

- `TODO.md`: Dependabot automation
- Plan: `docs/superpowers/plans/2026-12-25-dependabot-automation.md`

## [2026-12-25 21:00] Commit Summary

**Change Type:** Docs

**Scope:** release

**Summary:** Design for Dependabot automation: a daily job merges green minor and patch updates into `develop`, promotes `main` when only dependency updates differ, and releases when a shipped dependency changed. Majors and GitHub Actions updates stay manual.

**Rationale:** One run avoids the rule that `GITHUB_TOKEN` events start no workflows, and needs no new secret or ruleset change. GitHub native auto-merge and a GitHub App token were rejected. The design also records that `release.yml`'s direct formula push is expected to fail under the current rulesets.

**References:**

- `TODO.md`: Dependabot automation
- Spec: `docs/superpowers/specs/2026-12-25-dependabot-automation-design.md`

## [2026-12-25 20:03] Commit Summary

**Change Type:** CI

**Scope:** release

**Summary:** The review round's ten findings, all fixed. The cut now guards its preconditions — the base must contain `main` (a diverged base re-computes a shipped version) and stops when the current version is untagged (re-runs used to double-bump: 0.7.1 then 0.7.2, reproduced by the reviewer) — adopts an existing open pull request instead of failing on a duplicate,
warns hotfix cuts when a `release/*` pull request is open, and starts the Branch Naming check itself via a new `workflow_dispatch` trigger, because a `GITHUB_TOKEN`-created pull request's runs are approval-required and that check is required on `main`.
The merge workflow checks out the pull request's merge commit SHA (not `main` as it stands), scans before tagging — an existing tag with unreleased feat/fix/breaking commits fails with the recovery, one with nothing skips cleanly as the old flow did for docs/ci-only hotfix merges — and scans after the cut's bump so post-cut review fixes fail loudly instead of shipping unrecorded.
`README.md` gains a "Recovering a release cut" section and names the dispatch branch; `CLAUDE.md` matches. Two claims of mine are corrected in the PR body: the #77 pushback's mechanism and "hotfixes had no automated path at all" (the old workflow did automate hotfix merges).

**Rationale:** Every finding came with a reproduction or a mechanism the reviewer verified; each is fixed at the source with a structural test written failing first, and the two wrong claims are corrected rather than defended.
The dispatch fix keeps "merging is the approval" true without a hand click, which the documented approval-required state would otherwise force on every release.

**References:** PR #78 review threads (10 comments, all resolved with the fix); GitHub docs on `GITHUB_TOKEN` approval-required pull_request runs; PR body's transition commitment (develop→main sync before any cut).

## [2026-12-25 18:21] Commit Summary

**Change Type:** Chore

**Scope:** lint

**Summary:** The super-linter image repro (exit 0 after three fix rounds) needed three pieces of configuration and some terminology surgery. `cut-release.yml`'s `base_ref` input carries a `checkov:skip=CKV_GHA_7` with its reason beside it — a dispatch input is the approved design, and the Validate step restricts it before anything lands.
`.github/linters/.jscpd.json` adds `**/docs/superpowers/**` to the image's own defaults: planning docs quote implemented code by design, and duplication detection targets source files.
A root `biome.json` aligns biome's JSON formatter with the repository's prettier convention (two spaces) — the repository's first `.json` file exposed that the two formatters' defaults conflict (tabs versus spaces), and aligning them beats hiding the file from either.
Twenty-six textlint terminology findings across the spec, this file, and the plan are fixed (`repo`→`repository`, `bash`/`git`→`Bash`/`Git`, `id`→`ID`, `TODO.md`/`README.md` into code spans per the files' own precedent, quoted `semver`/`regex` into code spans, `Bug Fix Context`→`Bugfix Context`), and prettier 3.8.4 (the image's version) reformatted the plan.

**Rationale:** The repro is the pre-push gate the repository's history established after #73 — CI caught there what local checks missed — so every finding is fixed at the source rather than excluded, except the jscpd ignore, which encodes a real distinction: design docs quote code, source files do not duplicate it.

**References:** Plan Task 5 Step 2 (the repro gate); super-linter v8.7.0 image; repro rounds 1–3 outputs.

## [2026-12-25 17:55] Commit Summary

**Change Type:** Fix

**Scope:** files

**Summary:** Pre-commit's `Fix End of Files` hook added the missing trailing newline to `cut-release.yml`, the redesign plan, and the redesign spec — three files written during this work that ended without one. No content changed; the fixer's own output.

**Rationale:** The hook is part of the repo's gate and super-linter's prettier also wants a final newline, so leaving these red would fail CI. Committed as its own fix rather than folded into a feature commit, per the plan's "a fix commit only if verification finds one."

**References:** Plan Task 5 Step 1 (full gates); pre-commit `Fix End of Files`.

## [2026-12-25 17:53] Commit Summary

**Change Type:** Docs

**Scope:** release

**Summary:** The docs now describe the cut-carries-the-bump flow: README's maintainer steps say the cut commits the version and changelog to the release branch and the merge reads and tags it, with a new hotfix paragraph (`base_ref`, cut from current `main`, the over-count rule);
CONTRIBUTING says the cut commits the version and names the `base_ref` hotfix path; CLAUDE.md's release-automation section gains the `cut-release.yml` bullet and rewrites the `version-bump.yml` bullet to read-not-compute;
the M11 Decided block in `docs/implementation-plan.md` gets a dated Amended note (original wording kept, M14 precedent); `TODO.md` records the fix.

**Rationale:** The mechanism changed in Tasks 2–3, so every doc that described bump-on-merge would now mislead a maintainer or an agent; each is updated to match the workflows as they now are.

**References:** Spec `docs/superpowers/specs/2026-12-25-release-cut-redesign-design.md`; plan Task 4; Tasks 2–3 (the workflows these describe).

## [2026-12-25 17:46] Commit Summary

**Change Type:** CI

**Scope:** version-bump

**Summary:** `version-bump.yml` no longer re-runs the bump script at merge. It now reads the version from the checked-out `main` with `uv version --short`, fails loudly if that tag already exists (a release-shaped PR merged without its cut), tags the merge commit, and calls `release.yml` — the same path for `release/*` and `hotfix/*` heads.
Two structural tests pin the read-not-compute behavior and the tag guard; the job's `contents: write` comment now says what it is for (pushing the tag), since nothing is committed or pushed to `main` here anymore.

**Rationale:** The feat/fix commits the script scans are still in main's history after the merge, so re-running it would double-bump. The cut already wrote the real bump; the merge's job is to verify and tag, not to recompute.

**References:** Spec `docs/superpowers/specs/2026-12-25-release-cut-redesign-design.md`; plan Task 3; Task 2's cut commit (the bump this reads).

## [2026-12-25 17:43] Commit Summary

**Change Type:** CI

**Scope:** cut-release

**Summary:** The cut now carries the bump: `cut-release.yml` gains a `base_ref` dispatch input (default `develop`, validated to `develop` or `hotfix/*` before anything lands), keeps the script's edits instead of discarding them, and commits them as `chore(release): v$VERSION` under the bot identity
— a new `release/<semver>` branch for develop cuts, the maintainer's own `hotfix/*` branch (plain fast-forward) for hotfix cuts. The PR opens against that head, so it always shows a genuine diff; #76's empty-commit workaround is removed.
Three structural tests replace the synced-main pin; the plan's test name lost a hyphen (invalid in a Python identifier).

**Rationale:** The v0.7.0 cut proved the gap — a bump written only at merge left the release PR with no diff when main was already synced, and a maintainer finished it by hand. Moving the commit to cut time makes the PR the approval artifact it was always meant to be, and one mechanism now serves both release and hotfix cuts.

**Bugfix Context:** Supersedes PR #76's empty-commit workaround, which masked the missing diff rather than removing it.

**References:** Spec `docs/superpowers/specs/2026-12-25-release-cut-redesign-design.md`; plan `docs/superpowers/plans/2026-12-25-release-cut-redesign.md` Task 2; PR #76 (the mechanism removed).

## [2026-12-25 17:27] Commit Summary

**Change Type:** Docs

**Scope:** implementation plan — release cut redesign

**Summary:** The spec now has a task-by-task plan: integrate develop, rewrite the two workflows test-first with structural pins, document the flow across README/CONTRIBUTING/CLAUDE/implementation-plan, then verify with the full gates and the exact super-linter image before a PR. Every builder judgment call is pinned — step names, commit message, tag target, PR text, hotfix push.

**Rationale:** Release automation mistakes are expensive, so the plan fixes the exact strings the structural tests pin and the exact commands each step runs; the Review Focus names the five failure modes the spec implies and the test that pins each.

**References:** Spec: `docs/superpowers/specs/2026-12-25-release-cut-redesign-design.md`; PR #76 (the mechanism this supersedes); PR #77 (Branch Naming, now required on both rulesets).

## [2026-12-25 16:54] Commit Summary

**Change Type:** CI

**Scope:** branch naming — Dependabot's own branches

**Summary:** Review on #77 flagged that the pattern rejects every Dependabot branch, so Dependabot PRs would fail the check once it is required. The pattern now allows `dependabot/<ecosystem>/...` — the branches Dependabot's own app names — with samples on both sides of the test, and both docs name the exemption.

**Rationale:** The exemption is for a tool's own naming, not a wider human convention; the check still enforces the documented prefixes everywhere else, and Dependabot is a named principle of the repo's dependency policy.

**References:** `TODO.md`: Enforce the branch naming convention in CI; the PR #77 review thread.

## [2026-12-25 16:14] Commit Summary

**Change Type:** CI

**Scope:** branch naming enforcement

**Summary:** CONTRIBUTING.md documents the branch convention; nothing enforced it. A Branch Naming workflow now checks every branch push and PR against one pattern taken from the docs (`main`, `develop`, `feature/`/`hotfix/`/`bugfix/` slugs, `release/` exact SemVer). The owner chose a hard gate: once merged and run, the check becomes required on both protected rulesets.

**Rationale:** CI is the repo's enforcement mechanism for everything else — tests, lint, release gating — and the pattern lives in one place, extracted and exercised by a test written failing first.

**References:** `TODO.md`: Enforce the branch naming convention in CI; CONTRIBUTING.md "Branches and commits"; the AGENTS.md GitFlow line.

## [2026-12-25 16:06] Commit Summary

**Change Type:** Docs

**Scope:** design spec — builder-check answers

**Summary:** A reviewer raised three questions; the doc answers all: `base_ref` validation (accepts `develop` or `hotfix/*`; rejects `main`, `bugfix/*`, anything else), hotfix cuts carrying synced-but-untagged content (today's scan semantics, visible in the PR changelog), and a widened docs list (CONTRIBUTING.md, an implementation-plan superseding note). Five over-length lines wrapped.

**Rationale:** Every answer follows from constraints the spec already stated or from repository files; the three judgment calls are flagged in the handoff message for the owner to veto while reading.

**References:** `TODO.md`: entry comes with the implementation; PR #75, PR #76; the failed cut run 51846608893.

## [2026-12-25 15:40] Commit Summary

**Change Type:** Docs

**Scope:** design spec — release cut redesign (the bump moves to the cut)

**Summary:** The v0.7.0 cut proved a synced `main` makes the release PR empty; #76 papered over it with an empty commit. The owner chose the standard shape: the cut commits a real bump to the release branch, the PR always has a diff, and merge verifies and tags instead of bumping again. Hotfixes unify via a `base_ref` input; #76's mechanism goes.

**Rationale:** The release-please-style shape keeps the approval model intact (merge is the approval), lets the maintainer review exactly what ships, and removes the empty-diff failure class instead of patching the case.

**References:** PR #75, PR #76, the failed cut run 51846608893; `TODO.md` entry comes with the implementation.

## [2026-12-25 14:17] Commit Summary

**Change Type:** Fix

**Scope:** cut-release workflow — the synced-main cut case

**Summary:** The v0.7.0 cut proved the gap: a sync merged first leaves the release branch with no commits ahead of `main`, and GitHub refuses an empty pull request. The step now fetches `origin/main` and, when nothing is ahead, adds one `--allow-empty` commit before pushing; bump, changelog, tag, and publish stay automation-owned on merge. A structural test pins the logic, written failing first.

**Rationale:** Codifying the manual workaround keeps the documented flow order-independent — sync-then-cut and cut-then-sync both work — and the empty commit touches no content, so the release automation still owns everything it owns today.

**References:** `TODO.md`: Cut Release when main is already synced; the failed cut run; PR #75.

## [2026-12-25 13:32] Commit Summary

**Change Type:** Docs

**Scope:** M16 integration — document the filter and JSON interaction (issues #61, #62)

**Summary:** The merge integration makes the two features meet, so the docs say so: README.md and the user guide note that the M15 filters narrow the selection before `--json` renders, CLAUDE.md's M16 paragraph says the same, and the implementation-plan M16 record checks off the deferred parity item with its evidence, notes #61 landed with PR #73, and supersedes the deferral bullet in place.

**Rationale:** A deferred check stays honest only while the record shows it was run: the acceptance item flips to done with the test that proves it, and the superseded wording follows the repository's precedent of annotating rather than rewriting.

**References:** `TODO.md`: M16 JSON output (plan); [issue #62](https://github.com/rgoshen/task-tracker/issues/62); [issue #61](https://github.com/rgoshen/task-tracker/issues/61).

## [2026-12-25 13:28] Commit Summary

**Change Type:** Test

**Scope:** M16 integration — #61/#62 parity through the combined parser (issues #61, #62)

**Summary:** The deferred #61/#62 parity check now runs: parametrized comparisons of `list <filter> --json` IDs against the same argv's table rows — matching filter with `--all`, DONE selection, done-only scopes, description hit — plus a no-match query that must parse as `[]`. Mutation-verified: serializing pre-split matches fails two cases.

**Rationale:** The parity check is where both features meet, so the pin lives in the filter test module beside the fixture and the scope wording it verifies; comparing against the table's own rows keeps the claim independent of any second ordering implementation.

**References:** `TODO.md`: M16 JSON output (plan); [issue #62](https://github.com/rgoshen/task-tracker/issues/62); [issue #61](https://github.com/rgoshen/task-tracker/issues/61).

## [2026-12-25 12:04] Commit Summary

**Change Type:** Fix

**Scope:** `cli` (`src/task_tracker/cli.py`, `tests/test_cli_list_filters.py`, `README.md`, `docs/user-guide.md`, `docs/implementation-plan.md`, `CLAUDE.md`)

**Summary:**
Address the maintainer's review on PR #73: a filtered `list` said `No matching tasks in <path>`
when the file held a matching task that was done, so someone checking whether a task exists was
told it does not — `list --search taxes --all` found it. The no-match line now names the scope:
`No matching tasks in <path>` when nothing matched, `No matching current tasks in <path>` when the
matches are all done tasks the plain scope hides. `shown` empty with `tasks` non-empty is exactly
that case, because `--all` or `--status DONE` would have shown the matches. Both lines exit 0; the
no-filter messages stay byte for byte. The code comment is corrected (it claimed #61 pinned the
wording; the acceptance criterion says "a clear line such as"), the one test assertion the reviewer
identified changes, and README.md, the user guide, the implementation-plan M15 acceptance and
message-rule bullets, and CLAUDE.md describe the two lines. Issue #61 and the pull-request body
record the decision. The archived execution plan and the `TODO.md` entry keep their as-planned
wording, per the repository's superseded-entry precedent.

**Rationale:**
The reviewer reproduced the behavior on a scratch copy and proposed the exact one-line fix; it was
verified against every branch before implementing — the scope branch is unreachable with `--all` or
`--status DONE`, and `--status TO_DO` over done-only tasks still says "No matching tasks" because
the filter itself excluded them, so nothing matched at all. The message wording had been deferred
to the owner at the final branch review; this review settles it.

**Verification:**
RED watched: the updated assertion failed with the old line at `tests/test_cli_list_filters.py:163`.
GREEN: 674 passed, 2 skipped. Real CLI: plain `--search taxes` over a done "File taxes" prints
`No matching current tasks in <path>` with exit 0 and `--all` finds it; `--search zzz` and the
no-filter messages are unchanged. ruff and pyright clean; black 26.5.1, flake8 7.3.0, isort 8.0.1,
pylint 4.0.6 (10.00/10), and mypy 2.1.0 clean on the 39 files; markdownlint 0.49.0, Prettier 3.8.4,
codespell 2.4.2, textlint 15.7.1 (in-image), and pre-commit `--all-files` pass on the changed
Markdown; three self-inflicted MD013 lines wrapped at sentence boundaries.

**References:**

- PR #73 review comment on `src/task_tracker/cli.py`
- Issue: #61
- `TODO.md`: Feature: M15 filter and search in list (plan)

## [2026-12-25 01:02] Commit Summary

**Change Type:** Docs

**Scope:** `SUMMARY.md` — lint findings on the previous entry

**Summary:** The 00:53 entry's Summary line ran 410 characters and spelled `ids` lowercase; CI's Markdown lint (MD013, 400 limit) and the textlint terminology rule each flagged that line. It is rewritten under the limit with the term capitalized, and the exact super-linter v8.7.0 image with the workflow's exclusions is green again.

**Rationale:** A record about a lint fix should not itself fail the linter; the rewrite keeps the entry's meaning and drops the parenthetical the limit no longer leaves room for.

**References:** [PR #72](https://github.com/rgoshen/task-tracker/pull/72); issue #62.

## [2026-12-25 00:53] Commit Summary

**Change Type:** Test

**Scope:** M16 CI lint fix — super-linter findings on PR #72 (issue #62)

**Summary:** Lint failed on two findings: jscpd cloned the two JSON `show` tests onto the existing ones; pylint flagged the single-method sink double and a raw `Popen`. The variants fold into the existing tests by parametrization, the sink carries an inline suppression with its reason, and the `Popen` a `with`. The exact super-linter v8.7.0 image with the workflow's exclusions: exit 0.

**Rationale:** The repo's recorded policy fixes duplication at the source instead of configuring jscpd away (the M11 precedent); parametrizing keeps the plan's coverage — the same 656 cases — and the suppression follows the file's inline-with-reason pattern.

**References:** `TODO.md`: M16 JSON output (plan); [issue #62](https://github.com/rgoshen/task-tracker/issues/62); PR #72.

## [2026-12-25 00:25] Commit Summary

**Change Type:** Docs

**Scope:** `cli` (`README.md`, `docs/user-guide.md`, `src/task_tracker/cli.py` comment only)

**Summary:**
Apply the final whole-branch review's fixes, with no behavior change. The reviewer's Important finding:
a plain filtered `list` covers the current tasks only, so a done task that matches a filter is silently
hidden behind `No matching tasks in <path>` — and neither document said so, while both said
`--search ""` "matches every task". README.md's filter bullet now states the scope twice (the bullet head
and the no-match line), the user guide's "Narrow the list" section says it beside `--search ""` and beside
the no-match line, and the `_list` comment that claimed "current tasks" would mislead now says what the
message is (#61 pins its wording) and points at the documents that give the scope. The review's Minor 3,
re-graded Important by effect, is fixed in the same pass: the README.md command-reference example ran
`list --due-before 2099-01-15` against a task due exactly `2099-01-15`, so the example printed the no-match
line about the exclusive bound documented three lines below it; the bound is now `2099-02-01`, as the user
guide uses.

**Rationale:**
The reviewer's "better" option — printing `No matching current tasks in <path>` in the plain scope —
contradicts the plan's pinned message and issue #61's acceptance line, so the documentation fix is the
boundary of this branch and the message-wording decision is deferred to the owner; it is raised in the
pull request's reviewer notes. Every declined-to-judge item and the four deferred minors are ruled on in
the execution ledger, and the rulings are collected in the hand-off message.

**Verification:**
No behavior changed: the suite is the same 674 passed, 2 skipped, 100% coverage; ruff check, ruff format,
and pyright (0 errors) clean. One self-inflicted MD013 line (user-guide paragraph, 447 characters) wrapped
at sentence boundaries. markdownlint 0.49.0, Prettier 3.8.4, codespell 2.4.2, and textlint 15.7.1
(in-image, absolute mount) pass on both documents. Real CLI in a fresh directory: `list --due-before
2099-02-01` shows the task added `--due 2099-01-15`; plain `list --search taxes` over a done "File taxes"
prints `No matching tasks in <path>` with exit 0 and `--search taxes --all` finds it — exactly the
documented scope.

**References:**

- `TODO.md`: Feature: M15 filter and search in list (plan)
- Issue: #61
- Plan: `docs/superpowers/plans/2026-12-24-m15-filter-and-search.md`, Task 4 final review fix pass

## [2026-12-24 23:55] Commit Summary

**Change Type:** Test

**Scope:** M16 final-review fix — null-date pin for JSON output (issue #62)

**Summary:** Final review found no JSON test pinned `due`/`date_completed` as `null`, so a CLI-side drift (e.g. `""`) would pass the suite while breaking the documented contract. The new test pins both keys on an open and a done task, verified by mutation: the suite stayed green with null→"" injected in `_list`, the test failed, and it passes after revert.

**Rationale:** The plan tests the public schema independently of storage; the file format pinned null in storage, but the CLI-facing representation needed its own pin. The mutation proves the pin catches the regression the reviewer described.

**References:** `TODO.md`: M16 JSON output (plan); [issue #62](https://github.com/rgoshen/task-tracker/issues/62).

## [2026-12-24 23:50] Commit Summary

**Change Type:** Docs

**Scope:** documentation (`README.md`, `TODO.md`, `SUMMARY.md`, `docs/implementation-plan.md`, `docs/superpowers/plans/2026-12-24-m15-filter-and-search.md`)

**Summary:**
Resolve the Markdown findings of the pinned Super-Linter v8.7.0 run. textlint terminology: bare `README`
becomes `README.md` in `SUMMARY.md` and the M15 `TODO.md` entry, `repo` becomes `repository` in
`SUMMARY.md`, `regex` becomes `regular expression` in the M15 milestone record and in the plan, and `ids`
becomes `IDs` in the plan. jscpd duplication: the usage-block filter tour keeps `--priority`, `--search`,
and the combined example while the command reference carries all five, and the plan's quoted fixture fence
is retagged from `python` to `text` so the duplication scanner does not count the plan's documentation
quote against the test file that implements it — the M13 and M14 plans carry no `python` fences.

**Rationale:**
Terminology wording follows the rule's own suggestions; no configuration was weakened. The plan's
instructions and values are unchanged by the retag — it quotes the fixture the tests must seed, and M13's
and M14's plans established the no-`python`-fence pattern this closes. The usage block is a quick tour, so
three filter examples there plus the full set in the command reference still answers the plan's
"filter examples to the usage and command-reference blocks". This entry also corrects the record: the
23:05 entry's textlint claim was invalid — the in-image runs mounted the session's default working
directory (the main checkout, on `develop`), not this worktree, so they linted the clean `develop` tree.
The corrected runs mount the worktree by absolute path, and the copy-based full image run is what found
these six terminology errors and three clones.

**Verification:**
markdownlint 0.49.0 (repository config), Prettier 3.8.4, codespell 2.4.2, and textlint 15.7.1 from the
Super-Linter v8.7.0 image with its bundled terminology config all pass on every changed file, the worktree
mounted at an absolute path; jscpd 5.0.10 on a clean snapshot of the tracked files reports no duplicates
(threshold 0). The Python findings are resolved in the preceding test commit.

**References:**

- `TODO.md`: Feature: M15 filter and search in list (plan)
- Issue: #61
- Plan: `docs/superpowers/plans/2026-12-24-m15-filter-and-search.md`, Task 4 Step 1

## [2026-12-24 23:40] Commit Summary

**Change Type:** Test

**Scope:** `cli` (`tests/helpers.py`, `tests/test_cli_add.py`, `tests/test_cli_list_filters.py`)

**Summary:**
Resolve the Python findings of the pinned Super-Linter v8.7.0 run: pylint R0801 (duplicate code) and
W0613 (unused argument), and the jscpd Python clone pair. The M4 top-level-help test and the new M15
filters test shared a twelve-line body; `_top_level_subcommand_line` in `tests/helpers.py` now carries the
wide-terminal, exit-0, and line-selection steps, following `_assert_name_and_enum_help`. The two parametrized
filter tests whose bodies jscpd flagged as identical share the module-local `_list_filter_case`. And
`test_list_ambiguous_abbreviation_exits_two` no longer requests the `project` fixture: parsing precedes any
file access, which is exactly what the test pins.

**Rationale:**
Test names, parametrizations, and every pinned behavior are unchanged — the suite is the same 674 tests. The
repository has precedent for both patterns: `_assert_name_and_enum_help` is the same extraction, and
`test(cli): share the version-error assertion` did the same for the version tests. Dropping the unused
fixture also removes a misleading suggestion that the test touches a file; it does not.

**Verification:**
RED was the pinned Super-Linter run: pylint 9.99/10 with R0801 + W0613, jscpd 0.3% over a 0.0% threshold.
GREEN: `tests/test_cli_list_filters.py` plus the whole suite 674 passed, 2 skipped; ruff check and format
clean; pyright 0 errors; pylint 4.0.6 with the image's `.python-lint` on all 39 files from
`git ls-files -co --exclude-standard '*.py'` rates 10.00/10; the jscpd Python clone pair is gone (the two
Markdown clones are resolved in the documentation commit).

**References:**

- `TODO.md`: Feature: M15 filter and search in list (plan)
- Issue: #61
- Plan: `docs/superpowers/plans/2026-12-24-m15-filter-and-search.md`, Task 4 Step 1

## [2026-12-24 23:08] Commit Summary

**Change Type:** Docs

**Scope:** M16 Task 3 — document and verify the JSON interface (issue #62)

**Summary:** README.md gains a Machine-readable JSON output section — invocations, empty array, complete object, eleven fields, streams, ordering, compatibility — with pointers from the list/show bullets, feature 9, and an Options row. The user guide gains a working example, ARCHITECTURE.md the two output paths, the plan the M16 decisions. Examples verified against the real commands.

**Rationale:** The JSON shape is a stable interface for scripts, so it belongs in the product spec with the same care as the table; the milestone record keeps the decisions fresh and defers the #61 parity check rather than claiming it. Prose stays under the repo's 400-character markdownlint line limit.

**References:** `TODO.md`: M16 JSON output (plan); [issue #62](https://github.com/rgoshen/task-tracker/issues/62).

## [2026-12-24 23:05] Commit Summary

**Change Type:** Docs

**Scope:** documentation (`README.md`, `docs/user-guide.md`, `docs/implementation-plan.md`, `CLAUDE.md`, `ARCHITECTURE.md`, `AGENTS.md`) and issue #61

**Summary:**
M15 (issue #61), Task 3: every record now describes the four `list` filters. `README.md` gains the filter
examples in both example blocks, a filter bullet in the command reference (AND combination, exclusive
`--due-before` with undated tasks never matching, `casefold` substring search of name and description,
`--status DONE` implying `--all`, repeat-exits-2, the `No matching tasks in <path>` message, and the M14
`--search=-x` spelling rule), two options-table rows marked list-only, the extended scope prose (`-s`/`-S`
Shift pair, `--due` abbreviating `--due-before` on `list`), three new exit-code-2 cases, and feature 9 — the
command count stays seven. `docs/user-guide.md` gains a "Narrow the list" section and the three bad-value
cases. `docs/implementation-plan.md` gains `### M15. Filter and search in list (#61)` with the acceptance
boxes proven by Tasks 1–3 ticked, the four adopted issue proposals, the short-form rationale, the
`filter_tasks` placement and scope-agnosticism, the message rule, and the accepted default abbreviation; the
Global Constraints option line lists the M15 pairs. `CLAUDE.md` project state runs through M15 (nine
features, M0–M15, M15 #61); `ARCHITECTURE.md` names `filter_tasks` and the `list` filters (with `_Once`) and
keeps `list` among the read-only, lock-free commands; `AGENTS.md`'s milestone range is M0–M15. Issue #61:
the four open questions are replaced by the adopted decisions, the search criterion now reads "matches the
name or description, ignoring case", the plan is linked, every acceptance box is ticked, and the issue stays
open until the pull request merges.

**Rationale:**
The plan's Task 3 wording, applied record by record; historical milestone entries and the plan's original
"seven features" goal line are left as written, per the plan's "without rewriting historical milestones".
Three of my own edited lines broke the 400-character markdownlint limit (implementation-plan Global
Constraints bullet, user-guide exit-code bullet, README.md scope paragraph) and are wrapped at sentence or
clause boundaries — configuration untouched. Prettier re-aligned the options table's Short column by one
space; its output is committed verbatim, as the repository treats Prettier as the gate.

**Verification:**
Documentation checks from the plan all flipped from exit 1 to exit 0 (`--due-before`/`--search`/`No matching
tasks` in README.md, `--due-before` in user-guide.md, `### M15.` in implementation-plan.md, `filter_tasks` in
ARCHITECTURE.md, `M15` in CLAUDE.md); no stale "eight features"/"M0–M14" claims remain; the changed files'
relative links resolve. Real CLI exercise in a fresh directory (`uv run --project` from the worktree):
`list --priority HIGH` showed only "Buy milk"; `list --status DONE` showed "File taxes" without `--all`;
`list --due-before 2099-01-16` showed only "Buy milk" (strict bound, undated done task excluded);
`list --search TRANSFER` found the description; `list --search buy --priority HIGH` showed "Buy milk";
`list --search zzz` printed `No matching tasks in <path>` with exit 0. Observed exit codes: every filter
command 0; `list --status BAD` 2 (`invalid choice`); `list --priority HIGH --priority LOW` 2 (`may be given
only once`); `cmp tasks.json before.json` identical — the reads and refusals wrote nothing. Markdown gates at
CI-faithful versions on all seven changed files: markdownlint 0.49.0 (repository config) pass; Prettier 3.8.4
pass; codespell 2.4.2 (uvx) and the super-linter v8.7.0 image's own codespell pass; textlint v15.7.1 from
the super-linter v8.7.0 image with its bundled terminology config passes — the rule verified non-vacuous by
probe (bare `README` and `Tradeoffs` flagged, exit 1).

**References:**

- `TODO.md`: Feature: M15 filter and search in list (plan)
- Issue: #61 (updated, open until the PR merges)
- Plan: `docs/superpowers/plans/2026-12-24-m15-filter-and-search.md`, Task 3

## [2026-12-24 22:38] Commit Summary

**Change Type:** Feature

**Scope:** M16 Task 2 — JSON output for `show` (issue #62)

**Summary:** `show ID --json` prints one task as a bare JSON object through the same encoder and record conversion `list --json` uses, branching only after a successful `find`, so the missing-ID error is unchanged. The DONE fixture is now shared, a round-trip test pins the record against literal values and the matching `list -a --json` element, and `add` refuses the flag.

**Rationale:** One task is one record, so the list's contract extends to `show` without a second serializer: shape (object vs array) is the only difference, and the shared `_json_document` keeps the wire format from drifting between the two commands. Error and parse-time contracts are re-pinned for the new flag rather than assumed, because scripts will rely on them staying identical.

**References:** `TODO.md`: M16 JSON output (plan); [issue #62](https://github.com/rgoshen/task-tracker/issues/62).

## [2026-12-24 22:35] Commit Summary

**Change Type:** Feature

**Scope:** `cli` (`src/task_tracker/cli.py`, `tests/test_cli_list_filters.py`)

**Summary:**
The one-line description of `list` in the top-level help now reads `list the current tasks (all tasks with --all;
filters narrow the list)`. It predated the M15 filters, so a reader of `task-tracker --help` had no way to learn
they exist without running `list --help`.

**Rationale:**
The M4 precedent (PR #28 review comment 1) made the same change to this line when `--all` was added: the one-line
description is the first thing a user reads, so it must not go stale. Test-first: the new test reads the
top-level help at COLUMNS=200 and failed on the old text (`filters` absent) before the string changed, and the
existing M4 test that pins `--all` in the same line stays green. The M4 phrase `list the current tasks (all tasks
with --all` is kept verbatim; `filters narrow the list` was chosen over the terser `filters narrow` so the
80-column wrap breaks after `filters` with a three-word continuation instead of a one-word orphan line, matching
how the `--global` and `--dir` descriptions already wrap. The full option help lives in `list --help`, which
Task 2 already pins.

**Verification:**
RED watched: `test_the_top_level_help_says_list_can_be_narrowed` failed with
`assert 'filters' in '    list                list the current tasks (all tasks with --all)'`. GREEN:
`tests/test_cli_list_filters.py` and `tests/test_cli_add.py` 64 passed; ruff check and format clean; the
rendered help inspected at COLUMNS=80 and COLUMNS=200.

**References:**

- `TODO.md`: Feature: M15 filter and search in list (plan)
- Issue: #61
- Plan: `docs/superpowers/plans/2026-12-24-m15-filter-and-search.md`, Task 3 (help-system ask from the owner)

## [2026-12-24 22:26] Commit Summary

**Change Type:** Feature

**Scope:** M16 Task 1 — JSON output for `list` (issue #62)

**Summary:** `list --json` prints the same selection as the table as one UTF-8 JSON array plus a newline; empty is `[]`, and reads change no file. Storage's private `_to_record` becomes the public `task_record`, shared by `save` and the CLI; the document goes out through stdout's binary buffer — or decoded, to a text-only stdout — with terminal-unsafe characters escaped as JSON `\uNNNN`.

**Rationale:** Selection happens exactly once and only the representation changes, so JSON ordering and `--all` semantics cannot diverge from the table. `ensure_ascii=False` matches the storage file's text-as-text rule, and `\uNNNN` (not `_escape`'s `\xNN`, which is invalid JSON) keeps the document parseable and terminal-safe. Tests pin the schema independently of `task_record`.

**References:** `TODO.md`: M16 JSON output (plan); [issue #62](https://github.com/rgoshen/task-tracker/issues/62).

## [2026-12-24 22:20] Commit Summary

**Change Type:** Feature

**Scope:** `cli` (`src/task_tracker/cli.py`, `tests/test_cli_list_filters.py`, `tests/test_cli_location.py`, `tests/test_cli_concurrency.py`, `tests/test_cli_errors.py`)

**Summary:**
M15 (issue #61), Task 2: the four `list` filters wired to Task 1's `filter_tasks`. `--priority`/`-p` and
`--status`/`-s` take a case-insensitive enum label through the existing `_enum_label` + canonical `choices`;
`--due-before`/`-D` reuses `_DUE_OPTION` (type `_due`, metavar `DATETIME`) with an exclusive-bound help;
`--search`/`-S` takes TEXT. A new `_Once` argparse action refuses a repeated filter with exit 2, even when
both values are identical; `--all` keeps its harmless repetition. `_list` filters first, then splits with the
unchanged `current_tasks`/`done_tasks`, so the usual order holds; `--status DONE` implies `--all`. With at
least one filter and nothing shown, the command prints exactly `No matching tasks in <path>` and exits 0;
the no-filter messages stay byte for byte. `list` takes no lock and never saves.

**Rationale:**
Short forms: `-p`/`-s` match `add`/`update`; `-D` reuses the `add --due`/`update --due` letter with the
option renamed to `--due-before`; `-S` is the only free Shift pair next to `-s` (both read-only). The
`_Once` action keeps "one value per filter" a parse-time refusal, so a bad value exits 2 before any file
access — pinned by the corrupt-file-plus-bad-value test. `--status DONE` implies `--all` per the issue
proposal, so it searches the done half instead of silently matching nothing. Default argparse abbreviation
stays: `--due` uniquely abbreviates `--due-before` on `list` (accepted, pinned); `--s` is ambiguous
(`--status`/`--search`) and exits 2 (pinned).

**Verification:**
RED watched: 45 failures across the four touched test modules, all for the expected reasons — argparse
rejects the new options (`unrecognized arguments`, exit 2 where 0 is expected, missing reason text on the
bad-value cases); no import or fixture errors. GREEN: the four modules 125 passed; the neighbors
(`test_cli_list.py`, `test_cli_output.py`, `test_cli_printable.py`, `test_architecture.py`) 161 passed;
ruff check, ruff format --check, and pyright clean.

**References:**

- `TODO.md`: Feature: M15 filter and search in list (plan)
- Issue: #61
- Plan: `docs/superpowers/plans/2026-12-24-m15-filter-and-search.md`, Task 2

## [2026-12-24 21:55] Commit Summary

**Change Type:** Feature

**Scope:** `task-list` (`src/task_tracker/domain/task_list.py`, `tests/test_task_list.py`)

**Summary:**
M15 (issue #61), Task 1: the pure domain rule `filter_tasks(tasks, *, priority, status, due_before, search)`.
It keeps the tasks matching every given filter, combined with AND, in input order, and never sorts — ordering
stays with `current_tasks`/`done_tasks`, which receive its output unchanged. Each `None` filter is absent.
`due_before` is exclusive and undated tasks never match it; `search` casefolds the needle once and tests
membership in the casefolded name or description, so `STRASSE` matches `Straße` and `""` matches everything.

**Rationale:**
The filter is scope-agnostic on purpose: which half of the list a command shows is `cli.py`'s decision, so the
rule answers only "which tasks match" and tests 1–8 pin order, the strict bound, casefold semantics, substring
matching with the text used as given, and AND across all four filters. Identity (`is`) compares the enums;
`casefold` was chosen over `lower` because `lower` leaves `ß` unfolded. No new import beyond the module's
existing `datetime`.

**Verification:**
RED watched: the module failed collection with `ImportError: cannot import name 'filter_tasks'` while the rest
of the suite stayed green (`--continue-on-collection-errors`: 607 passed). GREEN: `tests/test_task_list.py`
21 passed; ruff check, ruff format --check, and pyright clean on both files.

**References:**

- `TODO.md`: Feature: M15 filter and search in list (plan)
- Issue: #61
- Plan: `docs/superpowers/plans/2026-12-24-m15-filter-and-search.md`, Task 1

## [2026-12-24 21:26] Commit Summary

**Change Type:** Docs

**Scope:** `docs/superpowers/plans/2026-12-24-m15-filter-and-search.md`, `TODO.md`, `SUMMARY.md`

**Summary:**
Plan M15 (issue #61): `list --priority`, `--status`, `--due-before`, and `--search` filters, combined with AND.
The plan adds one pure rule, `filter_tasks`, to `domain/task_list.py`, four options and a repeat-refusing argparse
action to the `list` subparser, and the `No matching tasks in <path>` message when a filter matches nothing. A
dedicated documentation-sync task covers `README.md`, `docs/user-guide.md`, `docs/implementation-plan.md`,
`CLAUDE.md`, `ARCHITECTURE.md`, `AGENTS.md`, and issue #61. A separate agent ran the spec-gap-auditor skill: nine
findings (none Material, 3 Should-fix, 4 Minor, 2 Note), all accepted and closed in the plan's revision changelog.

**Rationale:**
The issue's own proposals answer its open questions: `--status DONE` implies `--all`; search reads descriptions too,
because #60 shipped in `v0.6.0`; options cannot repeat; `--due-before` is exclusive and no `--due-after` is built.
New decisions are recorded with rationale: short forms `-p`/`-s`/`-D`/`-S`, casefolded substring matching, empty
search matching everything, and filtering before the unchanged current/done split. The audit fixes make the
failing-first steps executable (collection-error RED, reason-specific bad-value assertions) and pin the documented
abbreviation and parse-order behavior.

**Verification:**
markdownlint 0.49.0 (repository config), Prettier 3.8.4, codespell 2.4.2, and pre-commit pass on the changed files.
The auditor verified helper signatures, the extended parametrizations, the M13 anchor, and the current CLI's exit
behavior empirically. No product code changes; the plan's tasks carry the test-first verification.

**References:**

- `TODO.md`: Feature: M15 filter and search in list (plan)
- Issue: #61

## [2026-12-24 21:18] Commit Summary

**Change Type:** Docs

**Scope:** M16 implementation plan and `TODO.md`

**Summary:** Plan machine-readable output for `list` and `show`. Include tests for complete UTF-8 writes, control escaping, text-only streams, and read-only access. Record how to verify filter parity when #61 is available.

**Rationale:** Scripts need stable records and ordering without reading the storage file. Sharing task selection with the table preserves ordering; separate wire-format tests protect the public interface when storage changes.

**References:** `TODO.md`: M16 JSON output (plan); [issue #62](https://github.com/rgoshen/task-tracker/issues/62).

## [2026-12-24 20:05] Commit Summary

**Change Type:** Docs

**Scope:** `docs/implementation-plan.md`, `SUMMARY.md`

**Summary:**
Capitalize the one word Super-Linter's terminology rule flagged in the M14 close paragraph: the Linux
runner OS name now starts with a capital letter, matching the document's other mentions.

**Rationale:**
The rule requires the capitalized form in prose; the two historical `ubuntu-latest` mentions are the CI
runner label inside a hyphenated compound, which the rule has never flagged.

**Verification:**
The single CI error mapped one to one onto this edit (`docs/implementation-plan.md` line 602), and
Prettier, markdownlint, and codespell still pass on the changed files.

**References:**

- `TODO.md`: Docs: Close M14 in the plan record
- PR #70

## [2026-12-24 20:01] Commit Summary

**Change Type:** Docs

**Scope:** `docs/implementation-plan.md`, `TODO.md`, `SUMMARY.md`

**Summary:**
Close M14 now that `v0.6.0` is published: replace the trailing line that still says issue #60 stays open
until the implementation pull request merges with a dated **Closed** paragraph, following the M13 pattern,
naming the release, what its first-dispatch run verified, and the issue's closure at the merge of #67.

**Rationale:**
The milestone record should not claim a pending state that ended two events ago; the M13 close is the
repository's established shape for this step, and no acceptance criterion or decision changes.

**Verification:**
Prettier 3.8.4, markdownlint 0.49.0, and codespell 2.4.2 pass on the changed files. The release facts
(clean first dispatch, four-platform builds, regenerated formula, Homebrew installs, the #67 merge, and
the #60 closure) come from the workflow runs and pull requests recorded above.

**References:**

- `TODO.md`: Docs: Close M14 in the plan record
- PR #67, PR #69

## [2026-12-24 19:28] Commit Summary

**Change Type:** Docs

**Scope:** `SUMMARY.md`

**Summary:**
Code-span the one phrase the terminology rule still flagged in the rationale above, so this entry passes
the same check it describes. A grep for the other flagged terms found no bare occurrences outside code
spans.

**Rationale:**
The rule exempts code spans but not quotation marks, and the previous entry quoted the phrase instead of
code-spanning it.

**Verification:**
Prettier 3.8.4, markdownlint 0.49.0, and codespell 2.4.2 pass on the file. The remaining Super-Linter
error mapped one to one onto this edit.

**References:**

- `TODO.md`: Docs: Add a contributing guide and refresh the agent docs
- PR #69

## [2026-12-24 19:20] Commit Summary

**Change Type:** Docs

**Scope:** `CONTRIBUTING.md`, `SUMMARY.md`

**Summary:**
Apply the three textlint terminology fixes Super-Linter reported on PR #69: wrap the filenames in the
summary Scope line in backticks like the earlier entries do, capitalize the Git link text, and write
"filenames" as one word.

**Rationale:**
The terminology rule flags bare `TODO`, lowercase `git`, and the two-word `file names`; backticks and the
correct spellings satisfy it without changing any meaning.

**Verification:**
Prettier 3.8.4, markdownlint 0.49.0, and codespell 2.4.2 pass on both files. The three CI errors map one
to one onto these edits, and the rest of Super-Linter already passed on the previous commit.

**References:**

- `TODO.md`: Docs: Add a contributing guide and refresh the agent docs
- PR #69

## [2026-12-24 19:06] Commit Summary

**Change Type:** Docs

**Scope:** `CONTRIBUTING.md`, `AGENTS.md`, `README.md`, `TODO.md`

**Summary:**
Add a contributing guide covering the development setup, the test-first and layer rules, the branch and
Conventional Commits workflow, the record-keeping rules, and how releases compute their version. Fix two
stale statements in `AGENTS.md`: the plan now pins milestones M0–M14, and the single-test example names
`tests/test_cli_show.py` because `tests/test_cli.py` no longer exists. Link the guide from the README's
developer section.

**Rationale:**
The guide is written from the repository's own conventions because the template folder the global
instructions reference is not on disk. The two `AGENTS.md` statements predate M11 and could mislead an
agent session into thinking the plan stops at M10. The commit type is `docs`, so `scripts/bump-version.sh`
ignores it and the change rides with the next release cut without affecting the version.

**Verification:**
Prettier 3.8.4, markdownlint 0.49.0 with the repository config, and codespell 2.4.2 pass on the changed
files. `scripts/bump-version.sh` reports nothing to release. No product code changed, so the test suite
and the coverage gate are unaffected.

**References:**

- `TODO.md`: Docs: Add a contributing guide and refresh the agent docs
- Branch: feature/contributing-guide

## [2026-12-24 18:19] Commit Summary

**Change Type:** Docs

**Scope:** M14 description input and review records

**Summary:**
Document that `--d` after `add` or `update`, and `--clear` after `update`, now exit 2 as ambiguous.
Explain how to enter a real line break, why `show` looks the same for a literal `\n`, and where command-line
argument limits apply. Correct the two earlier summary headings to the times of `719a2f2` and `f94bff6`.

**Rationale:**
The full due-date flags are unchanged. The program preserves description text, while the shell and operating
system can limit input size and `show` uses the shared terminal escaping.

**Verification:**
Reproduced all three ambiguous options and checked that literal and real line breaks stay distinct in
`tasks.json`. Ran the new multiline example and verified its `show` output and stored text.

**References:**

- `TODO.md`: Fix: Address M14 review comments
- PR #67

## [2026-12-24 18:18] Commit Summary

**Change Type:** Fix

**Scope:** CLI and task tests

**Summary:**
Give the four required timestamps in the `show` output test distinct stored values. Rename the test for missing
required fields and the shared output-test mark, and list all four ID command tests in the `BAD_ID_CASES` comment.

**Rationale:**
Distinct timestamps turn an accidental field swap into an observable output mismatch. The names now reflect
which fields `Task.restore` requires and which tests use the shared cases.

**Verification:**
In a scratch copy with the Created/Updated and Start/Stop values swapped, the old assertion passed and the
revised assertion failed. The unchanged product code passed all 190 focused tests.

**References:**

- `TODO.md`: Fix: Address M14 review comments
- PR #67

## [2026-12-24 17:58] Commit Summary

**Change Type:** Docs

**Scope:** `README.md`, `CLAUDE.md`, `docs/user-guide.md`, `docs/implementation-plan.md`

**Summary:**
Eight documentation accuracy fixes from the final whole-branch review, with no change to tests, runtime code, issue #60, or historical notes.
The leading-dash rule is now conditional: a value that looks like an option, such as `-x`, needs `--description=-x`, and a separate `-1` is accepted.
`show` is described as terminal-escaped display, with a literal `|` printed as `|` (the table alone uses `\x7c`).
The M14 record separates exact storage from escaped display.
The closed-stdout examples include `show`, which exits 0.
Legacy records are described as records with no `description` key.
CLAUDE.md now says eight features exist, and the exit-1 list names `show` and invalid UTF-8 descriptions clearly.
The `show` walkthrough's timestamps are marked as the time of the add, not the time `show` ran.

**Rationale:**
Each statement was checked on the real CLI before it was written:
`add -m -1` exits 0 while `--description -x` exits 2 and `--description=-x` exits 0;
`show` prints `Description: a|b` while `list` escapes `|` in the name cell;
`show` exits 0 with standard output closed; a description that is not valid UTF-8 exits 1.
The walkthrough is a sample, so its `Created`, `Updated`, `Start`, and `Stop` values are examples of the add-time output.

**Verification:**

- Real CLI checks listed above, in a fresh temp directory.
- Pinned markdownlint, Prettier, textlint, and codespell on the tracked Markdown outside `.claude/`, and pre-commit on the final staged state.

**References:**

- `TODO.md`: Feature: M14 task descriptions and show command
- Issue: GH-60

## [2026-12-24 17:55] Commit Summary

**Change Type:** Docs

**Scope:** `docs/user-guide.md`, `docs/implementation-plan.md`

**Summary:**
The user guide's `show 1` example showed "Pay rent", but the guide's first `add` creates task 1 as "Buy domain name", so a reader who follows the guide in order sees a different task. The first `add` now carries a description, and the `show 1` block is the real output for task 1. The M14 record's closing "Issue #60" mention is now a link to the issue.

**Rationale:**
The later examples already use the numbering of the first three additions: `done 1`, `update 2`, and `delete 3` (the dentist task). Giving task 1 the description keeps those examples and the `show 1` block coherent, without renumbering anything. The guide's `--description` example on task 2 is unchanged.

**Verification:**

- Before: in a fresh directory, the guide's first two `add` commands followed by `show 1` printed `Name: Buy domain name` and an empty `Description:`, exit 0.
- After: the guide's sequence in a fresh directory: the three `add` commands exit 0 with IDs 1, 2, and 3;
  `show 1` prints `Name: Buy domain name` and `Description: Register it with the registrar`;
  `show 2` prints `Pay rent`, its description, due date, and HIGH priority; `show 99` exits 1 with `task-tracker: error: No task with ID 99`; the `done` and `update` examples and `delete 3` produce the lines the guide shows.
- The guide's `show 1` block matches the real output for task 1 line for line, with the timestamps masked (a script compared the two).
- Timestamps in the block are marked as examples in the text.

**References:**

- `TODO.md`: Feature: M14 task descriptions and show command
- Issue: GH-60

## [2026-12-24 17:50] Commit Summary

**Change Type:** Docs

**Scope:** `README.md`, `docs/user-guide.md`, `docs/implementation-plan.md`, `CLAUDE.md`, `ARCHITECTURE.md`, and issue #60

**Summary:**
Documents `--description`/`-m` on `add` and `update`, the long-only `--clear-description`, the read-only `show ID`, and the legacy-record default in `README.md`, the user guide, the M14 milestone record, CLAUDE.md, and ARCHITECTURE.md. Issue #60 replaces its open questions with the four decisions, ticks the six criteria the tests and real CLI runs prove, and stays open until the pull request merges.

**Rationale:**
The plan keeps its historical M5 wording, and M14 supersedes its no-description note, so the milestone record stays accurate. The option table names `--clear-description` as the one long-only option. Example output comes from real runs, not from the design: the `show` block, an empty description printed as `Description:` and one space, and the exit 2 and exit 1 errors.
`README.md` also notes that a value beginning with `-` needs `--description=VALUE`, because argparse otherwise rejects it with exit 2.

**Verification:**

- Documentation RED before edits: all five Step 1 checks exited 1. GREEN after edits: all five exit 0.
- Real CLI, fresh temp root, `uv run --project`: `add -m` with a two-line text exits 0 and `show 1` prints `Description: First line\nSecond line`;
  `list` prints six columns; `update --description` with the same text prints `No change` and `cmp` proves the file unchanged; `--clear-description` prints `Updated`; a legacy record without `description` shows an empty description with `cmp` unchanged; `--description x --clear-description` exits 2 with `cmp` unchanged; `show 99` exits 1 with `task-tracker: error: No task with ID 99`.
- Byte checks: an empty description prints `Description:` and one space, then a newline; `show` prints 11 lines; a description holding an escape and trailing spaces prints one escaped line; a missing task writes zero bytes to standard output.
- Quality gates: pytest 620 passed, 2 skipped, total coverage 100%;
  ruff check, ruff format --check, pyright, pre-commit, and ruff 0.15.17 format check all pass.
  Remaining CI-pinned Python checks (black, flake8, isort, pylint 10.00/10, mypy) pass on the 38 files from `git ls-files -co --exclude-standard '*.py'`.
  Markdownlint, Prettier, textlint, and codespell pass on the tracked Markdown outside `.claude/`, which super-linter excludes. jscpd reports 0 clones on a clean snapshot of the tracked files.
- Fixes in this commit: three `README.md` bullets over markdownlint's 400-character limit were wrapped, and Prettier realigned the options table.

**References:**

- `TODO.md`: Feature: M14 task descriptions and show command
- Issue: GH-60

## [2026-12-24 17:44] Commit Summary

**Change Type:** Feature

**Scope:** `src/task_tracker/cli.py`, `tests/`

**Summary:**
`show ID` prints every field of one task as eleven `Label: value` lines. It reads the list without saving or
locking, and a task with no due date or date completed shows `-` there.

**Rationale:**
`_show_task` returns the values unescaped, because `main` already sends every line through the one escaping
path, so a multiline description stays on one line. `find` keeps its lowercase `no task` message for the other
commands; `show` replaces only that `ValueError` with `No task with ID n`, and errors from `load` pass through.

RED: 24 focused tests failed because `show` was not a command; the list-has-no-description tests passed
already, as guards. GREEN: 169 focused tests pass, and the full suite passes (620 passed, 2 skipped, 100%
coverage).

The no-lock test never changed into its temporary directory, so `list` read the directory pytest ran from and
the test could not fail. It now uses the `project` fixture, and was checked to fail when a lock is added to
`show`.

**References:**

- `TODO.md`: Feature: M14 task descriptions and show command
- Issue: GH-60

## [2026-12-24 17:27] Commit Summary

**Change Type:** Feature

**Scope:** `src/task_tracker/cli.py`, `tests/helpers.py`, `tests/test_cli_add.py`, `tests/test_cli_update.py`, `tests/test_cli_done.py`

**Summary:**
`add` and `update` take `--description TEXT` (`-m`), and `update` takes `--clear-description`, which cannot be
combined with it.

**Rationale:**
`add` defaults the description to `""`, the field's own default. `update` defaults it to `None`, which
`Task.update` reads as "keep", and the clear flag turns into `""`. `done` is parser-only and calls the same
handler, so its namespace supplies the same neutral values (`None` and `False`). `_update`, its lock, and its
no-op branch are unchanged. The update-help test now looks for rows after the usage block, because the longer
usage line wraps onto lines that start like a row. RED: 17 focused tests failed (the options were unknown,
and the help text, no-option message, and `done` namespace lacked them); the `done` preservation test passed
already, as a guard. GREEN: 103 focused and 73 neighboring tests pass, and the full suite passes (594
passed, 2 skipped, 100% coverage).

The commit also carries an approved, plan-only revision of the M14 plan. Its quoted test and code blocks
duplicated the tests the tasks require, and its quality-gate block duplicated the M13 plan, so the CI duplication
check (jscpd 5.0.10, zero threshold) failed. Following the M13 precedent, the plan now describes the cases and
links to the existing quality commands instead. It also records the help-test scan of the text after the usage
block. The CLI design is unchanged. With the CI-pinned tools and upstream configurations, the Python linters,
jscpd, and the Markdown checks report no findings.

**References:**

- `TODO.md`: Feature: M14 task descriptions and show command
- Issue: #60

## [2026-12-24 17:25] Commit Summary

**Change Type:** Feature

**Scope:** `src/task_tracker/domain/task.py`, `tests/test_task.py`, `tests/test_storage.py`, `TODO.md`, the M14 plan

**Summary:**
`Task.update` takes a `description` (`None` keeps the current value; any string, `""` included, replaces it),
and `Task.restore` defaults an omitted `description` key to `""` without mutating the caller's record.

**Rationale:**
The default is limited to `description` so that any other missing field, or an unknown one, still marks a
corrupt record. `storage.py` is unchanged because `load` validates through `Task.restore`, and a load writes
nothing. Description updates reuse the existing validation, rollback, timestamp, and no-op logic. RED: 5 new
tests failed (restore and load with `missing field(s): description`, the three update tests with `TypeError`
on the keyword). GREEN: the 204 focused tests pass, and the full suite passes (580 passed, 2 skipped, 100%
coverage).

**References:**

- `TODO.md`: Feature: M14 task descriptions and show command
- Issue: #60

## [2026-12-17 15:20] Commit Summary

**Change Type:** Docs

**Scope:** `docs/implementation-plan.md`, `TODO.md`

**Summary:**
Closed M13 in the plan: the status line became the M12-pattern record that `v0.5.0` met its criteria,
including the pipefail-unsafe interface probe the first release run exposed, its fix (#65), the re-dispatch
against the same tag, and the one gap no live run covered (the old-tag probe branch, exercised by
simulation).

**Rationale:**
The plan, the issue, and the release should agree: issue #59 closed at the merge of #63, and `v0.5.0` is
published with the exact-version checks and the regenerated formula verified by the release run (the
Homebrew installs ran the formula's new exact-version test). Only `docs` commits, so no release is created.

**References:**

- `TODO.md`: Fix: Close M13 in the plan
- Issue: #59

## [2026-12-17 15:05] Commit Summary

**Change Type:** CI

**Scope:** `.github/workflows/release.yml`, `tests/test_release_workflows.py`, `TODO.md`

**Summary:**
Make the release workflow's interface probes pipefail-safe: capture the no-argument probe's output
(`usage=$(... || true)`) and grep the captured text, for both the `smoke-test.sh` and the `verify-package.sh`
probe.

**Rationale:**
The first `v0.5.0` release run failed before publishing on all four platforms: GitHub runs `shell: bash` steps
with `-eo pipefail`, so the probe's deliberate usage-error exit (2) poisoned the pipeline even when the grep
matched `EXPECTED_VERSION`, and every platform fell to the one-argument branch, where the new two-argument
script refuses the call with a usage error. Root cause: the probe piped the script into grep and let the
script's exit status decide the branch. RED: the two wiring tests failed against the piped probe. GREEN: they
pass against the capture, a `bash -eo pipefail` simulation drives the fixed step with both script generations
(current → two-argument call, simulated old → one-argument call), and the full suite passes (577 passed,
2 skipped). The release is re-dispatched against tag `v0.5.0` after this merges; the failed run published
nothing, so no state needs cleaning.

**References:**

- `TODO.md`: Fix: The release workflow's interface probe fails under pipefail
- Release run 50080630493 (v0.5.0, failed before publishing)

## [2026-12-17 07:20] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli_version.py`

**Summary:**
Move the help-row filter's explanation out of the condition chain (above the comprehension) and keep the
three conditions one per line, so the CI's black and ruff format checks accept the same layout.

**Rationale:**
The review-fix replica's black run flagged the filter, and black's own fix (joining the first two
conditions around the comment) is what ruff format then rejects: a comment inside the chain makes the two
formatters disagree. With the comment outside, both leave the one-condition-per-line layout unchanged —
verified with black 26.5.1 and the locked ruff — and the strengthened filter still passes.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59, PR #63 review comments

## [2026-12-17 07:10] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli_version.py`

**Summary:**
The two broken-metadata tests now share one assertion helper (`_assert_one_version_error`, built on the
existing `_assert_one_line_error`), so the exit-1, empty-standard-output, one-error-line shape is pinned once.

**Rationale:**
The review-fix replica's jscpd run flagged the duplicated six-assertion block the None-version test copied
from the missing-metadata test (threshold 0; one clone). The helper keeps both tests' premises and the
contract they pin, and reuses the suite's established error assertion; behavior is unchanged (577 passed,
2 skipped) and jscpd reports 0 clones.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59, PR #63 review comments

## [2026-12-17 07:05] Commit Summary

**Change Type:** Docs

**Scope:** `SUMMARY.md`

**Summary:**
Keep the review-fix summary entries clean under the CI Markdown gates: prettier 3.8.4's rendering of the
version-write fix rationale is committed as it wrote it, and one entry says `README.md` where the
terminology rule needs the suffix.

**Rationale:**
The review-fix replica flagged SUMMARY.md under MARKDOWN_PRETTIER (the one gate pre-commit does not run
locally) and textlint flagged a filename written without its `.md` suffix. Prettier's output is the gate, so it
is committed verbatim; markdownlint and textlint pass over the result. No content changed.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59, PR #63 review comments

## [2026-12-17 06:50] Commit Summary

**Change Type:** Docs

**Scope:** `docs/user-guide.md`, `README.md`, `ARCHITECTURE.md`

**Summary:**
Answered four documentation review comments: the guide's version example no longer claims `0.4.0` is the
current release — it has no `--version`, and the release that ships this feature is 0.5.0 or later — so the
guide and `README.md` both show the `task-tracker <version>` placeholder instead; the guide's `update`
paragraph now says an `update` with no option to change is refused, which no longer contradicts the
"No change" sentence before it; the error section now separates exit 1's single `task-tracker: error:` line
from exit 2's usage lines followed by a command-prefixed `error:` line; and `ARCHITECTURE.md` records `done`
in the overview, the `cli.py` bullet, and the lock note, and mentions the `--version` option.

**Rationale:**
Each comment was verified against real behavior before editing: argparse's exit-2 output shape (usage lines,
then `task-tracker add: error:`), the README's own "an `update` with no option to change, is refused" rule,
and v0.4.0's lack of `--version`. The ARCHITECTURE.md updates follow the project rule that a layer change
updates it in the same pull request. Prettier, markdownlint, and textlint pass over the edited files.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59, PR #63 review comments

## [2026-12-17 06:40] Commit Summary

**Change Type:** CI

**Scope:** `.github/workflows/release.yml`, `tests/test_release_workflows.py`

**Summary:**
The release workflow's two version-taking calls now ask the checked-out script which interface it speaks before
passing the expected version: the script's own usage output (no-argument run) is grepped for `EXPECTED_VERSION`,
and a tag cut before the exact-version checks gets the old one-argument / two-argument call instead of a usage
error.

**Rationale:**
PR #63 review: the workflow file comes from the dispatching ref but `scripts/` comes from `inputs.tag`, so
re-running a release for a tag cut before this change (v0.4.0 and earlier — the disaster-recovery path for a
release that failed to publish or was deleted) sent two arguments to the old one-argument `smoke-test.sh` and
three to the old `verify-package.sh`, failing on all four platforms. The reviewer's alternatives were an
environment variable (which the spec's "missing arguments retain usage-error exit 2" pins against) or
documentation only; passing the version only when the tagged script accepts it keeps the pinned interface,
needs no maintainer knowledge, and degrades exactly to what the old release had. The wiring tests pin the
detection line and both call forms. RED: the two workflow tests failed against the unconditional calls.
GREEN: they pass, the detection was exercised against the current scripts and a simulated old one, and the
workflow is valid YAML and prettier-clean.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59, PR #63 review comment

## [2026-12-17 06:30] Commit Summary

**Change Type:** Fix

**Scope:** `src/task_tracker/cli.py`, `tests/test_cli_version.py`

**Summary:**
The version output goes through `_show`, the module's one way to print, so `--version` into a reader that has
closed the pipe ends quietly with exit 1 instead of `Exception ignored ... BrokenPipeError` and exit 120; and a
version that reads as `None` — a dist-info without its METADATA — reports the same one-line error and exit 1 as
missing metadata, never `task-tracker None` with exit 0.

**Rationale:**
PR #63 review reproduced both: `_say` plus `parser.exit()` skips the flush and error handling `_show` owns, and
the action caught only `PackageNotFoundError` while Python 3.14's `version()` can return `None` for a partly
removed install. The fix is the reviewer's suggested `parser.exit(_show([...], parser.prog))`, which keeps the
exact output, exit 0, and the no-files promise. RED: the None case exited 0 printing `task-tracker None`, and
the dead-pipe case left "Exception ignored while flushing sys.stdout: Broken pipe" on standard error with exit 120. GREEN: both new tests pass, the three flag tests still pin the exact output, and the suite passes (577
passed, 2 skipped).

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59, PR #63 review comments

## [2026-12-17 06:20] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli_version.py`

**Summary:**
The top-level help check now looks for `-v` in the option row with `--version` removed, so a help line that
lost the short form fails the test.

**Rationale:**
PR #63 review: `"-v"` is a substring of `"--version"`, so the old filter could not fail when `-v` was missing —
verified by simulation (the old filter matches a row without `-v`; the new one does not). The row still must
name all three forms and the help text; the test passes against the current help.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59, PR #63 review comment

## [2026-12-16 22:10] Commit Summary

**Change Type:** Docs

**Scope:** `README.md`, `docs/superpowers/specs/2026-12-16-m13-version-and-done-design.md`

**Summary:**
Run prettier 3.8.4 — the version super-linter v8.7.0 pins — over the two Markdown files it flagged: the
README's options table and the spec's revision-changelog table are aligned to prettier's column formatting.
No content changed.

**Rationale:**
PR #63's Lint check failed on MARKDOWN_PRETTIER: super-linter runs `prettier --check` with default settings
over every Markdown file, and the repository's pre-commit does not include prettier, so no local check caught
the hand-aligned tables. Fixed at the CI-pinned version inside the CI image, then prettier, markdownlint, and
textlint were re-run over the whole Markdown set: all pass. YAML was already prettier-clean.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59, PR #63

## [2026-12-16 22:02] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_smoke_test.py`

**Summary:**
Skip the three subprocess-driven smoke-script tests on Windows: the runner's bare `bash` is a stub that exits 1
with a UTF-16 install message and runs nothing. The text contract test still runs on every platform.

**Rationale:**
The first CI run of PR #63 showed exactly that on windows-latest: the mismatch case got rc 1 with empty stderr,
the usage case rc 1 instead of 2, and the CRLF case rc 1 with UTF-16 stdout — the script never executed. The
repository's existing pattern for platform-bound scripts (the pkgbuild and dpkg markers in test_packaging.py) is
a skipif, and the release pipeline runs the script on Windows through Git Bash (`shell: bash`) against the real
`.exe`, where the `tr -d "\r"` hardening is exercised for real. The local suite is unchanged: 575 passed,
2 skipped.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59, PR #63

## [2026-12-16 21:58] Commit Summary

**Change Type:** Docs

**Scope:** `SUMMARY.md`, `docs/implementation-plan.md`

**Summary:**
Keep the fix-pass records lint-clean: the fresh-reader sentence in the documentation entry says "README.md"
(terminology), and the new lazy-lookup decision bullet wraps under the 400-character line limit.

**Rationale:**
The super-linter replica over the committed fix-pass state flagged both: textlint's terminology rule rejects the
repository file's name written without its `.md` suffix, and markdownlint MD013 caps lines at 400 characters.
The earlier replica run predated the documentation entry, so neither line had been checked until now. Wording
and content are unchanged.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 21:57] Commit Summary

**Change Type:** Docs

**Scope:** `docs/user-guide.md`

**Summary:**
The "Change or reopen tasks" examples now rename task 2 to "Pay rent early" instead of a dentist name: in the
guide's own flow task 2 is "Pay rent" and task 3 is the dentist appointment, which `delete 3` later shows
unrenamed.

**Rationale:**
The final review caught the contradiction — following the guide literally renamed the wrong task, and the stated
outputs did not match what the commands print. The Task 6 fresh-reader check asked for exactly this class of
finding, so the fix was verified behaviorally: the guide's full command sequence was run against the installed
CLI in a scratch directory, and every printed line now matches the guide, including the delete prompt's name.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 21:56] Commit Summary

**Change Type:** CI

**Scope:** `.github/linters/.jscpd.json` (removed), `docs/superpowers/plans/2026-12-16-m13-version-and-done.md`

**Summary:**
Reverses the exemption commit above: the workspace `.jscpd.json` is removed, and the plan's two quoted test
blocks become descriptions that point at the committed files, the M11 precedent for plan documents.

**Rationale:**
The final review found the exemption reverses a recorded decision — M11: "De-duplicating the documents keeps the
repository zero-tolerance policy instead of weakening it with a custom `.jscpd.json`" — without saying so. The
precedent needs no sign-off: M11 reshaped its own plan the same way, replacing a verbatim quote with a
description plus a pointer. The prose pins the same assertions and points at `tests/test_cli_version.py` and
`tests/test_cli_done.py`, so the record and the code cannot drift into a clone. Verified with the CI-versioned
image: jscpd at its bundled threshold-0 configuration reports 0 clones on the full file set.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 21:55] Commit Summary

**Change Type:** Fix

**Scope:** `scripts/smoke-test.sh`, `tests/test_smoke_test.py`

**Summary:**
The exact-version comparison and the `done` output check now strip carriage returns (`tr -d "\r"`), so the
windows-latest release leg — where Python pipes carry `\r\n` line endings — agrees with the exact comparison
instead of failing on a stray `\r`.

**Rationale:**
The final review flagged that the new end-anchored `grep -qx` and the exact `[[ ... ]]` comparison are the first
checks in the script a trailing `\r` breaks, and no earlier CI step exercises them on Windows: the first sign
would be a failed release run after the tag. Root cause: line endings differ by platform and the comparison is
exact by design (#59), so the script must normalize what the platform adds. RED: the contract test could not find
the `tr`, and a fake CLI printing `task-tracker 9.9.9\r\n` exited 1 with the mismatch diagnostic. GREEN: both
pass — the CRLF fake now reaches the next command (exit 99), and the mismatch and usage cases still pin exit 1
and 2.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 21:54] Commit Summary

**Change Type:** Fix

**Scope:** `src/task_tracker/cli.py`, `tests/test_cli_version.py`, `docs/implementation-plan.md`

**Summary:**
The version lookup now happens inside the argparse action instead of at parser construction: a distribution whose
metadata is missing stops only `--version`, with one `task-tracker: error:` line and exit 1, and never a command
that did not ask for it. The exact output, the exit codes, and the no-files promise are unchanged. The M13 record
notes the deviation from the plan's literal `action="version"`.

**Rationale:**
The final review found the eager form turned a metadata problem into a total outage: with the lookup in
`_build_parser`, every command inherited a `PackageNotFoundError` traceback — against the one-line-error contract,
and one level up from the frozen-build failure Review Focus 2 exists to catch. Root cause: the version string was
computed for every parse, not for the flag that asks for it. The custom action keeps argparse's exit-during-parse
behavior, so the required-subcommand rule still never applies to the version forms. RED: the new test failed with
exactly the traceback the review demonstrated. GREEN: it passes, and the three flag tests still pin the exact
output with no task file and no lockfile.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 21:35] Commit Summary

**Change Type:** Docs

**Scope:** `README.md`, `docs/user-guide.md`, `docs/implementation-plan.md`, `CLAUDE.md`, `TODO.md`, the M13 plan and spec

**Summary:**
Documented `--version`/`-V`/`-v` and `done ID` across `README.md`: the usage section, the command reference (a `done`
bullet covering exact output, completion timestamps, ID/error equivalence, and the shared lock), exit codes,
concurrency wording, the options table, and the command count. Added the task-oriented `docs/user-guide.md`, linked
from Install and Using, with the sections the design requires. Added `### M13.` to `docs/implementation-plan.md` with
the acceptance boxes and every decision, and brought `CLAUDE.md`'s project state up to date: all seven features exist
and M11 to M13 are recorded. Wrapped the branch's long Markdown lines and fixed two terminology words in the plan,
spec, and record files so the CI Markdown linters pass.

**Rationale:**
Spec gap G2: technically correct options are hard to adopt without a getting-started path, so the guide serves users
of the installed tool, not maintainers, and `done 1` is stated as the short form of `update 1 --status DONE` whose
repetition makes no change. A fresh reader given only the guide and the README.md command reference answered all six
getting-started questions, found no contradictions, and returned SHIP; its suggestions (saying each version form
"works on its own", naming `IN_PROGRESS` as also reopening, noting a bare `update` is refused, completing both
exit-code lists) were resolved before this commit. The line wraps and wording fixes change no content; they are what
markdownlint (MD013, 400 characters) and textlint require of every changed file. Verification: the full suite passes
(573 passed, 2 skipped, 100% coverage); ruff, pyright, pre-commit, and the CI-versioned ruff 0.15.17 are clean; the
super-linter v8.7.0 checks replicated at the image's pinned versions (pylint, black, flake8, isort, mypy, markdownlint,
textlint, codespell, jscpd) all pass; and the rebuilt native artifact passes the exact-version smoke test (exit 0).

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 21:32] Commit Summary

**Change Type:** CI

**Scope:** `.github/linters/.jscpd.json`

**Summary:**
Add the workspace jscpd configuration: super-linter's defaults (threshold 0, consoleFull reporter, the default ignore
patterns, absolute paths) plus `**/docs/superpowers/**`.

**Rationale:**
The plan and design records quote the code they specify, so the committed tests necessarily duplicate those quoted
blocks, and jscpd flagged plan-implementation pairs as clones (two of the five the CI gate reported). Clone detection
between a record that quotes code and the code it quotes is a false positive by design; the other three clones were
fixed in content (the shared test helpers, the guide linking to the README's uninstall table instead of copying it).
Super-linter prefers workspace linter rules from `.github/linters/`, the mechanism the repository already uses for its
markdownlint, isort, ruff, and rubocop configurations. Verified with the CI-versioned image: all nine replicated
checks pass, jscpd included.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 21:30] Commit Summary

**Change Type:** Test

**Scope:** `tests/helpers.py`, `tests/test_cli_concurrency.py`, `tests/test_cli_done.py`, `tests/test_cli_update.py`

**Summary:**
Moved the recording-lock seam patching and the hand-formatted no-op layout rewrite into shared test helpers (`_record_lock_seams`, `_rewrite_by_hand`), so the delete/update/done locking tests and the two byte-preservation tests prove their contracts from one definition each. No production code changed.

**Rationale:**
The CI clone check (jscpd, threshold 0) flagged the blocks the M13 tests introduced: the delete and update/done
recording-lock tests in one file, and the update and done file-preservation tests across two files.
The helpers keep each test's patched seams (`task_tracker.cli.load`/`save`/`locked`) and its own event-order and byte
assertions unchanged; the duplication, not the proof, is what went.
Evidence: the clone report went from 5 clones to 0 across the three Task 6 commits, and the full suite passes
(573 passed, 2 skipped, 100% coverage).

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 21:12] Commit Summary

**Change Type:** Feature

**Scope:** `src/task_tracker/cli.py`, `tests/test_cli_done.py`, `tests/test_cli_location.py`, `tests/test_cli_concurrency.py`, `tests/test_cli_errors.py`, `tests/test_smoke_test.py`, `scripts/smoke-test.sh`

**Summary:**
Added `done ID`, a one-ID shortcut that registers directly with the existing `_update` handler through `set_defaults`
(`run=_update`, neutral update fields, `status=Status.DONE.value`), so completion, locking, timestamps, output, and the
no-save no-op cannot diverge from `update ID --status DONE`.
The smoke script now adds a second task, completes it with `done 2` under an exact output check, and verifies
`list --all` shows `DONE`, keeping the `update` rename coverage.
Error, chosen-list, corrupt-file, and lock-event contracts are extended over `done`.

**Rationale:**
Issue #59 requires `done 1` to equal `update 1 --status DONE` exactly; a separate handler would duplicate behavior the
issue says must stay identical, so the design rejects it.
One positional parsed by `_task_id` keeps validation shared; a second ID is an argparse error, not batch semantics (the
single-ID decision).
The recording-lock test parameterized over both commands proves the `lock, load, save, unlock` sequences are identical.
RED: 23 new cases failed on `invalid choice: 'done'` and the missing script contract; the `update` locking control
passed.
GREEN: the five focused files pass (91 tests), the six command suites pass (142), the full suite passes (573 passed,
2 skipped), and the rebuilt native artifact passes the extended smoke test through the exact-version check (exit 0).

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 20:58] Commit Summary

**Change Type:** Test

**Scope:** `scripts/render_formula.py`, `tests/test_packaging.py`

**Summary:**
The generated Homebrew formula's `test do` block now asserts that `task-tracker --version` reports exactly `task-tracker #{version}`, replacing the help-only `assert_match "usage: task-tracker"` check, with a rendering test that pins the new assertion and the absence of the old one.

**Rationale:**
`brew test` runs against the published formula at release time, so an exact comparison there closes the last
version-check gap (#59, spec gap G1): a formula whose installed command reports a different version now fails instead
of passing on help output alone.
The Ruby interpolation braces are escaped for Python `.format` exactly as the existing `#{bin}` line was; the rendered
output was checked to contain literal `#{version}` and `#{bin}` and to pass `ruby -c`.
The generated `Formula/task-tracker.rb` is untouched — the release automation regenerates it.
RED: the exact-assertion test failed against the help-only template.
GREEN: all packaging tests pass (5 passed, 2 skipped — the Linux-only dpkg cases).

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 20:52] Commit Summary

**Change Type:** CI

**Scope:** `scripts/smoke-test.sh`, `scripts/verify-package.sh`, `scripts/verify-formula.sh`, `.github/workflows/release.yml`, `.github/workflows/package.yml`, `tests/test_smoke_test.py`, `tests/test_release_workflows.py`

**Summary:**
Made every smoke verification compare the reported version with the expected one exactly.
`smoke-test.sh COMMAND EXPECTED_VERSION` first runs `COMMAND --version` and requires the complete output to equal
`task-tracker EXPECTED_VERSION`, failing with one diagnostic naming both outputs before any task command runs.
`verify-package.sh OS DIST EXPECTED_VERSION` and `verify-formula.sh FORMULA EXPECTED_VERSION` forward the version;
`release.yml` passes the gate's version to the built-artifact smoke test and the package verifier; `package.yml` passes
the checkout version to both verifiers and replaces the hand-written contributor smoke sequence with the shared script.

**Rationale:**
A successful or substring-matching `--version` could ship an artifact whose reported version disagrees with the release
tag (#59, spec gap G1).
One shared script with an exact check keeps bare executables, native packages, contributor installs, and formula
installs on the same contract.
Command substitution supplies the newline-trimmed comparison the spec requires.
RED: the mismatch case exited 2 under the old one-argument usage, the missing-argument case exited 99, and the three
workflow wiring assertions found no version passing.
GREEN: 7 focused tests pass; the Task 2 native artifact passes `smoke-test.sh ... 0.4.0` (exit 0) and fails `... 9.9.9`
with the one-line diagnostic (exit 1); the full suite passes (548 passed, 2 skipped).

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 20:41] Commit Summary

**Change Type:** Feature

**Scope:** `scripts/build-artifact.sh`, `tests/test_packaging.py`

**Summary:**
Added `--copy-metadata task-tracker` to the PyInstaller invocation so the one-file executable bundles the distribution metadata its `--version` reads, with a regression test that pins the flag in the build script.

**Rationale:**
The real-artifact baseline proved the defect: before the change, `dist/task-tracker-0.4.0-macos-arm64 --version`
crashed with `importlib.metadata.PackageNotFoundError: No package metadata was found for task-tracker` (exit 1).
After the change and a rebuild, the executable prints exactly `task-tracker 0.4.0`.
The explicit flag removes reliance on PyInstaller hook inference for metadata collection.
RED: the missing-flag assertion failed on the unmodified script.
GREEN: the focused test, the exact-version check on the rebuilt executable, and `tests/test_cli_version.py` +
`tests/test_packaging.py` (8 passed, 2 skipped — the Linux-only dpkg cases) all pass.

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 20:34] Commit Summary

**Change Type:** Feature

**Scope:** `src/task_tracker/cli.py`, `tests/test_cli_version.py`, `TODO.md`

**Summary:**
Added a top-level `--version`/`-V`/`-v` option that prints exactly `task-tracker <version>` and exits 0.
The version is read from the installed distribution metadata via `importlib.metadata`, so `pyproject.toml` stays the
only version source.
argparse completes the option before the required-subcommand check, so it needs no command and creates no task or
lockfile.
Also lands the approved M13 design and plan and the feature's `TODO.md` entry.

**Rationale:**
Distribution metadata works in a checkout, a wheel, and (with Task 2's `--copy-metadata`) a frozen build, with no
second hardcoded version string.
The build-time generated module and runtime `pyproject.toml` read were rejected in the design.
RED: all four new tests failed — each flag exited 2 because `command` is required, and the help had no version row.
GREEN: 27 focused tests passed; the full suite passed (542 passed, 2 skipped).

**References:**

- `TODO.md`: Feature: M13 version reporting and done shortcut
- Issue: #59

## [2026-12-16 19:30] Commit Summary

**Change Type:** Docs

**Scope:** `docs/implementation-plan.md`, `TODO.md`

**Summary:**
Ticked the four M12 acceptance boxes and noted what `v0.4.0` did not cover.

**Rationale:**
The plan, the issue, and the release should agree. Issue #53 was closed with the evidence for each box.

**References:**

- `TODO.md`: Fix: Close M12 in the plan
- Issue: #53

## [2026-12-16 19:50] Commit Summary

**Change Type:** Fix

**Scope:** `.github/linters/.ruby-lint.yml`, `TODO.md`

**Summary:**
Exclude `Formula/` from the Ruby filename and frozen-string-literal cops.

**Rationale:**
The formula is generated and Homebrew dictates its filename. Without this, Lint fails on every pull request into `main`. Editing the generated file instead would be undone by the next release.

**Bugfix Context:**
Root cause: the release committed the formula as a bot, so no lint ran on it until this pull request. Rubocop reported `Naming/FileName` and `Style/FrozenStringLiteralComment`.

**References:**

- `TODO.md`: Fix: Ruby lint failure on the Homebrew formula

## [2026-12-16 19:20] Commit Summary

**Change Type:** Docs

**Scope:** `README.md`, `TODO.md`

**Summary:**
Restructured `README.md` for a reader who only wants to use the tool: a plain-language introduction, then install, quick start, and uninstalling, then the command reference. The specification and the developer and maintainer material moved below, under their own headings.

**Rationale:**
The earlier fix changed only the install steps. The page still opened with a specification of enums and datetimes and a paragraph about locks, and installation began at line 95. Content was moved and reworded, not removed.

**References:**

- `TODO.md`: Fix: README.md for people who only want to use the tool

## [2026-12-16 18:40] Commit Summary

**Change Type:** Fix

**Scope:** `src/task_tracker/infrastructure/storage.py`, `tests/test_storage_windows.py`, `TODO.md`

**Summary:**
`save` retries a refused file swap on Windows for up to 5 seconds, and raises the refusal as before when it does not pass. Other platforms are unchanged.

**Rationale:**
Windows refuses to replace a file that another program has open. A retry is the usual remedy; a hung scanner still fails after the limit, with the list intact. The lock was left alone, because the error comes from the swap.

**Bugfix Context:**
Root cause: probably a scanner or indexer opening the new `tasks.json`; the refusal is `ERROR_ACCESS_DENIED` on `os.replace`. Without the retry, 13 of 75 runs failed on `windows-latest`; with it, 0 of 75.

**References:**

- `TODO.md`: Fix: Windows save retry (#50)
- Issue: #50

## [2026-12-16 17:55] Commit Summary

**Change Type:** Feature

**Scope:** `scripts/`, `.github/workflows/`, `tests/test_packaging.py`, `README.md`, `docs/`

**Summary:**
Releases now carry installers (`.pkg`, `.deb`) and a Homebrew formula. Pull requests and releases install each package and run it.

**Rationale:**
The owner requires something a user can install; a bare executable lost its executable bit on download and could not be double-clicked. This repository is its own tap, which needs no second repository or token. A `.dmg` was rejected: it would only wrap the same blocked file. The release also fast-forwards `develop`, so the two branches no longer need a manual sync.

**References:**

- `TODO.md`: Feature: Native installers and Homebrew
- Issue: #53

## [2026-12-16 17:09] Commit Summary

**Change Type:** Fix

**Scope:** `.github/linters/.markdown-lint.yml`, `TODO.md`, `docs/implementation-plan.md`

**Summary:**
Allow repeated version subheadings in the changelog, and wrap two over-long lines.

**Rationale:**
The `v0.3.0` release commit gave `CHANGELOG.md` a second "Added" and "Fixed", which the default MD024 rejects. The bot's push triggers no workflows, so it surfaced only on this pull request and would have failed every later one. The config copies super-linter v8.7.0's template and adds `siblings_only`; hand-editing the generated changelog would not have held for the next release.

**References:**

- Lint run 49936484243

## [2026-12-16 16:59] Commit Summary

**Change Type:** Feature

**Scope:** `.github/workflows/`, `README.md`, `docs/`, `tests/test_release_workflows.py`, `TODO.md`

**Summary:**
The release workflow publishes the GitHub Release instead of leaving a draft.

**Rationale:**
Owner decision 2026-12-16, replacing M11's draft gate. Merging the release pull request is already a human approval, and a draft is invisible to the public. `--verify-tag` stops `gh` creating a tag of its own now that the path is public.

**References:**

- `TODO.md`: Fix: Release pipeline deadlock and install instructions
- Issue: #46

## [2026-12-16 16:56] Commit Summary

**Change Type:** Docs

**Scope:** `README.md`

**Summary:**
The standalone download is now the only install path offered to users, with a step that names the binary `task-tracker`. `uv tool install .` moved into a section labelled development only.

**Rationale:**
The old order showed the checkout install first and offered it as the fallback for unsupported platforms, so a reader who is not a developer would take it as the way to install. Without the rename step, the usage examples would not work with a downloaded binary.

**References:**

- `TODO.md`: Fix: Release pipeline deadlock and install instructions

## [2026-12-16 16:55] Commit Summary

**Change Type:** Fix

**Scope:** `.github/workflows/release.yml`, `tests/test_release_workflows.py`, `TODO.md`

**Summary:**
Give the release workflow a concurrency group of its own, keyed by the tag, and add a test that fails while a reusable workflow builds its group from `github.workflow`.

**Rationale:**
`release.yml` is called by `version-bump.yml`, and inside a called workflow `github.workflow` is the caller's name. Both resolved to `Version Bump-refs/heads/main`, so GitHub cancelled the call. Keying by tag still stops two builds of one tag running at once. Typed `ci:` so that no version is created.

**Bugfix Context:**
`v0.3.0` was committed and tagged, but the release job was never created, so the tag offered only source archives. The draft release was then built by dispatching `release.yml` (run 49935714319).

**References:**

- `TODO.md`: Fix: Release pipeline deadlock and install instructions
- Failed run 49807947325

## [2026-12-15 22:16] Commit Summary

**Change Type:** Fix

**Scope:** `tests/test_cli_concurrency.py`, `TODO.md`

**Summary:**
Instrument the intermittent Windows concurrency failure (owner decision: instrument + track). `_commands_at_once` now gives each child its own `errors-<n>.txt` instead of devnull, and the twenty-adds assertion carries the failing children's error lines as its message, so the next reproduction names the exact error instead of a blind exit 1. Verified with a deliberately failing child
(`add ""` captured the blank-name error line); the full suite stays green at 530 passed, coverage 100%.

**Rationale:**
The failure reproduced twice in three Windows runs with the failing child's position shifting (index 4, then index 3) — a timing-dependent race in M10's "documented as assumed" `msvcrt` territory. The stop-and-ask policy reserves product changes to the owner; per-child stderr capture is test infrastructure and makes the next occurrence diagnosable. A file never blocks on an unread pipe,
and per-child files cannot overwrite each other, so the harness's original constraints hold.

**References:**

- CI runs 49723153728 and 49724316605; owner decision 2026-12-15; M10 decided block; tracking issue to follow

## [2026-12-15 22:07] Commit Summary

**Change Type:** Docs

**Scope:** `TODO.md`, `SUMMARY.md`

**Summary:**
Dictionary-safe wording in the two follow-up records: backticked `README.md` and "release-user documentation" replace the terms the terminology gate flagged in CI Lint run 49723153588.

**Rationale:**
The gate flags bare `README` and `end-user`; the records now follow the same conventions as the rest of both files. No other content changed.

**References:**

- CI Lint run 49723153588; PR #49

## [2026-12-15 22:05] Commit Summary

**Change Type:** Docs

**Scope:** `README.md`

**Summary:**
Make `README.md` serve release users, per owner feedback: a new "How it works" overview near the top (lists per directory, `--global`/`--dir`, the five commands, statuses and priorities, atomic saves and locking, install paths); the Commands examples now use the installed `task-tracker` executable instead of `uv run`, with a one-line note that contributors can prefix `uv run` from a
checkout; and a new "Releases" section documenting what each release carries, the Conventional-Commits versioning, and the four-step cut sequence (Cut Release dispatch → merge → pipeline → owner publishes the draft).

**Rationale:**
The M11 Usage rewrite covered installation, but the Commands reference still spoke developer (`uv run`) and nothing explained the release story to a user or the new automation to a maintainer. The Releases section documents the Cut Release workflow added in the previous commit, so both land together.

**References:**

- Owner feedback 2026-12-15; previous commit (Cut Release workflow); issue #46

## [2026-12-15 22:01] Commit Summary

**Change Type:** Feature

**Scope:** `.github/workflows/cut-release.yml`, `TODO.md`

**Summary:**
Add the Cut Release workflow: a `workflow_dispatch` job with no inputs that checks out `develop`, computes the next version by running `scripts/bump-version.sh` on the scratch checkout and discarding its edits, pushes a `release/<version>` branch, and opens a pull request into `main`. With no `feat`/`fix` commits since the last tag it reports "nothing to release" and stops; an existing
release branch fails with a clear message. Merging the PR it opens runs the existing bump → tag → release pipeline → draft; publication stays the owner's click.

**Rationale:**
The owner chose to automate branch and PR creation while keeping GitFlow's release-branch gate (a `develop` → `main` promote does not bump — the promote merge of PR #48 demonstrated that no-op). No dispatch inputs means the version is fully derived, which also keeps CKV_GHA_7 passing without a skip. The compute step was verified on a scratch clone: the bump path computes 0.3.0 and
restores clean, the no-bump path outputs empty. Dispatch resolution requires the default branch, so the workflow bootstraps onto `main` via the pending `release/0.3.0` cut.

**References:**

- Owner decision 2026-12-15 (automate branch+PR creation); PR #48 no-op finding; plan Task 8

## [2026-12-15 21:03] Commit Summary

**Change Type:** Fix

**Scope:** `.github/workflows/release.yml`

**Summary:**
Fix the two Critical findings of the final branch review, both deterministic blockers of the first real release run. The gate and build jobs now check out
`ref: ${{ inputs.tag }}` instead of the caller's frozen event ref — under a `pull_request: closed` trigger the default checkout is the pre-bump merge
commit, whose `pyproject.toml` still says the old version, so the gate would always fail and the build would compile untagged source under a tagged label.
The architecture assertion now maps per platform: `macos-arm64` → `arm64`, `linux-arm64` → `aarch64` (what `uname -m` reports on Graviton), `*-x64` →
`x86_64`; the old mapping would have failed the linux-arm64 build and blocked every draft release.

**Rationale:**
Each fix was verified by reproducing the finding first: a simulated pre-bump tree with a post-bump tag makes the gate exit 1 and the tagged checkout make
it exit 0 (C1); the old mapping fails `linux-arm64`/`aarch64` and the new one passes all four runners while still rejecting a drifted architecture (C2).
Both were plan defects the implementation inherited — the plan never pinned a checkout ref and said "arm64 on macos/arm runners". The `release` job
already checked out the tag; the reviewer confirmed the trigger-chain, permissions, and pin details independently.

**References:**

- Final review of 4646b78..5f0873b (C1, C2); plan Task 3; issue #46

## [2026-12-15 20:40] Commit Summary

**Change Type:** Docs

**Scope:** `README.md`

**Summary:**
Restructure the Usage section into labeled paths per the M11 acceptance criteria: install from a checkout (contributors, content kept verbatim), standalone
download (asset table for the four platforms, checksum verification with each platform's own tool, `chmod +x` and run), a security note documenting the
deferred signing with the Gatekeeper and SmartScreen workarounds, the known trade-offs (one-file startup cost, Linux glibc floor), uninstall instructions
for both paths, and a disaster-recovery-only note for maintainer rebuilds. The deferred PyPI, Homebrew, and WinGet/Scoop channels are stated as not
available yet.

**Rationale:**
The issue requires the documentation to distinguish contributor installation from every public path with correct uninstall commands, and to make the
unsigned-binary trade-off explicit while signing stays deferred. The existing checkout content is preserved verbatim so contributor instructions do not
drift; prettier normalized the new table and one over-long line was wrapped.

**References:**

- Plan Task 7; issue #46 acceptance criteria

## [2026-12-15 20:30] Commit Summary

**Change Type:** Fix

**Scope:** `.github/workflows/tests.yml`, `.github/workflows/package.yml`, `SUMMARY.md`

**Summary:**
Three lint findings from CI run 49709958383: the tests workflow and the release workflow carried an identical matrix block (same include entries, same
fail-fast comment), which jscpd's zero-tolerance gate flagged as one clone — the tests workflow now uses a plain runner list, because the platform
labels only matter where `build-artifact.sh` consumes them; `package.yml` gained its trailing newline for the YAML prettier check; and the 20:25
entry's one flagged mention is rephrased.

**Rationale:**
The platform labels exist to feed the build script's OS/ARCH arguments and the artifact names, both release-only; for a job name, the runner label
says the same thing. Simplifying the tests matrix removes the clone at its source instead of weakening the gate.

**References:**

- CI Lint run 49709958383; plan Task 6; issue #46

## [2026-12-15 20:25] Commit Summary

**Change Type:** Feature

**Scope:** `.github/workflows/package.yml`

**Summary:**
Add the PR-pipeline package validation: `uv build` produces the wheel and sdist; an inline validation reads the wheel's METADATA and fails on a wrong
Name, a `Requires-Python` other than `>=3.14`, or any `Requires-Dist` (runtime dependencies stay empty); then the contributor path runs exactly as the
`README.md` writes it — `uv tool install . --force`, `--help`, `add`, `list` in a scratch directory, and `uv tool uninstall`. Nothing is published.

**Rationale:**
The issue's acceptance criteria require the PR pipeline to validate package metadata and the contributor local-install path without producing public
artifacts. The whole run block was verified locally on macOS before pushing: metadata valid, install smoke exit 0s, uninstall clean.

**References:**

- Plan Task 6; issue #46

## [2026-12-15 20:22] Commit Summary

**Change Type:** Fix

**Scope:** `tests/test_cli_location.py`, `tests/test_location.py`

**Summary:**
The relative-home error message quotes the path with `repr()`, and `repr` escapes Windows separators, so the product's message carries doubled
backslashes there. The first separator fix expected single ones; these two assertions now mirror the `repr` escaping explicitly, and the unused
`os` imports are gone. The product code is untouched — its message is correct Python behavior on every platform.

**Rationale:**
CI Tests run 49708922573 showed the actual message as `'~\\.task-tracker\\tasks.json'` against the single-separator expectation; `location.py`
formats with `f"cannot expand {str(path)!r}: ..."`, which settles the escaping question. Mirroring `repr` in the test keeps the assertion honest
instead of loosening it.

**References:**

- CI Tests run 49708922573; plan Task 5; issue #46

## [2026-12-15 20:18] Commit Summary

**Change Type:** Fix

**Scope:** `tests/test_cli_location.py`, `tests/test_location.py`

**Summary:**
The two remaining Windows failures after the suite fix: the product refuses a relative home on Windows as designed, but its error line quotes the path with native separators (`~\.task-tracker\tasks.json`) because it builds the quoted path with pathlib. The two assertions now mirror the platform separator with `.replace("/", os.sep)`, which is a no-op on POSIX.

**Rationale:**
Native separators in a Windows error message are standard platform behavior, not a contract change — the message text, the refusal, and the exit code are identical; only the separator is platform-native. The test assumed the POSIX separator, so the fix belongs on the test side. CI Tests run 49708575246 showed 2 failed, 507 passed, 21 skipped; this closes the last two.

**References:**

- CI Tests run 49708575246; plan Task 5; issue #46

## [2026-12-15 20:15] Commit Summary

**Change Type:** Fix

**Scope:** `tests/conftest.py`, `tests/helpers.py`, `tests/test_cli_location.py`, `tests/test_location.py`, `tests/test_locking.py`, `tests/test_task.py`, `tests/test_cli_delete.py`, `tests/test_cli_output.py`

**Summary:**
Make the test suite run correctly on Windows, the first platform where it ran for real (CI Tests run 49706146467: 24 failed, 493 passed, 4 errors; the real `msvcrt` locking and concurrency tests passed). The autouse home fixture now patches `USERPROFILE` on Windows, closing the gap M7 documented; a new `_set_home` helper sets both home variables so simulated-home tests hold on every
platform; the timezone fixture skips where `time.tzset` does not exist; permission-bit, `~user`, and `HOME=/` tests skip with stated reasons where the POSIX mechanism does not exist on Windows; two prompt-capture tests gained win32 guards for CPython's Windows `input()` routing; one binary pipe read normalizes CRLF. No product code changed.

**Rationale:**
The owner's stop-and-ask policy fixes test-infrastructure failures within the milestone and reserves product-behavior changes to the owner. Two genuine platform differences were found and are documented, not fixed: a dead-pipe write reports an error line on Windows instead of the quiet POSIX exit, and a path through a regular file maps to not-found instead of ENOTDIR. Both get
stated-reason skips and are reported to the owner in the final message.

**References:**

- CI Tests run 49706146467; plan Task 5; M7/M10 decided blocks; issue #46

## [2026-12-15 19:58] Commit Summary

**Change Type:** Feature

**Scope:** `.github/workflows/tests.yml`

**Summary:**
Extend the test workflow to the M11 architecture matrix: an include-only matrix pairs each runner with its platform label (`ubuntu-latest` →
linux-x64, `ubuntu-24.04-arm` → linux-arm64, `macos-latest` → macos-arm64, `windows-latest` → windows-x64), the job runs on `matrix.os` and
is named per platform, and `fail-fast: false` so one platform's failure never hides another's. Everything else — permissions, action pins,
`uv sync --locked`, and the coverage flag — is unchanged.

**Rationale:**
The owner's stop-and-ask policy requires seeing all platform failures to classify them as test infrastructure or product behavior, which
`fail-fast: false` guarantees. This is the first real execution of the suite on Windows, where the `msvcrt` locking path M10 pinned with
injection tests finally runs for real; a product-behavior failure stops the work and goes to the owner.

**References:**

- Plan Task 5; issue #46; M10 Decided block in `docs/implementation-plan.md`

## [2026-12-15 19:55] Commit Summary

**Change Type:** Feature

**Scope:** `.github/workflows/version-bump.yml`

**Summary:**
Wire the M11 release pipeline into the existing release path: the `bump` job now exposes its computed version as a job output, and a new `release` job calls `.github/workflows/release.yml` as a reusable workflow with `tag: v<version>` once the bump succeeded and produced a version. A skipped or failed bump (no qualifying commits) produces no release job, preserving current behavior.

**Rationale:**
A tag-push trigger cannot work: the bump job pushes the tag with the built-in `GITHUB_TOKEN`, and GitHub suppresses workflow runs for token-made events (builder-check finding). The reusable-workflow call is not suppressed, needs no PAT or extra secret, and keeps the single versioning path. Full verification is the Task 8 real merge, because a `workflow_call` cannot be dry-run without landing on `main`.

**References:**

- Plan Task 4; `release.yml` (Task 3); issue #46

## [2026-12-15 19:48] Commit Summary

**Change Type:** Fix

**Scope:** `SUMMARY.md`

**Summary:**
Third super-linter round, per CI Lint run 49704069445: the only remaining finding was the terminology rule's `yaml` → `YAML` for the two bare uses in the 19:43 entry; both are capitalized now. The hyphenated `check-yaml` mentions in the plan document are compounds the rule
does not flag, as earlier runs confirmed.

**Rationale:**
JSCPD, MD010, MD013, MD038, and prettier all passed on run 49704069445, so this entry is the last known blocker; no other content changed.

**References:**

- CI Lint run 49704069445; issue #46

## [2026-12-15 19:43] Commit Summary

**Change Type:** Fix

**Scope:** `docs/superpowers/plans/2026-12-15-m11-releases-only-distribution.md`, `SUMMARY.md`

**Summary:**
Second super-linter round, per CI Lint run 49703240810: the two remaining plan-document clones are gone — the negative-gate dispatch
verification lost its fence, and the Task 4 and Task 5 YAML snippets became prose (Task 5's prose now describes the include-only matrix
the ruling actually chose, not the os-list form). Hard tabs inside the PyInstaller command fence became spaces (MD010), a trailing space
inside a code span was removed (MD038), and the 19:37 entry is wrapped and reworded with backticked commands.

**Rationale:**
A fenced YAML snippet in the plan would clone the very file Tasks 4 and 5 write into the repository, because jscpd scans the whole
workspace at a zero threshold; prose with inline code removes the duplication before it exists. Hard tabs and code-span spacing are
markdownlint rules the plan document must satisfy like any other Markdown file in the repository.

**References:**

- CI Lint run 49703240810; plan Tasks 3–5; issue #46

## [2026-12-15 19:37] Commit Summary

**Change Type:** Fix

**Scope:** `docs/superpowers/plans/2026-12-15-m11-releases-only-distribution.md`, `SUMMARY.md`

**Summary:**
Clear the JSCPD clones super-linter's zero-tolerance gate found in the M11 plan document: the seven per-task commit-step blocks collapse into single lines (below the clone detector's minimum length, and the repetition was boilerplate the plan should not carry seven times), the verbatim `frozen_main.py` quote becomes a description plus a pointer to the committed file, and Task 8's closing
command block becomes a sentence. The 19:30 SUMMARY entry is wrapped under 400 characters and reworded around the terminology dictionary (`duplicate`, `filenames`).

**Rationale:**
Super-linter v8.7.0 runs jscpd with a bundled `threshold: 0` config, so any duplication fails the build, and the baseline-key escape hatches need super-linter v9. De-duplicating the documents keeps the repository zero-tolerance policy instead of weakening it with a custom `.jscpd.json`. The commit-step boilerplate was the largest source of clones and carrying it once in Global Constraints is
also the DRY shape the plan skill asks for.

**References:**

- CI Lint run 49702223057; plan Task 3; issue #46

## [2026-12-15 19:30] Commit Summary

**Change Type:** Fix

**Scope:** `.github/workflows/release.yml`, `docs/superpowers/`, `SUMMARY.md`, `TODO.md`, `docs/implementation-plan.md`

**Summary:**
Satisfy super-linter on the M11 files, found by CI Lint run 49699701510: the release workflow moves the tag input into an environment variable (zizmor template-injection), carries a justified `checkov:skip=CKV_GHA_7` for the maintainer-only dispatch trigger, and merges install and test into one uncached step to break a duplicate with `tests.yml`; the M11 documents wrap their
over-400-character lines, run through prettier, and use backticked filenames and the terminology super-linter expects (`repository`, `Bash`, `Markdown`). Pre-existing long lines that CI does not flag were left untouched.

**Rationale:**
Every failure came from new M11 content; develop's Lint was green. The checkov skip is justified because dispatch requires write access and the version-consistency gate constrains the tag input to versions the repository already declares, so a dispatched run cannot produce artifacts the normal path would not. The dispatch trigger itself is an owner-approved part of the disaster-recovery
design, so suppressing the generic check beats removing the path.

**References:**

- CI Lint run 49699701510; plan Task 3; issue #46

## [2026-12-15 19:13] Commit Summary

**Change Type:** Feature

**Scope:** `.github/workflows/release.yml`, `scripts/build-artifact.sh` (shfmt normalization), plan doc

**Summary:**
Add the M11 release workflow: a version-consistency gate (tag == `pyproject.toml` == leading `CHANGELOG.md` entry, tag must exist), a four-native-runner build matrix (Windows x64, macOS ARM64, Linux x64, Linux ARM64) running the test suite, an architecture assertion, `build-artifact.sh`, and a packaged-CLI smoke test, then a `release` job that collects the artifacts, extracts the
changelog section as notes, and creates a **draft** GitHub Release — publication stays a human click. Triggers are `workflow_call` (from the version bump; a tag-push trigger cannot work because GitHub suppresses runs for `GITHUB_TOKEN`-made events) and `workflow_dispatch` with a tag input for disaster recovery. Also folds in shfmt's canonical reformat of `build-artifact.sh` case
patterns.

**Rationale:**
The plan chose `workflow_call` + `workflow_dispatch` after the builder check found the tag-push trigger would never fire. `fail-fast: false` so one platform's failure never hides another's (the stop-and-ask policy needs all failures visible). The matrix uses include-only os/platform pairs — same four jobs as the plan's os list plus include, without merge subtleties. upload-artifact
v7.0.2 and download-artifact v8.0.2 are SHA-pinned per repository convention; their compatibility is exercised by the dispatch verification. The gate runs on dispatch too: the consistency check is the safety being verified, not friction.

**References:**

- Plan: `docs/superpowers/plans/2026-12-15-m11-releases-only-distribution.md` (Task 3)
- Issue #46; spec: `docs/superpowers/specs/2026-12-15-m11-releases-only-distribution-design.md`

## [2026-12-15 19:08] Commit Summary

**Change Type:** Feature

**Scope:** `pyproject.toml`, `uv.lock`, `packaging/frozen_main.py`, `scripts/build-artifact.sh`, `docs/implementation-plan.md`, plan doc

**Summary:**
Add the M11 packaging setup: a build-only `native` dev group with PyInstaller 6.22.3, `packaging/frozen_main.py` mirroring the console script (`sys.exit(main())` so exit codes propagate), and `scripts/build-artifact.sh VERSION OS ARCH` that builds the one-file executable, renames it to `dist/task-tracker-<version>-<os>-<arch>[.exe]`, and writes a sibling `.sha256` in `-c`-verifiable
format. Verified by a real macOS arm64 build: smoke sequence exits 0,0,0,0,0,2,2; checksum verifies with `shasum -a 256 -c`; usage errors exit 2.

**Rationale:**
The plan chose a thin script wrapping PyInstaller CLI flags over a committed spec file because `.gitignore` ignores `*.spec`. The entry is named `frozen_main.py`, not the plan's `frozen-main.py`, because pylint C0103 rejects hyphenated module names; the bare `task_tracker` import matches the pattern in `tests/`, which CI's pinned mypy/pylint accept. `--noconfirm` was added so reruns over
an existing `dist/` cannot hang on a prompt. Runtime `dependencies = []` is unchanged.

**References:**

- Plan: `docs/superpowers/plans/2026-12-15-m11-releases-only-distribution.md` (Task 2)
- Issue #46; spec: `docs/superpowers/specs/2026-12-15-m11-releases-only-distribution-design.md`

## [2026-12-15 19:03] Commit Summary

**Change Type:** Docs

**Scope:** `docs/implementation-plan.md`, `TODO.md`, `docs/superpowers/specs/`, `docs/superpowers/plans/`, `SUMMARY.md`

**Summary:**
Record the M11 releases-only distribution milestone: append the M11 section to the implementation plan (checkboxes mirroring issue #46's reduced acceptance criteria, the deferred paths, and the six owner decisions plus the stop-and-ask and real-release policies of 2026-12-15), prepend the milestone entry to `TODO.md`, and commit the owner-approved design doc and its implementation plan
under `docs/superpowers/`. Issue #46 itself was amended on GitHub the same day, before this plan.

**Rationale:**
The repository's rule is that decisions and milestone changes land in `docs/implementation-plan.md`, the matching issue, and `README.md` together, with a `TODO.md` entry before the milestone and a `SUMMARY.md` entry before each commit. The scope reduction (GitHub Releases only; PyPI, Homebrew, WinGet, and signing deferred) was made by the owner in conversation on 2026-12-15 and is
captured verbatim in the design doc so later milestones do not relitigate it.

**References:**

- Issue #46 (amended 2026-12-15)
- `docs/superpowers/specs/2026-12-15-m11-releases-only-distribution-design.md`
- `docs/superpowers/plans/2026-12-15-m11-releases-only-distribution.md`

## [2026-12-12 15:39] Commit Summary

**Change Type:** Docs

**Scope:** `README.md` and `SUMMARY.md`

**Summary:**
Address PR #44 review feedback by replacing both `--due 2027-01-15` walkthrough examples with `--due 2099-01-15`.

**Rationale:**
The previous example would stop working with `add` after 2027-01-15 because a past due date is now rejected. A far-future date keeps the copied command sequence valid in practice without changing the documented behavior.

**Verification:**

- `README.md` check: the old date is absent and `--due 2099-01-15` occurs exactly twice, once in each command walkthrough.
- `uv run pytest --cov=task_tracker --cov-fail-under=95`, `uv run pre-commit run --all-files`, and the pinned Super Linter fallback are run before pushing the review response.

**References:**

- PR #44 inline review comment `discussion_r4901004036`

## [2026-12-12 15:21] Commit Summary

**Change Type:** Fix

**Scope:** `tests/test_cli_add.py`, the CLI-usability plan, `TODO.md`, and `SUMMARY.md`

**Summary:**
Resolve the final review's pinned Super Linter findings: replace the one-method frozen-datetime test class with `SimpleNamespace`, use explicit `README.md` and `TODO.md` file references, and replace the plural Pyright diagnostic label with singular wording.

**Rationale:**
Pre-commit's local hooks did not run the CI Super Linter configuration, so textlint, pylint, and codespell findings survived the first commit. The test behavior and date rule are unchanged; the fixture still freezes `cli.datetime` and exercises `_today` for coverage.

**RED/GREEN Evidence:**

- RED: the pinned Super Linter fallback exited 2 with six textlint terminology findings, pylint R0903 for `_FrozenDatetime`, and one codespell finding.
- GREEN: focused textlint and codespell passed; the complete pinned Super Linter run on the final working tree exited 0, including Markdown, terminology, pylint, and codespell categories.

**Verification:**

- Full pytest passed 530 tests with 100% total coverage.
- Pyright, ruff check, ruff format check, and `uv run pre-commit run --all-files` passed.

**References:**

- `TODO.md`: 2026-12-12 Feature: Reject past due dates on add

## [2026-12-12 15:16] Commit Summary

**Change Type:** Feature

**Scope:** `src/task_tracker/cli.py`, add/update CLI tests, `README.md`, `TODO.md`, the approved design and plan, and `SUMMARY.md`

**Summary:**
Reject `add --due` dates before today's local calendar date with exit code 2 and no task file, while keeping today and future dates valid. Leave `update --due` permissive, preserve stored and restored overdue records, and replace past `README.md` examples with future dates.

**Rationale:**
The rule belongs at the add CLI boundary rather than in `Task`, so this change prevents new-task typos without changing domain, storage, restore, ordering, or update behavior. Calendar-date comparison accepts today all day, matching the selected due-date semantics.

**RED/GREEN Evidence:**

- RED: `uv run pytest tests/test_cli_add.py -q` produced 2 expected failures because yesterday was accepted; the first strict-monkeypatch run exposed a harness error, ruled on in the SDD ledger and corrected before this evidence.
- GREEN: focused add tests passed 23/23; combined add/update tests passed 74/74, including update's allowed past date.

**Verification:**

- `uv run pytest --cov=task_tracker --cov-fail-under=95`: 530 passed, 100% total coverage.
- `uv run pyright`: 0 errors, 0 warnings, 0 information diagnostics.
- `uv run ruff check .` and `uv run ruff format . --check`: passed.
- `uv run pre-commit run --all-files`: all hooks passed.

**References:**

- `TODO.md`: 2026-12-12 Feature: Reject past due dates on add

## [2026-12-12 14:50] Commit Summary

**Change Type:** Fix

**Scope:** `CHANGELOG.md`

**Summary:**
Correct the inherited release-changelog lint failures: replace `ids` with `IDs` and remove the extra terminal newline. No release entry, version, or change meaning is rewritten.

**Rationale:**
PR #42's Super Linter pipeline failed on these two release-file findings. The repository owner explicitly requested pipeline fixes before merge, so the minimal correction is authorized despite the release file's usual ownership.

**Verification:**

- RED: pinned Prettier and textlint each exited 1 on `CHANGELOG.md`; all-files pre-commit exposed the end-of-file failure.
- GREEN: pinned Prettier, textlint, Markdownlint, and codespell all exited 0 on `CHANGELOG.md`; `uv run pre-commit run --all-files` passed every hook without modifying a file.

**References:**

- `TODO.md`: 2026-12-12 Feature: CLI help, validation and readable listings

## [2026-12-12 14:40] Commit Summary

**Change Type:** Chore

**Scope:** `tests/helpers.py`, `tests/test_cli_add.py`, `tests/test_cli_update.py`, `TODO.md`, `SUMMARY.md`, and the CLI usability plan

**Summary:**
Centralize the duplicated add and update help assertions in one shared test helper and rewrap the branch-owned Markdown records. Keep release-owned `CHANGELOG.md` unchanged.

**Rationale:**
The duplicated help tests triggered pylint duplicate-code, while branch-owned long lines and terminology created avoidable CI findings. The cleanup is tests-only and documentation-only, with no product behavior change.

**Verification:**

- Focused add/update tests passed: 70 passed. Full pytest passed: 526 tests with 100% total coverage. Pyright and ruff check/format passed.
- The pinned Super Linter run passed Markdown, Prettier for all branch-owned Markdown, terminology, and Python linters after focused branch-record corrections. Its only remaining findings are the inherited release-owned `CHANGELOG.md` formatting and `ids` terminology findings.
- `uv run pre-commit run --all-files` still reports the inherited release-owned `CHANGELOG.md` end-of-file condition; the file was restored. Pre-commit over every branch-changed file passed all applicable hooks before this record; rerun it after this entry as required.

**References:**

- `TODO.md`: 2026-12-12 Feature: CLI help, validation and readable listings

## [2026-12-12 14:26] Commit Summary

**Change Type:** Docs

**Scope:** `README.md`, `TODO.md`, and `SUMMARY.md`

**Summary:**
Document installation with `uv tool install .`, installed-executable examples for every command, quoted multiword names, and mixed-case enum input.
Explain canonical case-insensitive choices, the shared six-column table, completion timestamps and reset placeholders, safe name escaping, and uninstallation without deleting project or global task files. Mark the three completed CLI-usability approach items.

**Rationale:**
The usage guidance reflects the installed CLI while preserving existing command, storage, ordering, and error contracts. Explicit data retention makes `uv tool uninstall task-tracker` safe to follow without implying that task files are removed.

**RED/GREEN Evidence:**

- RED: `grep -n '^## Usage' README.md`, `grep -nF 'uv tool uninstall task-tracker' README.md`, and `grep -ni 'case-insensitive' README.md` each exited 1. The obsolete `the date completed is not shown` statement was present at line 107.
- GREEN: the same checks found one Usage heading at line 87, the uninstall command at line 110, and case-insensitive guidance at line 129. The obsolete statement check exited 1, and `README.md` names ID, Status, Priority, Due, Completed, and Name.

**Verification:**

- `uv run pytest --cov=task_tracker --cov-fail-under=95` passed 526 tests with 100% total coverage; `uv run pyright` reported 0 errors and 0 warnings.
- `uv run pre-commit run --all-files` passed seven hooks but its end-of-file hook repeated the inherited edit to release-owned `CHANGELOG.md`. The file was restored unchanged. `uv run pre-commit run --files README.md TODO.md SUMMARY.md` passed every applicable hook over the complete Task 3 file set.
- `act push -j build --container-architecture linux/amd64 --env RUN_LOCAL=true --env DEFAULT_BRANCH=main` was unavailable with exit 127. The pinned Super Linter v8.7.0 Docker fallback ran with an equivalent explicit read-only Git `--mount`;
  its repeat exited 2 on pre-existing Markdown, terminology, formatting, and pylint findings. The new `README.md` line-length finding was fixed, and no `README.md` findings remained. Out-of-scope files, including `CHANGELOG.md`, were left unchanged.

**References:**

- `TODO.md`: 2026-12-12 Feature: CLI help, validation and readable listings

## [2026-12-12 14:15] Commit Summary

**Change Type:** Feature

**Scope:** `src/task_tracker/cli.py`, the shared CLI table test helper, list/printable/output/update tests, and `SUMMARY.md`

**Summary:**
Render every non-empty `list` and `list --all` result through one standard-library table with ID, Status, Priority, Due, Completed, and Name columns.
Show ISO completion timestamps and `-` placeholders, right-align only IDs, preserve whole multiword names, and size every column from its rendered header and cells. Add table-aware regression checks for ordering, escaping, Unicode, encoding fallback, empty listings, broken pipes, and reopening a DONE task.

**Rationale:**
A shared renderer gives both list forms one schema without adding a runtime dependency or changing domain, storage, locking, ordering, or `_show`.
Names are unsafe-character escaped and literal `|` delimiters become `\x7c` before cells are measured, preventing injected rows or columns while retaining correct padding.
`_printable` remains the final terminal- and stream-encoding-escaping path and leaves the resulting ASCII escape sequences undoubled.

**RED/GREEN Evidence:**

- RED: `uv run pytest tests/test_cli_list.py tests/test_cli_printable.py tests/test_cli_output.py tests/test_cli_update.py -q` produced 33 failures and 87 passes.
  The exact DONE fixture remained a borderless row without its completion date; parsed rows were empty and the new header, escaping, encoding, broken-pipe, and reopen checks failed against the old format. Expectations were not changed to match that output.
- GREEN: the same command passed all 120 focused tests, including the exact six-column table, visible completion date, dynamic equal-width lines, safe delimiters, and reopened-task placeholder.

**Verification:**

- `uv run pytest --cov=task_tracker --cov-fail-under=95` passed 526 tests with 100% total coverage; `uv run pyright` reported 0 errors and 0 warnings.
- `uv run pre-commit run --all-files` passed seven hooks but its end-of-file hook again removed the inherited extra terminal empty line from out-of-scope, release-owned `CHANGELOG.md`. That hook-made edit was restored, leaving the release file unchanged.
- `uv run pre-commit run --files src/task_tracker/cli.py tests/helpers.py tests/test_cli_list.py tests/test_cli_printable.py tests/test_cli_output.py tests/test_cli_update.py SUMMARY.md` passed every applicable hook over the complete Task 2 file set and left no formatting changes.

**References:**

- `TODO.md`: 2026-12-12 Feature: CLI help, validation and readable listings

## [2026-12-12 14:06] Commit Summary

**Change Type:** Feature

**Scope:** `src/task_tracker/cli.py`, the shared CLI test helper, add/update command tests, the approved CLI usability design and plan, `TODO.md`, and `SUMMARY.md`

**Summary:**
Clarify `add` and `update` name help with double-quote guidance and a `"Pay rent"` example. Normalize priority and status labels to uppercase before argparse checks the unchanged canonical choices, so every case variant stores the correct enum member while unknown values still exit 2 without writing task data. Add the approved three-task CLI usability design and implementation plan.

**Rationale:**
Normalizing at the CLI boundary accepts case-insensitive input without changing domain enums, stored JSON labels, storage behavior, or runtime dependencies. Retaining argparse `choices` keeps canonical error guidance and the existing exit-code contract. The invalid-value tests prove that near-matches remain invalid and that rejected commands do not create or rewrite files.

**RED/GREEN Evidence:**

- RED: `uv run pytest tests/test_cli_add.py tests/test_cli_update.py -q` produced 14 failures and 55 passes. Every priority/status normalization test failed on its lowercase input with argparse exit 2; the add/update help tests failed on absent quoting and case-insensitive guidance, and the existing update-help check failed on `new task name`.
- GREEN: the same command passed all 69 focused tests, including every enum case variant and every invalid-value no-write check.

**Verification:**

- `uv run pytest --cov=task_tracker --cov-fail-under=95` passed 521 tests with 100% total coverage; `uv run pyright` reported 0 errors and 0 warnings.
- `uv run pre-commit run --all-files` passed seven hooks but its end-of-file hook removed a pre-existing extra terminal empty line from the out-of-scope, release-owned `CHANGELOG.md`. That hook-made edit was restored. A follow-up pre-commit run over every Task 1 file passed all applicable hooks, leaving no task-file formatting changes.

**References:**

- `TODO.md`: 2026-12-12 Feature: CLI help, validation and readable listings

## [2026-12-12 13:12] Commit Summary

**Change Type:** Docs

**Scope:** `docs/implementation-plan.md`, `docs/superpowers/plans/2026-12-12-versioned-changelog.md`, the M9 `TODO.md` entry, `SUMMARY.md`, and GitHub issue #13

**Summary:**
Add a separate unchecked post-release criterion immediately after merge-back in M9 and issue #13, requiring the operator to open `README.md` on `main` and `develop` and confirm that the changelog link resolves to the generated root file. Integrate that criterion into the implementation plan's interfaces, RED/GREEN checks, mirroring instructions, and final unchecked-box wording.
Make Step 10 portable by deriving `COMMON_GIT_DIR` with `git rev-parse --git-common-dir` and `pwd -P`, using it for both read-only mount sides, and removing the author-specific path while preserving the pinned image, `.venv` mask, logging, and coverage requirements.

**Rationale:**
The final whole-branch review found that merge-back alone did not assign the specification's final link-resolution check to a release operator. It also found that the hardcoded common-Git path made the accepted Docker fallback specific to the author's checkout. Both fixes are documentation-only and leave the generated changelog and release automation untouched.

**Verification:**

- RED checks for the new local criterion, canonical directory assignment, and variable-based mount each exited 1 before editing; the author-specific path was present.
- GREEN checks prove one exact local criterion at `docs/implementation-plan.md:439`, immediately after merge-back, and one unchanged `v0.2.0` content criterion at line 436. Issue #13 read-back proves exactly one new criterion after merge-back, with only that insertion and every older criterion unchanged.
- The portable assignment and variable-based mount are present, and the author-specific path is absent from Step 10. Focused markdownlint, Prettier, textlint terminology, and codespell checks pass over all amended Markdown and this summary; three long paragraphs were rewrapped without changing content.
- `uv run pre-commit run --all-files` passes all eight hooks. This Markdown-only change does not require a full pytest rerun. The revised post-commit fallback command and coverage evidence are recorded in the task report.

**References:**

- `TODO.md`: 2026-12-12 Feature: M9 versioned changelog visibility
- Issue: #13

## [2026-12-12 13:00] Commit Summary

**Change Type:** Docs

**Scope:** `docs/superpowers/plans/2026-12-12-versioned-changelog.md` Step 10, the M9 `TODO.md` verification wording, and `SUMMARY.md`

**Summary:**
Keep the literal `act push -j build` command as the preferred full-lint verification when `act` is available, and explicitly accept the already-used direct Super Linter v8.7.0 Docker run when it is unavailable.
Record the common-Git read-only mount, `.venv` tmpfs mask, reproducible command and log path, zero-exit requirement, and committed-file-set requirement. Align the `TODO.md` entry and state that Act-specific workflow emulation remains unverified in the fallback.

**Rationale:**
The review ruling distinguishes the specification's required Markdown quality evidence from Act's workflow emulation. The direct pinned-image run supplies the required lint evidence, but the plan had to accept it explicitly rather than leave the literal Act-only requirement incomplete.
The amendment changes no host setup, release automation, generated changelog, `README.md` link, or M9 acceptance criterion.

**Verification:**

- RED checks for the tmpfs mount, Act-emulation limitation, and original fallback log path each exited 1 before the amendment. GREEN checks now find the command, limitation, and log path in Step 10; the literal Act command remains present.
- The required `README.md` link remains at `README.md:9`, and the exact M9 criterion remains at `docs/implementation-plan.md:436`.
- Markdownlint first reported two over-400-character paragraphs, at 552 and 488 characters. After content-preserving rewraps, focused markdownlint, Prettier, textlint terminology, and codespell checks pass for the amended plan, aligned `TODO.md` entry, and this summary.
- `uv run pre-commit run --all-files` passes all eight hooks. This Markdown-only amendment does not require a full pytest rerun.

**References:**

- `TODO.md`: 2026-12-12 Feature: M9 versioned changelog visibility
- Issue: #13

## [2026-12-12 12:53] Commit Summary

**Change Type:** Docs

**Scope:** `README.md`, `docs/implementation-plan.md`, `TODO.md`, `SUMMARY.md`, the versioned-changelog design and implementation plan, and GitHub issue #13

**Summary:**
Add the standalone `[Changelog](CHANGELOG.md)` link and one unchecked M9 acceptance criterion, mirrored exactly in issue #13, for verifying the generated `0.2.0` entry and its applicable Added, Fixed, and Changed sections. Include the design and implementation plan with Prettier and terminology corrections. Release automation and `CHANGELOG.md` remain untouched.

**Rationale:**
The generated changelog stays the single source of truth: the `README.md` link exposes it without creating a placeholder, and M9 verifies its contents only after the release workflow runs. Identical plan and issue criteria prevent release-scope drift.

**Verification:**

- Step 7 GREEN checks each print exactly one match: `README.md:9` and `docs/implementation-plan.md:436`. Issue #13 read-back confirms one identical criterion immediately after the release-PR item and preserves the merge-back item.
- Step 8: `./scripts/test_bump_version.sh` prints `All bump-version tests passed.` Step 9: `uv run pytest` passes 501 tests; the CI coverage invocation passes 501 tests with 100% total coverage. All eight pre-commit hooks pass.
- Direct markdownlint, Prettier, textlint terminology, and codespell checks pass over the changed Markdown and both new documents. Prettier first found two missing empty lines and textlint found bare file references; those findings were corrected and rerun to green.
- Step 10: the required `act` command is unavailable (`command not found`, exit 127). The same Super Linter v8.7.0 image runs directly in Docker with the host Git directory mounted and the local `.venv` hidden, matching the clean-checkout file set; it exits 0 with Markdown, terminology, and Biome checks successful.

**References:**

- `TODO.md`: 2026-12-12 Feature: M9 versioned changelog visibility
- Issue: #13

## [2026-12-12 11:52] Commit Summary

**Change Type:** Docs

**Scope:** `CLAUDE.md`, `README.md`, `SUMMARY.md`

**Summary:**
Both files now link to `ARCHITECTURE.md`, and the layer-description block in `CLAUDE.md` (the `list_path`/`_expanded` sentence and the three layer bullets) is
replaced by a pointer paragraph that also carries the same-pull-request rule, because no pull request template exists to carry it. The `README.md`
"Developer requirements" section gains one bullet.

**Rationale:**
The third acceptance criterion: each file links to the architecture document and no longer repeats the layer description, so the description lives in one
place only — `ARCHITECTURE.md` — and the other documents link to it.

**Verification:**
Markdown gate green (markdownlint, textlint and codespell silent; prettier "All matched files use Prettier code style!"); pre-commit 8/8 hooks passed;
pytest: 501 passed, `TOTAL 493 0 100%`. The grep checks show no module-placement detail left in `CLAUDE.md`; the survivors are the pointer paragraph, the
exit-code line, the coverage-patch line, plus two operational references the plan's expected list missed — the lint file-set convention at line 68 and the
Git branch `main` in the release-automation section at line 59 — neither a layer description.

**References:**

- `TODO.md`: 2026-12-12 Feature: ARCHITECTURE.md (#33)
- Issue: #33

## [2026-12-12 11:49] Commit Summary

**Change Type:** Docs

**Scope:** `ARCHITECTURE.md` (new), `SUMMARY.md`

**Summary:**
The file issue #33 asks for: the three layers and what belongs in each, the rule that they depend only downward (enforced by `tests/test_architecture.py`),
why `cli.py` stays one module and why there is no `Store` protocol, the three known leaks that remain after the review of PR #34, and the links — not copies —
to D1 to D6 and the M8 "Decided" block. The issue's fourth leak (the CLI wording in `location.py`) is not listed because that review fixed it.

**Rationale:**
One description in one place, per the issue: `CLAUDE.md`, the plan's M8 "Decided" block and the `TODO.md` entries could drift apart, so this file is now the
single description and the other documents link to it. The last line carries the same-pull-request rule from the issue's fourth acceptance criterion, because
no pull request template exists.

**Verification:**
Markdown gate green over the tracked file set (markdownlint, textlint and codespell silent; prettier "All matched files use Prettier code style!"); prettier
first flagged a missing trailing newline, fixed with `prettier --write` and re-run; pre-commit 8/8 hooks passed; pytest: 501 passed, `TOTAL 493 0 100%`.

**References:**

- `TODO.md`: 2026-12-12 Feature: ARCHITECTURE.md (#33)
- Issue: #33

## [2026-12-12 11:42] Commit Summary

**Change Type:** Docs

**Scope:** `TODO.md`, `docs/superpowers/plans/2026-12-12-architecture-md.md`, `SUMMARY.md`

**Summary:**
The paper for issue #33: the plan and the matching `TODO.md` entry. The plan pins the content of `ARCHITECTURE.md` section by section, the exact replacement
of the layer-description block in `CLAUDE.md`, the Markdown gate at the CI's own linter versions (markdownlint 0.49.0, textlint 15.7.1, prettier 3.8.4,
codespell 2.4.2, from the super-linter v8.7.0 image), and records the two corrections to the issue body: its fourth known leak (the CLI wording in
`location.py`) was fixed in the review of PR #34, and no pull request template exists, so the fourth acceptance criterion's template clause is vacuous.

**Rationale:**
The issue's acceptance criteria and the repository's paper-first convention (the M8 and split entries). The gate runs the same linters at the same versions CI
runs, so "passes the Markdown linters" is a command with an exit code, not an opinion; the suite re-runs at every commit as the invariant baseline.

**Verification:**
The Markdown gate green over the tracked file set (markdownlint, textlint and codespell silent; prettier "All matched files use Prettier code style!");
`uv run pre-commit run --all-files` passed all 8 hooks; `uv run pytest --cov=task_tracker --cov-report=term -q`: 501 passed, `TOTAL 493 0 100%`.

**References:**

- `TODO.md`: 2026-12-12 Feature: ARCHITECTURE.md (#33)
- Issue: #33

## [2026-12-10 22:02] Commit Summary

**Change Type:** Fix

**Scope:** `tests/helpers.py` (new), `tests/conftest.py`, eight `tests/test_cli_*.py` modules, `pyproject.toml`, `TODO.md`, `SUMMARY.md`

**Summary:**
The PR #38 review comment, fixed with its helper-module option. The eight command test modules no longer import from `conftest.py`: the shared clock constants, `BAD_ID_CASES`, `_ERRORS_FILE`, and the six helper functions now live in `tests/helpers.py`, and `conftest.py` keeps only the four fixtures pytest injects by name. `[tool.pytest.ini_options] pythonpath = ["tests"]` puts the
directory on `sys.path` for the session in every import mode, so `from helpers import ...` resolves under `prepend`, `append`, and `importlib` alike.

**Rationale:**
The reviewer reproduced the fragility: under `--import-mode=importlib` the eight modules failed to import, 313 of 501 tests collected, while the base branch collected 501 under the same flag — verified locally, both numbers. The pytest docs say test utility modules in the test tree are not importable under importlib, and that fixtures belong in `conftest.py`; `pythonpath` is the
documented, import-mode-independent mechanism. The factory-fixture option was declined: `BAD_ID_CASES` feeds `@pytest.mark.parametrize` at collection time, where fixtures are unavailable, and converting every call site would have broken the pure-move rule this branch was built under.

**Verification:**
501 passed under the default mode and `--import-mode=prepend`, `append`, and `importlib`, at 100% coverage. CI-version linters, pyright, pre-commit, JSCPD at threshold 0 (0 clones), and codespell are clean.

**References:**

- `TODO.md`: 2026-12-10 Fix: PR #38 review
- Issue: #32
- PR: #38

## [2026-12-10 21:20] Commit Summary

**Change Type:** Docs

**Scope:** `docs/superpowers/plans/2026-12-10-fix-test-count-wording.md`, `SUMMARY.md`

**Summary:**
A follow-up to the previous commit. The second textlint round flagged the fix plan's own prose — lowercase `markdown` where `Markdown` is wanted, `repo` where `repository` is wanted, and three bare `TODO.md` references — and the terms now follow the linter, with the round recorded in the plan's Step 6.

**Rationale:**
CI lints every Markdown file on the branch, so a plan written to fix lint failures has to pass the linters itself. The suite is unchanged: 501 passed, 100% coverage.

**References:**

- Issue: #32
- PR: #38

## [2026-12-10 21:10] Commit Summary

**Change Type:** Docs

**Scope:** `TODO.md`, `SUMMARY.md`, `docs/superpowers/plans/2026-12-10-split-test-cli.md`, `docs/superpowers/plans/2026-12-10-fix-test-count-wording.md`

**Summary:**
Two corrections prompted by the review of PR #38 and its first Lint run. The `TODO.md` entry and the split plan credited `tests/test_cli.py` with 501 tests; the file held 226 and 501 is the suite total, so both now say "226 of the suite's 501 tests," and the plan's move-procedure step no longer conflates the file's collected count with the suite total. Every suite-level "501" statement —
the SUMMARY entries, the gates — was checked and is correct as written; none was touched.

**Rationale:**
The PR's Lint job failed on the first push: MD013 flagged 33 lines over 400 characters — the plan's File Structure table, whose prettier-padded rows cannot wrap, plus ten SUMMARY paragraphs — and textlint flagged seven terms. The table became a nested bullet list, every over-long line was rewrapped at word boundaries, and the terms now follow the linter's suggestions (`line break`,
`empty line`, `ID`, `IDs`, backticked `TODO.md`, `trade-offs`). The fix's own plan is `docs/superpowers/plans/2026-12-10-fix-test-count-wording.md`. The suite is unchanged: 501 passed, 100% coverage.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py
- Issue: #32
- PR: #38

## [2026-12-10 20:12] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli.py` (removed), `tests/test_cli_output.py`, `tests/test_cli_location.py`, `docs/superpowers/plans/2026-12-10-split-test-cli.md`, `SUMMARY.md`

**Summary:**
The split of issue #32 is complete. The emptied `tests/test_cli.py` is removed, and its `# pylint: disable=too-many-lines` goes with it. The suite is unchanged at 501 tests and 100% coverage. The six `task_tracker.cli.load` / `save` / `locked` patch sites are intact — two in `test_cli_list.py`, one in `test_cli_delete.py`, three in `test_cli_concurrency.py` — and those tests pass. JSCPD
at threshold 0 reports 0 clones. Ruff, pyright, pre-commit, and the CI-version pylint, isort, black, flake8, mypy, ruff 0.15.17, and codespell are clean.

**Rationale:**
The split exposed one lint finding the pre-split tree did not have: pylint's duplicate-code check (R0801, enabled in CI because super-linter's default config disables only `import-error`) fired on the four identical assertion lines the two "delete with an unanswerable prompt" tests share — one drives stdin at `/dev/null`, the other a closed pipe, the same contract by two failure
mechanisms. In one module the cross-file check never saw them. The fix is a module-scoped `# pylint: disable=duplicate-code` with the reason beside it in `test_cli_output.py`, which keeps the test code byte-identical per the issue's pure-move rule; JSCPD still guards real clones. Also in this commit: `_snapshot` stays delete-private (the issue lists it as shared, but only the delete
section reads it), the plan file is prettier-reformatted, and the new location module's docstring wraps at 88 columns.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py
- Issue: #32

## [2026-12-10 20:05] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli_concurrency.py`, `tests/test_cli.py`

**Summary:**
The issue #27 concurrency tests move, byte for byte, from `tests/test_cli.py` into the new `tests/test_cli_concurrency.py` (6 tests), with their private `_commands_at_once` helper. The module imports `_answer_with` and `_stored` from `conftest` and keeps the three `task_tracker.cli.load` / `save` / `locked` patch sites verbatim — those tests passing is the proof the patch targets still
resolve. `tests/test_cli.py` now holds only its header and imports; the next commit removes it.

**Rationale:**
Issue #32's split, one module per command and concern. The suite is unchanged: 501 passed, 100% coverage.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py, step 3
- Issue: #32

## [2026-12-10 20:00] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli_location.py`, `tests/test_cli.py`

**Summary:**
The M7 `--global` and `--dir` tests move, byte for byte, from `tests/test_cli.py` into the new `tests/test_cli_location.py` (37 tests), with their private `_global_list`, `_directory_argument`, `existing_list` and `chosen` fixtures, and the PR #31 review block that follows them. The module imports `_answer_with`, `_assert_one_line_error`, `_listed_names` from `conftest`.
`tests/test_cli.py` loses `stat`, the import only that section used. The new module is named for the CLI options, not to replace `tests/test_location.py`, which keeps testing `list_path` at the infrastructure layer.

**Rationale:**
Issue #32's split, one module per command and concern. The suite is unchanged: 501 passed, 100% coverage.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py, step 3
- Issue: #32

## [2026-12-10 19:55] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli_delete.py`, `tests/test_cli.py`

**Summary:**
The M6 delete tests move, byte for byte, from `tests/test_cli.py` into the new `tests/test_cli_delete.py` (46 tests), with their private helpers `_save_three`, `_records`, `_never_asked`, `_Terminal`, `_make_corrupt`, `_make_a_directory`, and `_snapshot`. The module imports `BAD_ID_CASES`, `_ERRORS_FILE`, `_answer_with`, `_assert_one_line_error`, `_run_in_a_new_process`, `_stored` from
`conftest`, and keeps the one `task_tracker.cli.save` patch site verbatim. `tests/test_cli.py` loses `json`, `os`, and `Callable`, the imports only that section used.

**Rationale:**
Issue #32's split, one module per command and concern. `_snapshot` stays here although issue #32 lists it among the shared helpers: only this section reads it, and the criterion is that shared helpers live once in conftest. The suite is unchanged: 501 passed, 100% coverage.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py, step 3
- Issue: #32

## [2026-12-10 19:50] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli_update.py`, `tests/test_cli.py`

**Summary:**
The M5 update tests move, byte for byte, from `tests/test_cli.py` into the new `tests/test_cli_update.py` (37 tests), including the help-explanation test and the shared `BAD_ID_CASES` parametrization. The module imports `BAD_ID_CASES`, `CLOCK`, `DEC_1`, `NOV_1`, `OCT_1_NINE`, `OCT_5`, `_assert_one_line_error`, `_done`, `_stored` from `conftest`. `tests/test_cli.py` loses the imports only
that section used: `datetime`, `timedelta`, `takewhile`, `Priority`, `Status`.

**Rationale:**
Issue #32's split, one module per command and concern. The section's own `# --- M5: update ---` comment stays as the first line of the body. The suite is unchanged: 501 passed, 100% coverage.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py, step 3
- Issue: #32

## [2026-12-10 19:45] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli_printable.py`, `tests/test_cli.py`

**Summary:**
The PR #26 terminal tests move, byte for byte, from `tests/test_cli.py` into the new `tests/test_cli_printable.py` (38 tests): the control-character and escape-range matrices, the name that carries a line break, the look-alike text, and the unencodable output. The module needs nothing from `conftest`; `tests/test_cli.py` loses `_printable`, the import only that section used.

**Rationale:**
Issue #32's split, one module per command and concern. The section's own `# --- review of PR #26 ---` comment stays as the first line of the body, as in the output module. The suite is unchanged: 501 passed, 100% coverage.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py, step 3
- Issue: #32

## [2026-12-10 19:40] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli_output.py`, `tests/test_cli.py`

**Summary:**
The PR #26 output-failure tests move, byte for byte, from `tests/test_cli.py` into the new `tests/test_cli_output.py` (9 tests): the early reader, the closed pipe, the unreadable prompt, the failed write, the closed standard output, and the two `_discard_stdout` tests with their private `stdout_file` fixture and `_become_stdout` helper. The module imports `_ERRORS_FILE` and
`_run_in_a_new_process` from `conftest`. `tests/test_cli.py` loses the imports only that section used: `SimpleNamespace` and `_discard_stdout`.

**Rationale:**
Issue #32's split, one module per command and concern. The section's own `# --- review of PR #26 ---` comment stays as the first line of the body, as the plan allows. The suite is unchanged: 501 passed, 100% coverage.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py, step 3
- Issue: #32

## [2026-12-10 19:35] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli_errors.py`, `tests/test_cli.py`

**Summary:**
The error-contract tests move, byte for byte, from `tests/test_cli.py` into the new `tests/test_cli_errors.py` (22 tests): the corrupt-file matrix, the hostile stored key, the closed stderr, the unsavable name, and the directory where the list belongs. The module imports `_assert_one_line_error` from `conftest` and `json`, `sys`, `Path` from the standard library. `tests/test_cli.py`
keeps every other section and loses no import.

**Rationale:**
Issue #32's split, one module per command and concern. The module docstring wraps at two lines because the CI flake8 and black hold lines to 88 characters; the plan's one-line version would have failed them. The suite is unchanged: 501 passed, 100% coverage.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py, step 3
- Issue: #32

## [2026-12-10 19:30] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli_list.py`, `tests/test_cli.py`

**Summary:**
The `list` command tests move, byte for byte, from `tests/test_cli.py` into the new `tests/test_cli_list.py` (19 tests), along with their two private helpers `MAIN_CASE_ORDER` and `_save_main_case`. The new module imports eight clock constants and `_assert_one_line_error`, `_done`, `_listed_names` from `conftest`; it holds two of the six `task_tracker.cli.load` patch sites, which move
verbatim. `tests/test_cli.py` keeps every other section and loses no import.

**Rationale:**
Issue #32's split, one module per command and concern. The suite is unchanged: 501 passed, 100% coverage.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py, step 3
- Issue: #32

## [2026-12-10 19:25] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli_add.py`, `tests/test_cli.py`

**Summary:**
The `add` command tests, the bare-command test, and the top-level help test move, byte for byte, from `tests/test_cli.py` into the new `tests/test_cli_add.py` (12 tests). The new module imports `NOV_2` and `NOV_2_TIMED` from `conftest` and nothing else shared. `tests/test_cli.py` keeps every other section.

**Rationale:**
Issue #32's split, one module per command and concern. ruff sorts `from conftest import ...` into the third-party block beside `pytest`; the plan's Review Focus 2 makes CI isort's classification of `conftest` an open question, settled by running the CI-version isort over the changed files before this commit and by the final task's full linter gate. The suite is unchanged: 501 passed,
100% coverage.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py, step 3
- Issue: #32

## [2026-12-10 19:20] Commit Summary

**Change Type:** Test

**Scope:** `tests/conftest.py`, `tests/test_cli.py`, `tests/test_location.py`

**Summary:**
The shared test infrastructure moves from `tests/test_cli.py` into a new `tests/conftest.py`: the `project`, `home`, `_plain_help` and `fixed_clock` fixtures, the twelve clock constants, `_stored`, `_done`, `_listed_names`, `_assert_one_line_error`, `_answer_with`, `_run_in_a_new_process` with `_ERRORS_FILE`, and `BAD_ID_CASES`. `tests/test_location.py` loses its own `home` fixture; its
two tests take the conftest autouse fixture by name. `tests/test_cli.py` imports the shared names from `conftest` and keeps every command section for now.

**Rationale:**
Issue #32's first acceptance criterion needs the shared fixtures and helpers to live once in `tests/conftest.py`. Every moved definition is byte-identical. `_ERRORS_FILE` came along with `_run_in_a_new_process` because the output and delete sections both read it, and the `home` docstring now says "any module" because the autouse fixture is global. The suite is unchanged: 501 passed, 100% coverage.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py, step 2
- Issue: #32

## [2026-12-10 19:15] Commit Summary

**Change Type:** Docs

**Scope:** `TODO.md`, `docs/superpowers/plans/2026-12-10-split-test-cli.md`

**Summary:**
The paper for splitting `tests/test_cli.py` per issue #32: a `TODO.md` entry and the implementation plan. The plan has twelve tasks: `tests/conftest.py` first, then one module per command and concern (`add`, `list`, `errors`, `output`, `printable`, `update`, `delete`, `location`, `concurrency`), then the removal of the emptied `test_cli.py` behind the full gate.

**Rationale:**
The split is a pure move with objective gates — 501 tests, 100% coverage, JSCPD at threshold 0, the CI-version linters — so every task ends in a verifiable commit and a deviation is visible. The plan's shared-vs-private table decides what `conftest.py` holds; `_snapshot` stays delete-private because only the delete section uses it, a decision recorded against the issue's helper list.

**References:**

- `TODO.md`: 2026-12-10 Feature: Split tests/test_cli.py
- Issue: #32

## [2026-12-09 16:38] Commit Summary

**Change Type:** Docs

**Scope:** `AGENTS.md`, `README.md`, `SUMMARY.md`, `TODO.md`, `docs/implementation-plan.md`

**Summary:**
Fix the Markdown failures reported by PR #36's Lint job. Use the terminology that textlint requires, format the file references, remove the unused `[fcntl]` and `[msvcrt]` definitions from `TODO.md`, replace the code span with trailing whitespace, and apply Prettier to `AGENTS.md`.

**Rationale:**
The exact CI tools reproduced three markdownlint errors, forty textlint errors, and the Prettier difference before the fix. The complete Super Linter v8.7.0 job passes on a clean checkout after it. The 501 tests still pass with 100% coverage, as do Ruff, Pyright, the pre-commit hooks, and the version bump regression suite.

**References:**

- `TODO.md`: 2026-12-08 Fix: Concurrency lock (#27), step 8
- Issue: #27
- PR: #36

## [2026-12-08 22:58] Commit Summary

**Change Type:** Docs

**Scope:** `SUMMARY.md`, `TODO.md`, `README.md`, `docs/implementation-plan.md`

**Summary:**
A mechanical rewrap of the #27 entries that ran past 400 characters: 19 paragraph lines here, 3 bullets in the `TODO.md` entry, 2 in `README.md` and 1 in the plan's "Decided" block. The text does not change; bullet prefixes and the two-space continuation indent follow each file's existing style.

**Rationale:**
`CLAUDE.md` says super-linter's markdownlint holds Markdown lines to 400 characters, and the longest lines this repository has passed with reach about 411, while some of the #27 entries reached 1088.
The wrap ran as a script at word boundaries inside the #27 content only, so the pre-existing long lines are untouched. The first version of the script dropped the bullet prefix of the bullets it wrapped; the diff review caught it, the files were reverted and the script re-run with the prefix kept.

**References:**

- `TODO.md`: 2026-12-08 Fix: Concurrency lock (#27), step 7
- Issue: #27

## [2026-12-08 22:48] Commit Summary

**Change Type:** Docs

**Scope:** `README.md`, `docs/implementation-plan.md`, `CLAUDE.md`, `AGENTS.md`, `pyproject.toml`

**Summary:**
Step 7 of #27, the docs half of it, with the code steps already on this branch. The M10 section's nine acceptance boxes are ticked, each backed by a passing test or by the "Decided (2026-12-08)" record. `README.md` replaces the "a task can be lost" limit line with what the commands now do: `add`, `update` and `delete` serialise on the list's lock, a stuck-but-alive holder is waited on
and a dead one is not, `list` takes no lock and `delete` holds none across its prompt. A new "Concurrent writes" bullet in App requirements names the hidden owner-only `.tasks.json.lock`, says it stays and is safe to delete only when no command runs, puts it in `.gitignore` beside the temporary-file pattern, and names the two mechanisms per platform. `CLAUDE.md` and `AGENTS.md` list
`locking.py` and the `cli.locked` patch seam. The `pyproject.toml` classifiers gain Windows and Linux beside macOS, which is the platform decision the owner made on 2026-12-08 recorded in package metadata.

**Rationale:**
The project rule is that the plan, the matching issue and `README.md` change together, and the README's limit line was the user-facing half of #27; leaving it would now be false. The classifiers are metadata only, so `uv.lock` does not change. The lockfile gets the same `.gitignore` treatment as the `.tasks.json.*.tmp` pattern because it is the same kind of artifact: hidden, beside
the list, and never needed in a repository.

**References:**

- `TODO.md`: 2026-12-08 Fix: Concurrency lock (#27), step 7
- Issue: #27

## [2026-12-08 22:47] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli.py`

**Summary:**
The pin for M10's `list` acceptance box, ahead of the docs commit that ticks it: `list` reads without taking a lock and leaves no `.tasks.json.lock` behind. The test stores one task, runs `main(["list"])`, and requires exit code 0 with no lockfile in the directory. It passes at once, which is the point: it catches the mutation of wrapping `_list` in `locked`, which would make every
read take a write-lock and leave lockfiles behind in read-only workflows.

**Rationale:**
A save replaces the file in one step (`os.replace`), so a reader always sees a complete list and needs no lock; locking readers would tax every read for no gain, and the M10 "Decided" block records that. M7's "list on a missing directory creates nothing" already fails transitively if `list` locks, because the lock creates the directory, but the box asks for a direct pin and this is it.

**References:**

- `TODO.md`: 2026-12-08 Fix: Concurrency lock (#27), step 7
- Issue: #27

## [2026-12-08 22:41] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_locking.py`

**Summary:**
Step 6 of #27. Two tests drive the Windows path of `locked` with a fake `msvcrt`, and the total coverage returns to 100% with them. The first makes the fake refuse the byte twice, as another process holding it would, and accepts the third try: the calls must be two refused `LK_NBLCK` attempts, one accepted, then one `LK_UNLCK` when the block ends, with a positive wait recorded between
the refusals. The second uses a fake that moves the file position after every call, a pessimistic guess about the real CRT, so a loop that skipped the re-seek before each attempt would record a nonzero position and fail.

**Rationale:**
CI runs on ubuntu-latest only, so the real `msvcrt` cannot be exercised anywhere in this project; the owner accepted that on 2026-12-08 and the fake is what stands in. It pins our logic — the retry, the wait, the seek, the unlock — and not the operating system's; whether the real CRT moves the position and whether Windows releases a lock when a process dies stay documented assumptions,
not measured facts. A `SimpleNamespace` stands in for the module because `import msvcrt` takes whatever `sys.modules` holds (checked on 2026-12-08) and the type checkers then read its attributes from the literal; the `ModuleType` with assigned attributes failed pyright and mypy. The `time` stub records the sleeps so the test can require that the loop waits without pinning the 50 ms
value, which is a tunable, not a behaviour.

**Bugfix Context:**
Issue #27's Windows half: the platform decision (flock on POSIX, msvcrt with a retry loop on Windows) is the owner's of 2026-12-08, and this step is the acceptance box "its wait-and-retry logic is pinned by a fake msvcrt in the tests, because CI cannot run the real one".

**References:**

- `TODO.md`: 2026-12-08 Fix: Concurrency lock (#27), step 6
- Issue: #27

## [2026-12-08 22:33] Commit Summary

**Change Type:** Fix

**Scope:** `src/task_tracker/cli.py`, `tests/test_cli.py`

**Summary:**
Step 5 of #27. `_delete` now holds `locked(path)` around its re-read-to-save window: the list is read again after the answer, the shown-task check and the save happen under one hold of the lock, and the lock is released before the line is returned. The prompt itself stays outside the lock, as M6 decided: a lock held across a person waits on whoever is typing. Two tests: one records the
event order of `load`, `locked` and `save` through the same patch seam the other command tests use and requires `["load", "lock", "load", "save", "unlock"]`; the other drives a real `delete` process and adds a task while its prompt is open, then answers "y".

**Rationale:**
The wiring test was written first and watched failing: the events were `["load", "load", "save"]` with no lock at all. The process test hung its first two runs, and `sample` on the stuck children showed why: the parent sat in `_textiowrapper_readline` and the child in `builtin_input → PyFile_GetLine → read`, a deadlock around the prompt. The prompt ends in a space, not a newline, so
`readline` waits for a line break that never comes; `read1` on the raw pipe returns as soon as any bytes are there. The child also runs under `-u`, because `input` writes the prompt to a stdout the test cannot promise is flushed. The process test passes against the unlocked code too — M6's re-read already keeps an add that finished before the answer — so it is a pin of the end-to-end
behaviour, and the wiring test is the red-first proof that the lock covers the window a concurrent command can hit. A process-level race between the re-read and a concurrent save cannot be forced deterministically, which is why the wiring test pins the order instead.

**Bugfix Context:**
Issue #27 named `delete` as carrying the same window ("The same read-modify-write applies to update (M5) and delete (M6) when they exist"). With this commit all three write commands hold the lock, and the two remaining acceptance criteria of #27 are pinned by steps 2 and 3.

**References:**

- `TODO.md`: 2026-12-08 Fix: Concurrency lock (#27), step 5
- Issue: #27

## [2026-12-08 22:14] Commit Summary

**Change Type:** Fix

**Scope:** `src/task_tracker/cli.py`, `tests/test_cli.py`

**Summary:**
Step 4 of #27. `_update` now runs its load, find, Task.update and save inside `locked(path)`, so two updates at the same moment serialise instead of each writing the whole list from the same read. The new test starts `update 1 --name ...` and `update 2 --name ...` at once over a stored pair and requires both changes stored with both exit codes 0. The helper `_adds_at_once` became
`_commands_at_once`, which takes the command lines; the `add` and dead-holder tests use it unchanged in behaviour.

**Rationale:**
The test was written first and watched failing against the unlocked command: 4 of 7 runs lost one of the two changes while both children still exited 0, the same silent loss as #27. After the lock it passed 8 of 8. The lock goes around the whole window again, and the no-change path returns from inside it, which releases the lock as any exit does. Its old comment, which named #27 as an
open window for a command that changed nothing, now says what is true: nothing is written, so there is no save to lose to.

**Bugfix Context:**
Issue #27 named `update` as carrying the same read-modify-write window as `add` ("The same read-modify-write applies to update (M5) and delete (M6) when they exist"); both exist now, and this closes the window for `update`. `delete` follows in the next step.

**References:**

- `TODO.md`: 2026-12-08 Fix: Concurrency lock (#27), step 4
- Issue: #27

## [2026-12-08 22:09] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_cli.py`

**Summary:**
Step 3 of #27, pinning its second acceptance criterion: a process that died while holding the lock must not make the next command wait forever. A child takes the lock through `locked` itself, prints `ready`, and is SIGKILLed while it holds it; the next `add` then finishes inside its 30 s wait, stores its task, and finds the lockfile still beside the list. The test passes at once after
step 2, which is the point: it pins the kernel release through a real crash and a real timeout.

**Rationale:**
SIGKILL is the hardest death a process can have: no cleanup handler runs, so only the operating system can release the lock, and that is the property the acceptance criterion is about. The add waits with a timeout, so a lock that never comes free fails the test with `TimeoutExpired` instead of hanging the run; the helper kills the stuck child when the block ends. This test is also why
`O_EXCL` was rejected in the plan: a crash would leave a stale lockfile here, and the next command would fail or wait on a holder that no longer exists.

**Bugfix Context:**
Issue #27, acceptance criterion 2. The root fix landed in the previous two commits; this commit adds the guarantee's test only.

**References:**

- `TODO.md`: 2026-12-08 Fix: Concurrency lock (#27), step 3
- Issue: #27

## [2026-12-08 22:07] Commit Summary

**Change Type:** Fix

**Scope:** `src/task_tracker/cli.py`, `tests/test_cli.py`

**Summary:**
Step 2 of #27, its first acceptance criterion. `_add` now runs its load, Task construction and save inside `locked(path)`, so two `add` commands at the same moment serialise instead of each writing the whole file. The new test starts 20 `add` child processes at once in an empty directory and requires 20 tasks with the IDs 1 to 20 and 20 exit codes of 0; the helper kills and reaps every
child when the block ends, so a hung command fails the test instead of hanging the run. The issue's own script, run by hand after the fix, kept 20 of 20 tasks with 20 distinct IDs in three runs; the new test passed 5 runs in a row.

**Rationale:**
The test was written first and watched failing against the unlocked code: 8 of 8 runs lost tasks (17 of 20 in the run checked; the assertion that failed was `len(tasks) == 20` while all 20 children still exited 0, the "nothing is reported" half of #27). The lock goes around the whole load-to-save window, not just the save, because two commands may both read the same stale list even
when each write is atomic. The children's streams go to devnull: 20 of them sharing the `errors.txt` the other helper writes would overwrite it, and none may block on an unread pipe.

**Bugfix Context:**
Root cause (issue #27, reproduced 2026-12-08): `add` reads the whole task file, appends one task and writes the whole file back, with nothing serialising two commands, so the second save replaces the first and both take the same ID. `save`'s atomic replace protects one write, not the read-modify-write window. Step 1 added the lock; this step wires `add` to it. `update` and `delete`
follow in steps 4 and 5.

**References:**

- `TODO.md`: 2026-12-08 Fix: Concurrency lock (#27), step 2
- Issue: #27

## [2026-12-08 22:01] Commit Summary

**Change Type:** Feature

**Scope:** `src/task_tracker/infrastructure/locking.py`, `tests/test_locking.py`

**Summary:**
Step 1 of #27. `locked(path)` is a context manager that holds an exclusive lock on a hidden sibling `.tasks.json.lock` of the resolved list file, from before the command's `load` to after its `save`. It creates the directory above the list with mode 0o700 and the lockfile with mode 0o600, and never deletes the lockfile. POSIX takes `fcntl.flock(LOCK_EX)`, which blocks and which the
kernel releases when the holder dies; Windows takes `msvcrt.locking(LK_NBLCK)` in a retry loop that waits 50 ms between attempts and does not cap. Seven tests in the new `tests/test_locking.py` pin the lockfile's name, place and modes, the resolved path, exclusion within a process and across processes, and the release when the block raises. The commands do not use it yet; steps 2 to 5
wire `add`, `update` and `delete` to it.

**Rationale:**
The mechanism and the platforms are the owner's decisions of 2026-12-08 (the "Decided" block of the plan's M10 section): flock plus msvcrt over `O_EXCL`, whose stale lock fails the second acceptance criterion, and over compare-before-replace, whose race remains. The lockfile is a hidden sibling that is never deleted, because unlinking it could let two processes hold locks on different
inodes of one name, and it sits beside the list because `--dir` lists live where the user puts them. The dispatch reads `sys.platform` at call time and the Windows bodies sit behind `if sys.platform == "win32":` guards: pyright and mypy 2.1.0 both skip those branches off Windows (probed on 2026-12-08, `msvcrt` resolves to nothing there), so no suppression comment is needed, and one
`sys.platform` patch drives the Windows path in the step 6 injection tests. The platform imports are inside their functions because `fcntl` does not exist on Windows and `msvcrt` nowhere else, while the module must import on both. Coverage is 97% with the Windows bodies uncovered until step 6; the CI gate is 95%.

**Bugfix Context:**
Root cause of #27, reproduced on 2026-12-08 (13 of 20 tasks survived one run of the issue's script): `_add` loads the whole file, appends one task and saves the whole file, and nothing serialises two commands, so the second save replaces the first and both take the same ID. This commit adds the lock; the wiring comes next.

**References:**

- `TODO.md`: 2026-12-08 Fix: Concurrency lock (#27), step 1
- Issue: #27

## [2026-12-08 21:42] Commit Summary

**Change Type:** Docs

**Scope:** `TODO.md`, `docs/implementation-plan.md`, `CLAUDE.md`, `AGENTS.md`

**Summary:**
Issue #27 is planned and nothing is built yet. `TODO.md` gets the entry for 2026-12-08 with the mechanism, scope and platform decisions the owner made on 2026-12-08 (flock on POSIX, an msvcrt retry loop on Windows, the lock around `add`, `update` and `delete`, and `locked(path)` as an `infrastructure` context manager), eight steps, one commit each, and the costs they accept. The plan's
M10 section gets nine acceptance boxes and a "Decided (2026-12-08)" block, which is also the record the issue's third acceptance box asks for. `CLAUDE.md` and `AGENTS.md` say M0 to M10.

**Rationale:**
The issue left three mechanisms open and the M8 decided block left the lock's shape open ("decided in #27"). The owner picked them interactively on 2026-12-08 from pros and cons: flock plus msvcrt over `O_EXCL` (a stale lock fails the second acceptance box) and over compare-before-replace (the race remains), with the Windows path shipping untestable in CI as an accepted cost.
`msvcrt.locking(LK_LOCK)` was checked against the CPython docs with Context7: it gives up after 10 attempts of 1 s, so the Windows side needs its own retry loop. The bugfix branch name follows the global GitFlow rule for a fix to code that is not in production.

**Bugfix Context:**
Root cause, reproduced on 2026-12-08 (13 of 20 tasks survived one run of the issue's script): `_add` loads the whole file, appends one task and saves the whole file, and nothing serialises two commands, so the second save replaces the first and both take the same ID. `save`'s atomic replace protects one write, not the read-modify-write window. The fix holds an exclusive lock on a
sibling `.tasks.json.lock` from load to save.

**References:**

- `TODO.md`: 2026-12-08 Fix: Concurrency lock (#27)
- Issue: #27

## [2026-11-15 20:43] Commit Summary

**Change Type:** Docs

**Scope:** `SUMMARY.md`

**Summary:**
The headings of the six entries written earlier in the PR #34 review round now carry the times of their commits (20:24, 20:25, 20:27, 20:28, 20:31 and 20:37). The text of the entries does not change.

**Rationale:**
I wrote those six times from memory of how long the work took, and did not read the clock, so they ran ahead of it: four were later than the commit they describe, and the last was 21:26 when the clock said 20:37. A commit log whose times cannot be trusted is worse than none, because the next reader will trust it.
The times come from `git log` (author date, to the minute), and from here each heading is read from `date` before the entry is written.
The newer entries (20:41, 20:42 and this one) were read from the clock and are not touched.

**References:**

- `TODO.md`: 2026-11-15 Fix: PR #34 review, step 8
- PR: #34

## [2026-11-15 20:42] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_architecture.py`

**Summary:**
The `# pylint: disable=missing-function-docstring` at the top of `tests/test_architecture.py` now has its reason on the line above it: "Test names state the intent, so per-test docstrings would only repeat them." It is the same line the four other test modules carry.

**Rationale:**
Review comment #6 on PR #34 was right. The project `CLAUDE.md` says pylint suppressions are inline with the reason beside them, and this was the only test module with a bare one. A comment-only change: the CI-version Python gate (nine tools on 17 files) and the 486 tests are unchanged, and no new test is needed.

**References:**

- `TODO.md`: 2026-11-15 Fix: PR #34 review, step 7
- PR: #34, review comment on `tests/test_architecture.py` line 7

## [2026-11-15 20:41] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_architecture.py`

**Summary:**
The architecture test now also keeps each layer to its job. `domain` may not import `os`, `sys`, `pathlib`, `json`, `tempfile`, `shutil` or `argparse`, and may not call `print`, `open` or `input`.
`infrastructure` may not import `argparse`. 26 new cases: 14 the check must flag, 9 it must accept (look-alikes such as `ossified` and `console.print`), a pair for `infrastructure`, and two that walk the real layers.

**Rationale:**
Review comment #5 on PR #34 was right: the check only looked at `task_tracker.*` imports, so `import json`, `from pathlib import Path` or `import sys` in `domain/` passed, although `domain/__init__.py` promises "no files and no terminal". A convenience `Path` read in `task_list.py` is the likeliest slip.
One addition goes past the comment's list: the reviewer names a `print` as a likely slip, and `print` and `open` need no import, so an import list cannot see them. The check also names those three built-ins for `domain`. It is a tripwire and not a proof: `p = print` and an import of `socket` or `subprocess` get past it.
An allow-list for `domain` would be stricter, but every new standard-library import would fail it, so it is not built.
The code that reads imports is shared (`_imports`), and so is the walk over a layer's files (`_layer_sources`), so the new check does not copy the old one (JSCPD counts a copy as a failure).
Test first: all 26 failed with `NameError` (`_io_uses`, `_IO_IMPORTS`), the 14 earlier tests passed.
Then 22 breaks of the check each turned a test red:
each of the seven names and the three calls dropped from its list, the `infrastructure` list emptied, imports never flagged, a module compared whole instead of by its top name, a prefix match, calls never flagged, every other call flagged, method calls counted, a relative import not noticed, the downward rule never flagging,
the bare package accepted, import statements not read, and an empty layer not noticed.
Four more breaks in the real files (a `json` import, a `Path` import and a `print` in `domain/task_list.py`, `argparse` in `infrastructure/storage.py`) each turned the walk test red.
`CLAUDE.md` now lists what the test enforces.

**References:**

- `TODO.md`: 2026-11-15 Fix: PR #34 review, step 6
- PR: #34, review comment on `tests/test_architecture.py` line 18

## [2026-11-15 20:37] Commit Summary

**Change Type:** Refactor

**Scope:** `infrastructure/location.py`, `cli.py`, `tests/test_location.py`, `tests/test_cli.py`, plan and `TODO.md`

**Summary:**
The CLI hint "use --dir with a full path" moves out of `infrastructure`. `location.py` raises a new `HomeDirectoryError(ValueError)` with the reason only, and `main` adds the hint when it prints that error. The output is the same, byte for byte.

**Rationale:**
Review comment #4 on PR #34 was right: `infrastructure` named a command line option, and the comment beside it named `main`, so the layer rule that `tests/test_architecture.py` enforces (imports only) could not see it. The PR text listed it as a known leak. It was cheap to remove now, and the plan's "messages move byte for byte" rule still holds because the text a user sees does not change.
The reviewer's other point is also true: for `--dir ~nosuchuser/x` the hint repeats the flag the user just used, though "with a full path" is the useful part. I kept the text, because changing the words is a change of output that M8 does not make. The caller now owns the advice, so reworded advice is a one-line change in `cli.py`.
Test first: two tests through `main` pin the whole line for both reasons (no home directory found, and a relative `HOME`), and they passed before and after. Two unit tests in `tests/test_location.py` check that the bare reason has no hint, and they failed with `cannot import name 'HomeDirectoryError'` first.
With only the `location.py` half done the two pins failed with the hint missing, which showed they guard the right thing.
Seven breaks on purpose each turned a test red: the hint never added, added to every error, added to every `ValueError`, its text changed, the new error no longer a `ValueError` (it ends in a traceback), the hint put back inside `location.py`, and a plain `ValueError` raised.
The plan's "known leak" sentences and the M8 risk bullet in `TODO.md` now say it was removed.

**References:**

- `TODO.md`: 2026-11-15 Fix: PR #34 review, step 5
- PR: #34, review comment on `infrastructure/location.py` line 33

## [2026-11-15 20:31] Commit Summary

**Change Type:** Refactor

**Scope:** `infrastructure/location.py`, `tests/test_location.py`

**Summary:**
`list_path` now raises `ValueError` when it is given both `use_global=True` and a `directory`, and `tests/test_location.py` is new: six tests that call `list_path` directly (the current directory, `--global`'s path, a directory, a relative directory, a `~` directory, and the refusal).

**Rationale:**
Review comment #3 on PR #34 was right, and I reproduced it: `list_path(use_global=True, directory=Path("/x"))` returned `~/.task-tracker/tasks.json` and ignored `directory`. The only thing that stopped it was argparse's mutually exclusive group in `cli.py`.
When M8 moved the choice into a public function with no argparse, the rule went with it, and a second caller (a test helper, the install command) could write to the global file while asking for another list.
Two ways to fix it were weighed. A signature that cannot express both (`directory` plus a separate `global_list()`) is stricter, but it changes `main` and every place that builds the arguments. A `ValueError` is three lines.
I took the second: argparse still refuses both options first with exit 2, so no command-line behavior changes, and the new error is reachable only from another caller. The text names neither flag, because `infrastructure` should not know the CLI's words.
Test first: the refusal test failed with `DID NOT RAISE ValueError`, the other five passed because the code existed. Seven breaks on purpose each turned a test red: the refusal removed, the refusal firing for a directory alone, the hidden directory dropped from the global path, `.absolute()` dropped, the `~` not expanded, the directory ignored, and the list name changed.

**References:**

- `TODO.md`: 2026-11-15 Fix: PR #34 review, step 4
- PR: #34, review comment on `infrastructure/location.py` line 37

## [2026-11-15 20:28] Commit Summary

**Change Type:** Docs

**Scope:** `domain/task_list.py`

**Summary:**
The `next_id` docstring said that "a gap left by a delete is not reused". That holds only below the highest ID. It now says: a gap below the highest ID is not reused, and deleting the highest ID frees it again, so the next task gets it.

**Rationale:**
Review comment #2 on PR #34 was right, and the sentence contradicted `README.md` ("an ID can be reused: deleting the highest-numbered task frees its ID") and decision D5 in the plan. It was a one-line note inside the private `_add` in `cli.py`, and it became the contract of a public domain function when M8 moved it.
A later caller (a lock, an undo) could have relied on IDs never coming back. Both cases are pinned by `test_next_id_is_the_highest_id_plus_one` (`[1, 2]` gives 3, `[1, 3]` gives 4), which the previous commit added.
The wording is the reviewer's, with the second sentence split off to keep the lines short.

**References:**

- `TODO.md`: 2026-11-15 Fix: PR #34 review, step 3
- PR: #34, review comment on `domain/task_list.py` line 18

## [2026-11-15 20:27] Commit Summary

**Change Type:** Test

**Scope:** `tests/test_task_list.py`

**Summary:**
The four rules in `domain/task_list.py` now have tests that call them directly: 13 cases for `next_id`, `find`, `current_tasks` and `done_tasks`. They cover the empty list, the highest ID plus one against a count, the highest ID coming back after a delete, a gap that stays, a missing ID, the three-way order of the current tasks, the order of the done tasks, and the done task with no date
completed.

**Rationale:**
Review comment #7 on PR #34 was right that the cheap part did not need the `tests/test_cli.py` split. A new test file changes no existing test, so the M8 rule "tests change only their imports" holds, and #32 still splits `tests/test_cli.py` by layer.
These tests pin code that already exists, so they passed at once. To show they can fail, each rule was broken on purpose (bytecode caching off, `__pycache__` cleared) and every break turned a test red, 11 of 11:
the ID as a count, an empty list starting at 2, `find` returning the first task, its message, the priority ranked by label text, a missing due date first, the ID dropped from the order, done tasks in the current list, done tasks ordered by ID, current tasks in the done list, and the missing date completed no longer refused.
The done tasks are built by setting the status and the date completed directly: the ordering reads only those, and a past date completed passes the timeline rules only through `Task.restore`.
The CI-version Python gate (nine tools on 16 files) is clean, JSCPD finds 0 clones and codespell is clean.

**References:**

- `TODO.md`: 2026-11-15 Fix: PR #34 review, step 2
- PR: #34, review comment on `domain/task_list.py` line 1
- Issue: #32

## [2026-11-15 20:25] Commit Summary

**Change Type:** Fix

**Scope:** `pyproject.toml`, `.github/workflows/tests.yml`, `CLAUDE.md`, `docs/implementation-plan.md`, `TODO.md`

**Summary:**
The coverage run now counts the child processes (`[tool.coverage.run] patch = ["subprocess"]`), and the CI gate goes from 80 to 95. With the same 437 tests, `cli.py` goes from 94% to 100% and the total from 97.71% to 100%.
The statements that said the child processes cannot be measured are corrected in `CLAUDE.md`, the plan (the tests.yml box and the "Decided" block) and the M8 entry of `TODO.md`.

**Rationale:**
Review comment #1 on PR #34 was right. I had written that a per-file gate is wrong because pytest-cov does not measure the child processes, and treated that as a limit. It was a missing setting: pytest-cov 7.0 dropped its own subprocess support and says to enable coverage's `patch = subprocess` (coverage 7.10 and later, 7.17.0 here).
Checked both ways: a `--cov-fail-under=100` run passes with the patch (100%) and fails without it (97.71%), so the gate depends on the setting. The owner picked 95 at the checkpoint: it fails a new untested module of more than about 22 statements and leaves room for one line that cannot run on another platform.
Not done: a per-file gate. coverage.py's `fail_under` is a total, so it would need a script over a JSON report.
Not verified yet: the CI run. The patch sets `parallel = true`, so data files are combined, and that works locally but the CI environment is a different one.

**References:**

- `TODO.md`: 2026-11-15 Fix: PR #34 review, step 1
- PR: #34, review comment on `.github/workflows/tests.yml` line 37

## [2026-11-15 20:24] Commit Summary

**Change Type:** Docs

**Scope:** `TODO.md`

**Summary:**
The plan for the seven review comments on PR #34 is written down before any fix: one test-first commit per comment, in a set order, with the tests and the costs.

**Rationale:**
The global rules ask for the plan in `TODO.md` before code. Each claim was checked first. The coverage numbers, `list_path` with both options and the `~nosuchuser` message were run, and the other four were read against the source and the other test files.
All seven comments are agreed. One part of #1 is declined: a per-file coverage gate, because coverage.py's `fail_under` is a total. The owner picked 95 for the total gate at the checkpoint, from 95, 100 and 80.
My earlier statement that pytest-cov "does not measure the child processes" was wrong: it was a missing setting (`patch = subprocess`). The entry says so, and the first fix corrects the statement in `CLAUDE.md` and in the plan.

**References:**

- `TODO.md`: 2026-11-15 Fix: PR #34 review
- PR: #34

## [2026-11-15 17:48] Commit Summary

**Change Type:** Docs

**Scope:** `docs/implementation-plan.md` (and issue #12, which mirrors it)

**Summary:**
The last M8 box is ticked: the work deferred from M8 now has issues. #32 splits `tests/test_cli.py` by layer and adds direct unit tests for `domain/task_list.py` and `infrastructure/location.py`, and #33 adds `ARCHITECTURE.md`. All 11 M8 boxes are done.

**Rationale:**
The global rules ask for an issue for every deferred item, and the plan named both in its "Decided" block. The owner asked for them to be filed. Each issue states the problem, what it should hold and acceptance boxes, and says that it was found in M8 and why it was left out (the M8 rule "tests change only their imports", and no `ARCHITECTURE.md` existing yet).
Issue #12 is regenerated from the plan so both say the same.

**References:**

- `TODO.md`: 2026-11-15 Feature: M8 Refactor into layers, step 7
- Issues: #12, #32, #33

## [2026-11-15 17:28] Commit Summary

**Change Type:** Docs

**Scope:** `docs/implementation-plan.md` (and issue #12, which mirrors it)

**Summary:**
Two more M8 boxes are ticked, because they were checked: the wheel and the `--help` text. 10 of 11 boxes are done. The last one is the two follow-up issues, which wait for the owner's go-ahead.

**Rationale:**
The wheel (built into the scratchpad, not `dist/`) holds both subpackages and all ten modules, and so does the sdist. The installed wheel ran from a directory outside the project with a throwaway `HOME`:
`list`, `add`, `--global add`, `--dir groceries add`, `update --status DONE`, `list --all` and a bad priority (exit 2) all behave, and the three lists stay separate.
The `--help` comparison had a false pass that I caught. The first capture loop word-split wrongly under Zsh, so four of the five "help pages" were the same argparse error, and the diff of identical errors said "IDENTICAL". One capture showed `exit 2` and gave it away.
It was redone as a Bash script with real argument arrays, and it now fails unless it finds five genuine usage pages with no `error:` line. Result: `develop` and the branch each give five usage pages, all exit 0, 67 lines, identical, from wheels built from a `develop` worktree.
The acceptance rule was checked line by line against `develop`: the four existing test files changed 24 import lines, 8 `_now` string lines and added one test (14 lines), with no other removed line, and `tests/test_architecture.py` is the only new test file.
The final gate is clean on the committed state: 437 tests at 97.71% with the CI command, nine linters on the recursive set, JSCPD 0 clones, codespell, the Markdown gate and all pre-commit hooks.

The real super-linter v8.7.0 also passes in the CI container (`act`, "Job succeeded", exit status 0 read from the log, with every file under `domain/` and `infrastructure/` in the 15 files given to pylint, mypy, black, isort, flake8 and ruff).
Its first run failed on `BIOME_FORMAT` alone, because `act` copies the untracked `.claude/settings.local.json`, which CI never sees. The second run turned that one linter off and nothing else.

**References:**

- `TODO.md`: 2026-11-15 Feature: M8 Refactor into layers, step 7
- Issue: #12

## [2026-11-15 17:23] Commit Summary

**Change Type:** Docs

**Scope:** `CLAUDE.md` and `docs/implementation-plan.md` (and issue #12, which mirrors the plan)

**Summary:**
`CLAUDE.md` now describes the code as it is after steps 1 to 5. The project state names the three layers (`domain/`, `infrastructure/`, `cli.py`), says that `tests/test_architecture.py` enforces the direction, and puts `list_path` and `_expanded` in `infrastructure/location.py` and no longer in `cli.py`.
It also says why the commands stay in one module: the tests patch `task_tracker.cli.load` and `task_tracker.cli.save`.
Three lines changed with the workflow: the Testing paragraph and the tests.yml bullet say that CI runs `--cov=task_tracker --cov-fail-under=80` and that the gate is on the total, and the milestone range reads M1 to M8.
The Python lint bullet gains the rule from audit finding G2: give the linters the recursive file set, because `src/task_tracker/*.py` now matches only two files.
The plan's M8 boxes are ticked for what is done (8 of 11); the `--help` diff, the wheel check and the two follow-up issues stay open for step 7.

**Rationale:**
The project rule is that the plan, the issue and the docs change together, so issue #12 is regenerated from the plan. "Decisions D1 to D6" in `CLAUDE.md` needed no change, because the M8 decisions went into a "Decided" block.
A `grep` of `CLAUDE.md` and `README.md` for the old module paths finds only the new layer description and one closed M1 box in the plan that records where `priority.py` was when it was renamed, which is history and stays.
Noticed and left alone: `CLAUDE.md` still says that no Git tags exist yet, and `v0.1.0` was tagged in M0. That belongs to M9, which already touches the release text.

**References:**

- `TODO.md`: 2026-11-15 Feature: M8 Refactor into layers, step 6
- Issue: #12

## [2026-11-15 17:22] Commit Summary

**Change Type:** CI

**Scope:** `.github/workflows/tests.yml`

**Summary:**
The Tests workflow now runs `uv run pytest --cov=task_tracker --cov-fail-under=80`, so a drop in total coverage fails the job. Coverage is 97.71% today, 17 points above the gate.
Shown locally with the same command: at 80 it exits 0 ("Required test coverage of 80% reached"), and at 99 it exits 1 ("FAIL Required test coverage of 99% not reached").

**Rationale:**
This answers the M8 question "should CI enforce `--cov-fail-under=80`?" with yes. The gate is on the total and not per file: pytest-cov dropped subprocess measurement in 7.0.0, so the terminal failure branches of `cli.py` that run in child processes count as missed, and a per-file gate would fail for the wrong reason.
Because a total gate does not hold changed code to 80% by itself, step 7 checks the two new modules by hand.
`pytest-cov` is in the dev group, which `uv sync --locked` installs, so the workflow needs no other change. Checked locally with the CI-version tools: prettier, actionlint and zizmor are clean, and yamllint only repeats a line-length warning on the pinned `setup-uv` line that was there before.
The edit tripped the security-reminder hook for workflow files, which warns once per file; the change adds no `${{ }}` expression and no untrusted input.
Not verified: the job itself on `ubuntu-latest`, which runs when the branch is pushed.

**References:**

- `TODO.md`: 2026-11-15 Feature: M8 Refactor into layers, step 5
- Issue: #12

## [2026-11-15 17:20] Commit Summary

**Change Type:** Refactor

**Scope:** list file selection (`src/task_tracker/infrastructure/location.py`) and `cli.py`

**Summary:**
Choosing the list file left the CLI. `infrastructure/location.py` now holds `_LIST_FILE`, `_GLOBAL_DIR`, `_expanded` and the public `list_path(*, use_global: bool, directory: Path | None) -> Path`, which takes plain values so that argparse stays in `cli.py`.
`main` calls it with `args.use_global` and `args.directory` inside the same `try`, so the one-line error and exit 1 stay as they were. `cli.py` is 411 lines, from 494 before M8. 437 tests pass, `location.py` is at 100%, and the total is 98%.
The code was cut out of `cli.py` by a script and not retyped, so the error texts, the comments and the logic are byte for byte the same, including `use --dir with a full path` (CLI wording that now lives in `infrastructure`; M8 changes no output, so it is recorded as a known leak). The `_directory` docstring now names `list_path`.

**Rationale:**
A move under green: the M7 tests are the characterization suite. Five breaks on purpose, with bytecode off and `__pycache__` cleared: the relative-`HOME` check (2 red), the `RuntimeError` branch (3 red), `.absolute()` dropped (1 red), `.task-tracker` left out of the global path (8 red), and `main` ignoring `--global` (10 red).
The plan named the first two. Both files were restored and compared with their backups.
`absolute()` is held by one test only (the `short-relative` case), which is thin but real. The CI-version linters over the recursive file set, JSCPD (0 clones) and codespell are clean. The architecture test covers the new module without a change: it imports only `pathlib`.
Alternative: pass `args` to `list_path` (rejected, it would tie `infrastructure` to argparse, and the plan says plain values).

**References:**

- `TODO.md`: 2026-11-15 Feature: M8 Refactor into layers, step 4
- Issue: #12

## [2026-11-15 17:18] Commit Summary

**Change Type:** Docs

**Scope:** `docs/implementation-plan.md`, `TODO.md` (and issue #12, which mirrors the plan)

**Summary:**
The plan and the `TODO.md` entry said that a missing `infrastructure/__init__.py` makes CI's pylint resolve the module name wrongly. That is withdrawn. The "Decided" block, the risk bullet and the audit line now say what was tested in step 3: with the file removed, mypy 2.1.0 and pylint 4.0.6 are clean. The file stays so that each layer is a regular package.

**Rationale:**
The audit (finding G1, rated Should-fix) had inferred the failure and said it was unverified for mypy. I wrote it into the plan as fact. The record should say what was tested, so the claim is corrected where it was made and the `SUMMARY.md` entry of 16:58, which repeats it, is left as history and answered here.
The other Should-fix, the lint file set (G2), stands: after step 3 the old glob `src/task_tracker/*.py` matches only `__init__.py` and `cli.py`, and the recursive set adds the seven files under `domain/` and `infrastructure/` that it would skip.
Issue #12 gets the same text as the plan, as the project rule asks.

**References:**

- `TODO.md`: 2026-11-15 Feature: M8 Refactor into layers, risks
- Issue: #12, audit findings G1 and G2

## [2026-11-15 17:15] Commit Summary

**Change Type:** Refactor

**Scope:** `infrastructure` package (`src/task_tracker/infrastructure/`), imports in `cli.py`, and the tests

**Summary:**
`storage.py` moved into a new `task_tracker/infrastructure/` package with `git mv`, and `infrastructure/__init__.py` holds a docstring only. `cli.py`, `test_storage.py` and `test_cli.py` import `load` and `save` from the new path, and nothing else changed in them.
`tests/test_architecture.py` gained `infrastructure`, which may import `domain` and itself. 437 tests pass, and coverage is unchanged at 98%.

**Rationale:**
Test-first, as in step 1: the extended test failed with `infrastructure has no modules`, then repointing the imports failed the suite with `No module named 'task_tracker.infrastructure'`, then the move made it green. The patch targets `task_tracker.cli.load` and `task_tracker.cli.save` are untouched, because the commands still live in `cli.py`.
Breaks on purpose, with bytecode off and `__pycache__` cleared: an upward import hidden in a function that never runs (`from task_tracker.cli import main` inside `storage.py`, which the layer test finds because it reads the source) and `infrastructure` no longer allowed to import `domain` (both turn the layer test red).
The files were restored and compared with their backups.
I also tested the claim that a missing `infrastructure/__init__.py` would fail CI. It does not: with the file removed, mypy 2.1.0 and pylint 4.0.6 (plain and editable) are clean on all 13 files.
The audit had only inferred this, and the plan and `TODO.md` stated it as fact. The file stays because an explicit regular package is the better layout and matches `domain`, and the wording is corrected in the next commit.

**References:**

- `TODO.md`: 2026-11-15 Feature: M8 Refactor into layers, step 3
- Issue: #12, audit finding G1

## [2026-11-15 17:09] Commit Summary

**Change Type:** Refactor

**Scope:** domain rules (`src/task_tracker/domain/task_list.py`), `cli.py`, and one test in `tests/test_cli.py`

**Summary:**
The rules that decide what a list of tasks means moved out of the CLI into `domain/task_list.py`: `next_id` (highest ID plus one, D5), `find` (raises `ValueError("no task with ID {n}")`), `current_tasks` (not done, by due date, priority, ID) and `done_tasks` (by date completed, then ID; raises for a done task with no date completed).
`cli.py` lost `_find`, `_PRIORITY_RANK`, `_current_order`, `_done_order`, the inline ID arithmetic and the filter-and-sort in `_list`, and went from 494 to 455 lines. `_describe` stays, because it is presentation.
One new test, `test_list_without_all_ignores_a_done_task_without_a_date_completed`: plain `list` exits 0 and shows nothing for a done task with no date completed. It passes before and after the move, and it pins that the check that raises runs only under `--all`. 436 tests pass, and coverage is 98% with `task_list.py` at 100%.

**Rationale:**
This is a move under green, so the 422 existing tests are the characterization suite and the moved code has no Red of its own. The proof is five breaks on purpose, with bytecode off and `__pycache__` cleared: `len(tasks) + 1` for the ID (2 red), a reversed priority rank (6 red), `find` returning the first task (23 red), done tasks sorted by ID (4 red), and `done_tasks` called without
`--all` (1 red).
The last one is the one that matters: only the new test catches it, and the other 435 stay green. That is audit finding G4, now shown and not argued. The `find` docstring says "raise", not "refuse the command", so no CLI wording lands in `domain` (G5), and the D5 comment moved into the docstring of `next_id`.
Alternatives: making the two sort keys public (rejected, a caller needs the ordered list and not the key) and direct unit tests for the four functions (deferred to the split of `tests/test_cli.py`, G10). The CI-version linters over the recursive file set, JSCPD (0 clones) and codespell are clean.

**References:**

- `TODO.md`: 2026-11-15 Feature: M8 Refactor into layers, step 2
- Issue: #12

## [2026-11-15 17:06] Commit Summary

**Change Type:** Refactor

**Scope:** `domain` package (`src/task_tracker/domain/`), imports in `cli.py` and `storage.py`, and the tests

**Summary:**
`priority.py`, `status.py` and `task.py` moved into a new `task_tracker/domain/` package with `git mv`, so history follows them. `domain/__init__.py` holds a docstring only.
The imports in `cli.py`, `storage.py` and `domain/task.py` point at the new paths, and the four test files changed 14 lines: imports, and the four `task_tracker.task._now` patch strings (they are import paths, and a missed one fails with `ModuleNotFoundError`).
`tests/test_architecture.py` is new: `test_layers_only_import_downward[domain]` reads every file under the layer with `ast` and fails on a relative import, on the bare `task_tracker` package (which reexports `cli`) and on any layer outside the allowed set. It also fails for a layer with no modules. 435 tests pass (422 plus 13), and coverage is unchanged at 98%, `cli.py` at 95%.

**Rationale:**
Test-first. The new test failed with `domain has no modules`. Then the test imports were repointed and the suite failed with `No module named 'task_tracker.domain'`. Then the move made it green.
The rule is its own small function with 12 cases (7 it must flag, 5 it must accept), so breaking the rule fails a test of its own.
Breaks on purpose, with bytecode off and `__pycache__` cleared: relative imports not flagged (2 red), the bare package not flagged (2 red), any `task_tracker` import accepted (3 red), and a sideways `from . import priority` in `domain/status.py` (the layer test red). Each file was restored and compared with its backup.
The CI-version linters ran over the recursive file set (`git ls-files -co`, the G2 fix), pylint with and without an editable install. They found two things that ruff and pyright did not: `missing-function-docstring` (every test module disables it at the top, so this one does too) and a pylint inference error on a loop variable named `module`. JSCPD finds 0 clones and codespell is clean.
Alternatives: reexports in `domain/__init__.py` (rejected, YAGNI) and checking by importing the modules (rejected, it cannot fail for a module that does not import yet).

**References:**

- `TODO.md`: 2026-11-15 Feature: M8 Refactor into layers, step 1
- Issue: #12

## [2026-11-15 16:58] Commit Summary

**Change Type:** Docs

**Scope:** `TODO.md` and `docs/implementation-plan.md` (and issue #12, which mirrors the plan)

**Summary:**
M8 (refactor into layers) is planned and nothing is built yet. `TODO.md` gets the entry for 2026-11-15 with eight steps (0 to 7), one commit each, and the plan's M8 section gets 11 acceptance boxes and a "Decided (2026-11-15)" block next to the existing "Think about" questions, which it answers.
The layers are `domain` (the model, plus numbering, lookup and ordering in a new `task_list.py`), `infrastructure` (storage, plus the choice of list file in a new `location.py`) and `cli`. `cli.py` stays one module.

**Rationale:**
The tests patch `task_tracker.cli.load` and `task_tracker.cli.save`, so keeping the commands in `cli.py` is what lets "tests change only their imports" hold. Splitting `cli.py` or `tests/test_cli.py` would break that rule, so both go to follow-up issues. A `Store` protocol was rejected: one adapter is a hypothetical seam, and the plan answers the SQLite question by listing what leaks.
The plan was audited by an independent Opus sub-agent with the spec-gap auditor before any code. It found 11 gaps (none Material, 2 Should-fix) and all are closed here.
The two that mattered would have passed every local check: `infrastructure` without an `__init__.py` becomes an implicit namespace package that CI's pylint resolves wrongly, and the usual lint file set `src/task_tracker/*.py` skips every moved module.
The M8 decisions go in a "Decided" block and not under new D numbers, because decisions since M3 have been recorded that way and D1 to D6 are the M0 set.

**References:**

- `TODO.md`: 2026-11-15 Feature: M8 Refactor into layers
- Issue: #12

## [2026-11-08 20:45] Commit Summary

**Change Type:** Docs

**Scope:** `CLAUDE.md` and `docs/implementation-plan.md` (and issue #11, which mirrors it)

**Summary:**
`CLAUDE.md` now says what the code does: `_list_path` is the one place that chooses the list file from the options and the cwd, and `_expanded` is the one place that looks up the home directory, for `--global` and for a leading `~` in `--dir`, with one error line and exit 1 when there is none or it is relative.
The plan's M7 section changes with the code: two boxes changed and four added (the `..` case, the relative `HOME`, the directory mode, `update` and `delete` on the chosen list), and the "Decided" block records the `~` change, the `load` resolve, the relative `HOME`, the directory mode and this review round. Review of PR #31, thread 7.

**Rationale:**
The reviewer was right that the old sentence was not quite true: `_directory` also read the home directory when it converted `--dir ~/x`, and the `_list_path` docstring left out `--dir`. The docstring was fixed with the home lookup in the commit that added `_expanded`; the sentence here is the other half, since this file is guidance for later sessions.
The plan, the issue and `README.md` change together (the project rule in `CLAUDE.md`). `README.md` changed with the code in the three commits before this one. Issue #11 gets the same text as the plan (18 boxes, same Decided block), updated after this commit; the body from before this round is saved in the scratchpad.
No code changes: 422 pass, the gate and the CI-version linters are clean, and JSCPD finds 0 clones.

**References:**

- `TODO.md`: 2026-11-08 Fix: PR #31 review, step 7
- Issue: #11, PR #31 thread 7

## [2026-11-08 20:20] Commit Summary

**Change Type:** Test

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
`update` and `delete` now run with `--global` and with `--dir`. A `chosen` fixture (parametrized over the two options) makes two lists, the project's with a task 1 and the chosen one with tasks 1 and 2, and returns the options and the chosen list.
One test per command checks that the chosen list changed (`update 1 --name Renamed` gives `Renamed`, `Other`; `delete 1` gives `Other`) and the project list did not. Four tests in all. Review of PR #31, thread 6. No production code changes.

**Rationale:**
The `README.md` lines for `update` and `delete` say they work on "the chosen list", and until now only `add` and `list` were tested with the options. `main` hands `_list_path(args)` to every command, so this was a gap and not a bug (the reviewer had also tried `-g update 1 --status DONE` by hand), but a command that stopped using its `path` argument would not have been caught.
These pass at once, so each was broken on purpose, with bytecode caching off: `update` reading the project list, `update` saving to it, `delete` reading it for the prompt, `delete` reading it again after the prompt, and `delete` saving to it. Each fails both parametrized cases of its command.
The first version of the fixture held one task in each list, and `update` reading the project list but saving to the chosen path SURVIVED: the rename overwrote the only task, so the result looked right. The chosen list now has a second task, which that bug loses, and the break is caught.
Commit type `test`: no production code changes. 422 pass (418 before), and JSCPD finds 0 clones.

**References:**

- `TODO.md`: 2026-11-08 Fix: PR #31 review, step 6
- Issue: #11, PR #31 thread 6

## [2026-11-08 20:00] Commit Summary

**Change Type:** Test

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
An autouse fixture, `_plain_help`, sets `PYTHON_COLORS=0` for every test in the module, so argparse does not colour `--help` whatever the developer's shell sets. Review of PR #31, thread 5. No production code changes.

**Rationale:**
Python 3.14 argparse colours its help when `FORCE_COLOR` or `PYTHON_COLORS` is set, even into a pipe. The help tests look for the line that starts with an option name (`line.lstrip().startswith(option)`), which colour codes in front of the name defeat, so `next(...)` raised `StopIteration`.
Reproduced before the change: `FORCE_COLOR=1 uv run pytest` failed 8 tests, 2 of them the new location-option help test and 6 the existing `update --help` test whose pattern it copies. CI sets neither variable, so only local runs failed.
`PYTHON_COLORS` is read before `NO_COLOR`, which is read before `FORCE_COLOR` (Python command-line docs, "Controlling color"), so `PYTHON_COLORS=0` covers all three. The reviewer suggested `NO_COLOR`; that would not cover a developer with `PYTHON_COLORS=1`.
Now the suite passes (418) under `FORCE_COLOR=1`, `PYTHON_COLORS=1`, both, `NO_COLOR=1` and none.
Breaks: with the variable renamed so it does nothing, 8 tests fail under `FORCE_COLOR=1`. With `NO_COLOR=1` set instead of `PYTHON_COLORS=0`, all pass under `FORCE_COLOR=1`, as the precedence says, and 8 fail under `PYTHON_COLORS=1`.
(The mutation helper printed "SURVIVED" for the first run because pytest coloured its own summary under `FORCE_COLOR`, which hid the `FAILED` lines it matches; the counts are what it printed.)
Commit type `test`: the commit changes a test file only.

**References:**

- `TODO.md`: 2026-11-08 Fix: PR #31 review, step 5
- Issue: #11, PR #31 thread 5

## [2026-11-08 19:45] Commit Summary

**Change Type:** Fix

**Scope:** storage (`src/task_tracker/storage.py`), `README.md` and the tests

**Summary:**
`save` creates the directory that holds a new list with mode `0o700`: `target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)`. Three tests: a directory made by `save` is `0o700` under a cleared umask, a directory that already exists keeps its mode, and `--global add` makes `~/.task-tracker` `0o700` under the usual umask.
Review of PR #31, thread 3. `README.md` says the directory is for its owner only, as the file is.

**Rationale:**
Reproduced before the change: `--global add` made `~/.task-tracker` `drwxr-xr-x` (umask 022) around a `0600` file, so every user on the machine could see that a task list exists and when it changed. `~/.task-tracker` is the first directory this project creates under `$HOME`, and the user-level rule is least privilege.
The fix is in `save`, which creates the directory, not in `_list_path`, because `list` must not create anything (a test pins that). It reaches `--dir PATH` too: a new directory for a list is owner-only like the file, and `chmod` loosens it.
`mkdir` applies `mode` to the last directory only; the missing parents of a deep new path get the default mode (the `parent_mode` argument is new in Python 3.15). A directory that exists is not touched.
Breaks: `mode=0o755` fails the storage test and the CLI test; a `chmod` of the existing directory after `mkdir` fails the keeps-its-mode test. The umask is cleared in the storage tests, or a mode that `save` asked for could hide behind it. 418 pass (415 before).

**Bugfix Context:**
Root cause: `Path.mkdir` without a mode uses `0o777` minus the umask, and the file's own `0600` (from `mkstemp`) did not extend to the directory around it.

**References:**

- `TODO.md`: 2026-11-08 Fix: PR #31 review, step 4
- Issue: #11, PR #31 thread 3

## [2026-11-08 19:25] Commit Summary

**Change Type:** Fix

**Scope:** CLI (`src/task_tracker/cli.py`), `README.md` and the tests

**Summary:**
`_expanded` refuses a `~` that expands to a relative path, which is what a relative `HOME` gives. `--global` and `--dir ~/x` then exit 1 with `cannot expand '~/.task-tracker/tasks.json': the home directory is not an absolute path; use --dir with a full path`, and nothing is created.
A path without `~` is returned unchanged and may still be relative (`--dir groceries`). Review of PR #31, thread 2, in part.

**Rationale:**
Reproduced before the change: `HOME=rel task-tracker --global add X` created `./rel/.task-tracker/`, so "the global list" depended on the directory the command ran in, and each directory got its own. That breaks what `--global` promises, and POSIX wants an absolute `HOME`.
It is a branch and a test; the plan had declined it as a value the user sets on purpose, and the reviewer's point that `add` then prints only the ID, with no sign of where the list went, is what changes that.
Not changed, and the thread stays open: the reviewer also asked to reject a home of `/` or an empty one. `HOME=/` names one list from every directory, which is all `--global` promises, and it is how some containers and service users are set up. After `expanduser` an empty `HOME` cannot be told from `/` without reading the environment a second time.
A test pins that choice (`--global list` with `HOME=/` names `/.task-tracker/tasks.json`), so a later change to it fails a test. `list` only reads, so the test cannot create anything in `/`.
Breaks: no guard fails 2 tests; a guard that also refuses a relative `--dir` without `~` fails 2; a guard that refuses `HOME=/` fails the pin. 415 pass (412 before).

**Bugfix Context:**
Root cause: `expanduser` returns whatever `HOME` holds, and nothing checked that it was a place rather than a spot relative to the cwd.

**References:**

- `TODO.md`: 2026-11-08 Fix: PR #31 review, step 3
- Issue: #11, PR #31 thread 2

## [2026-11-08 19:05] Commit Summary

**Change Type:** Fix

**Scope:** CLI (`src/task_tracker/cli.py`), `README.md` and the tests

**Summary:**
One helper, `_expanded(path)`, now looks up the home directory for both `--global` and a `~` in `--dir`. It calls `Path.expanduser()` once and turns the `RuntimeError` into a `ValueError`, so `main` prints one line and returns 1 for all of them: no home directory, and `~name` for a user who does not exist.
`_directory` keeps only the empty check. `--global` is the path `~/.task-tracker/tasks.json`, so it goes through the same helper, and `Path.home()` is no longer called.
Review of PR #31, thread 4. `README.md` moves the `~name` case from the exit-2 line to the exit-1 line.

**Rationale:**
The reviewer's reproduction held: with no home directory, `--dir ~/x list` exited 2 (`argument --dir/-d: cannot expand '~/x'`) and `--global list` exited 1, for the same failure, in two `try/except RuntimeError` blocks.
Exit 2 says "your command line is wrong", and for `--dir ~/x` it is not: the value is fine and the environment has no home. So the single code is 1, the code `main` uses for a runtime failure. This reverses the 2026-11-08 plan decision to expand in the converter and exit 2; the plan and issue #11 are updated in the last commit of this review round.
Cost: a script that tested for exit 2 on `~name` with no such user sees 1. M7 is unreleased. The message still quotes the text (`cannot expand '~no-such-user-m7/x': no home directory found; use --dir with a full path`).
Kept: `main` still does not catch `RuntimeError`, so a bug elsewhere stays visible.
Breaks, each run on the whole suite with bytecode caching off: not catching `RuntimeError` fails 3 tests; `--dir` not expanded fails 3; `--global` not expanded fails 5; a message without the quoted text fails 1. The old exit-2 test is now an exit-1 test, and the missing-home test runs for `--global` and for `--dir ~/groceries`. 412 pass (411 before).

**Bugfix Context:**
Root cause: the home directory was looked up in two places with two error policies, `_directory` (argparse, exit 2) and `_list_path` (`ValueError`, exit 1). Now there is one place and one policy.

**References:**

- `TODO.md`: 2026-11-08 Fix: PR #31 review, step 2
- Issue: #11, PR #31 thread 4

## [2026-11-08 18:45] Commit Summary

**Change Type:** Fix

**Scope:** storage (`src/task_tracker/storage.py`) and its tests

**Summary:**
`load` opens `path.resolve()` instead of `path`, as `save` already writes to `path.resolve()`. Three tests: a storage test (a list saved to `tasks.json` loads back through `missing/../tasks.json`), and two CLI tests (`--dir nonexistent/../y` with `add` adds to the existing list, and with `list` shows it).
Review of PR #31, thread 1. This also adds the `TODO.md` entry for the whole review round, with the plan for the seven threads.

**Rationale:**
`save` resolves its path, and `Path.resolve()` removes `..` without looking at the disk (pathlib docs: the path is "resolved as far as possible and any remainder is appended without checking").
`load` opened the path as typed, and the disk refuses `nonexistent/..`, which `load` reads as "no file yet", an empty list. So `add` read nothing and wrote one task over a list of two. Reproduced on the branch before the change: both existing tasks were gone.
The fix is in `load`, not in `_list_path`, because the two functions disagreeing is the defect, and any later caller would meet it too. `_list_path` returning a resolved path would also have worked, and the reviewer offered it; it would leave the pair able to disagree for the next caller.
The M7 plan said "a `..` in the path is kept as typed", and it still is for what the user sees: `list` on an empty list prints the path as typed. The plan did not consider that `save` resolves.
Break shown: without the `resolve()` all three new tests go red (an empty list, and the message that names `nonexistent/../y`). 411 pass (408 before).

**Bugfix Context:**
Root cause: `load` and `save` derived the file from the same path in two ways.
Data loss needs `..` after a component that does not exist, such as a typo in the middle of `--dir ~/<typo>/../groceries`. A symlink or an existing directory before the `..` behaves the same in both, so no earlier test noticed. Now both read and write `path.resolve()`.

**References:**

- `TODO.md`: 2026-11-08 Fix: PR #31 review, step 1
- Issue: #11, PR #31 thread 1

## [2026-11-08 17:25] Commit Summary

**Change Type:** Fix

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
Make three assertions in the M7 tests able to fail. The `--help` test now finds the line of each option in the options section and checks its explanation (`~/.task-tracker`, `PATH/tasks.json`), as the `update --help` test does for its options.
The two tests that claim "the error names `--dir`" look at the last line of standard error only, and the empty-value test also checks the message `must not be empty`.

**Rationale:**
Found by the whole-branch review (a fresh Opus reviewer): no Critical or Important findings, but two tests did not test what they claimed. The old help test passed with both `help=` lines deleted, because it only looked for the option names, which the usage line prints.
The old `"--dir" in stderr` checks could never fail, because the usage line above the error always contains `--dir PATH`; the module already looks at the last line for this reason.
Each is shown with a break that the old assertion missed: deleting the `--global` help text, deleting the `--dir` help text, and giving the empty-value error a blank message each fail exactly one test now. 408 pass, same count.
Commit type `test`: no production code changes.

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list, step 10 (final review)
- Issue: #11

## [2026-11-08 17:13] Commit Summary

**Change Type:** Refactor

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
Make the M7 tests pass pylint, which super-linter runs and `ruff` and `pyright` do not. Five tests that took the `project` fixture only for its `chdir` now use `@pytest.mark.usefixtures("project")`, as the `fixed_clock` tests already do, and eight `list(directory.iterdir()) == []` assertions read `not list(directory.iterdir())`.

**Rationale:**
Found by the done check of step 10: pylint 4.0.6 (the CI version) scored the file 9.92 with eleven messages (`unused-argument` and `use-implicit-booleaness-not-comparison`) while every other tool was clean, which is the gap the project notes describe.
The behavior is unchanged: 408 tests pass, and the assertions are equivalent, so the breaks recorded in the earlier entries still apply. A separate commit, because steps 1 to 8 are already committed.
Now all of ruff 0.15.17, isort, black, flake8, mypy (no extra packages) and pylint pass, as do JSCPD (0 clones), codespell over every tracked file, and the Markdown checks. Coverage is 97.6% overall; the lines `cli.py` leaves uncovered are the existing standard-output handling.

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list, step 10
- Issue: #11

## [2026-11-08 16:59] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`, `CLAUDE.md`, `docs/implementation-plan.md`)

**Summary:**
Document `--global` and `--dir`. `README.md` gets two usage examples, a paragraph on which list a command works on (the options, `~` expansion, the first `add` creating a missing directory, and the rule that they go before the command), the lines for `add`, `update` and `delete` that said "in the current directory" (they now say "the chosen list"), and the new exit-code cases.
`CLAUDE.md` says features 2 to 7 exist and only the install is left, and why the options sit on the top-level parser. The plan's M7 boxes are ticked, and the seven added on 2026-11-08 are marked as added.

**Rationale:**
The project rule is to update the plan, the matching issue and `README.md` together. Issue #11 had only the original seven boxes and no decisions, so its body now has the fourteen boxes (all ticked, each backed by a passing test) and the "Decided (2026-11-08)" block, and its footer date matches. It stays open until the merge, as #10 did.
The previous body is kept outside the repository in case it is wanted back.
Nothing in the plan changed while the code was written, so the "Decided" block is as planned.
The exit-code list now names the cases the code produces: exit 2 for `--dir` with `--global`, an empty `--dir` or one whose `~name` has no such user, and an option after the command; exit 1 for a home directory that cannot be found.

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list, step 9
- Issue: #11

## [2026-11-08 16:56] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`--global` on a machine with no findable home directory prints one line, `task-tracker: error: cannot find the home directory; use --dir PATH to name a directory`, and exits 1 with nothing written.

**Rationale:**
`Path.home()` raises `RuntimeError` when `HOME` is unset and the user has no password-file entry, as in a container started with an arbitrary user ID.
`main` catches only `ValueError` and `OSError`, on purpose (M6: a bug elsewhere must stay visible), so `_list_path` converts exactly this one call to a `ValueError` and the existing handler does the rest.
The message points at `--dir`, which works without a home.
Red first: the `RuntimeError` escaped `main` (`Could not determine home directory`).
The test patches `os.path.expanduser` to return its argument, which its documentation says it does when it cannot expand. I also ran the real case, with `HOME` removed and the password-file lookup failing, and it prints the same line with exit 1. 408 pass.
Break: removing the handler is the Red, so it is not run a second time.
Accepted, not guarded: an empty `HOME` gives `/` and a relative `HOME` gives a relative list that moves with the cwd.

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list, step 8
- Issue: #11

## [2026-11-08 16:55] Commit Summary

**Change Type:** Feature

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
A location option after the command is refused and creates nothing. Three cases, each exit 2 with `unrecognized arguments`: `add Milk -d 2026-11-02` (the slip for `-D`), `add Milk --global`, and `list --dir elsewhere`. The cwd and the fake home stay empty.

**Rationale:**
This passes the moment it is written, because the safety is where the options live (the top-level parser), not code of its own. So it is shown to be able to fail. Putting `--dir` on the `add` subparser fails six tests, the slip case among them, and putting it on `list` fails five, the after-command case among them.
The breaks also failed the tilde and regular-file tests, which is the shared-`dest` hazard the argparse documentation warns about: the subparser's default of `None` overwrites the value the parent parsed, so even a correct `--dir` is lost. 407 pass.
Commit type `test`: no production code changes, so nothing reaches the changelog.

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list, step 7
- Issue: #11

## [2026-11-08 16:54] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`--dir` and `--global` share one `add_mutually_exclusive_group()`. Giving both, in either order and in the long or the short spelling, exits 2 with argparse's `not allowed with` message and writes nothing.

**Rationale:**
Each option names a list, so both together contradict each other. argparse words the error and exits 2, so there is no check of our own to keep in step.
Red first, three cases: with no group, both options were accepted and `--global` won (`DID NOT RAISE SystemExit`). The tests use `add`, because "nothing written" means nothing for `list`: they check that the cwd holds no project file and no `elsewhere` directory, and that the fake home is empty. They check only `not allowed with`, because the rest of the wording changes with the order.
404 pass now.
Break: dropping the group is the Red, so it is not run a second time.

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list, step 6
- Issue: #11

## [2026-11-08 16:53] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
An empty `--dir` (`--dir ""`) is refused as a bad option value: exit 2, and the usage error names `--dir/-d`.

**Rationale:**
`Path("")` is `Path(".")`, so `--dir "$PROJECT"` with `PROJECT` unset would quietly use the list in the current directory: the wrong list, with no sign of it.
Red first: the command did not raise, it ran against the cwd list (`DID NOT RAISE SystemExit`). Before step 2 the same input failed for another reason (argparse took the empty string for the command), which is why this check was not written earlier. 401 pass now.
Break: dropping the check is the Red, so it is not run a second time.

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list, step 5
- Issue: #11

## [2026-11-08 16:52] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
A `--dir` value such as `~no-such-user/x` is refused as a bad option value: exit 2, one usage error that names `--dir/-d` and quotes the text.

**Rationale:**
`expanduser` raises `RuntimeError` when the home directory of a named user cannot be found, and argparse only turns `ArgumentTypeError`, `TypeError` and `ValueError` from a converter into a usage error. Without the conversion the error ended `main` in a traceback (the Red: `RuntimeError: Could not determine home directory`).
The conversion lives in the converter, not in `_list_path`, so a bad value exits 2 like every other bad option value and the message names the text the user typed instead of blaming the home directory.
The test needs no patch: the password-file lookup finds no user called `no-such-user-m7`. 400 pass now.
Break: removing the handler is the Red, so it is not run a second time.

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list, step 4
- Issue: #11

## [2026-11-08 16:51] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`--dir` expands a leading `~`: `_directory` returns `Path(text).expanduser()`.

**Rationale:**
Zsh and Bash expand `~` in `--dir ~/x` but not in `--dir=~/x` (checked while planning), so the second form would have created a directory literally named `~`, possibly inside a Git repository. The program receives the same text in both forms, so one test covers them.
Red first: the task went into `<cwd>/~/groceries` and nothing was under the fake home. 399 pass now.
Break: dropping `expanduser` fails exactly that test, so the break and the Red are the same thing.
Cost: a real directory whose name starts with `~` must be written `./~name`.

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list, step 3
- Issue: #11

## [2026-11-08 16:50] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`--dir PATH` (`-d PATH`) selects `PATH/tasks.json`. It sits on the top-level parser beside `--global`, so it comes before the command. `_directory(text)` turns the value into a path, and `_list_path` returns `args.directory.absolute() / "tasks.json"`: a relative path is joined to the cwd, an absolute one is used as it is.

**Rationale:**
`absolute()` over `Path.cwd() / directory`: the two give the same paths, but the second reads the cwd even for an absolute `--dir` and fails when the cwd has been deleted (checked on Python 3.14.7 while planning).
Red first: nine tests failed, all with argparse taking the path for the command (`invalid choice`). 398 pass now.
`--dir` naming a regular file needs no code. `load` and `save` both raise `OSError` for `plain/tasks.json` and `main` already turns that into one line, so its tests were red only because the option did not exist yet; they pin the behavior from here on.
Breaks, whole suite, bytecode caching off: ignoring `directory` fails eight tests (every one that passes `--dir`); dropping `absolute()` fails exactly one, the relative-path message check, which is why that case stays in the parametrized list.
The two tests that share the three path forms use one decorator, because the JSCPD check has threshold 0.

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list, step 2
- Issue: #11

## [2026-11-08 16:49] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`--global` (`-g`) selects the list in `~/.task-tracker/tasks.json`. It is an option of the top-level parser, so it comes before the command: `task-tracker --global add "Renew passport"`.
`_list_path(args)` is the one place that turns the option and the cwd into a file path, and `main` calls it inside its existing `try`.
The tests get an autouse `home` fixture that points `HOME` at a directory outside the cwd, so no test can reach the real home.

**Rationale:**
Placement on the top-level parser is the safe one: a location option that a subcommand also accepted would turn `add Milk -d 2026-11-02` into a directory (checked on Python 3.14.7).
The `dest` is `use_global` because `--global` would default to `global`, a keyword.
The D2 comment moved next to the constants, and the first line of the test module docstring now says what the module covers (it still left out `delete`).
Red first: five tests failed with `unrecognized arguments: --global` (three behavior tests, the `-g` case, and the `--help` listing). 389 pass now: the 384 that existed plus these five.
Breaks, each run on the whole suite with bytecode caching off: ignoring `use_global` fails four tests (the add, both list cases, and the empty-list message); leaving `.task-tracker` out of the path fails the same four. The `--help` test only checks the listing, so the option text can change freely.

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list, step 1
- Issue: #11

## [2026-11-08 16:43] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`, `docs/implementation-plan.md`)

**Summary:**
Revise the M7 plan after a `spec-gap-auditor` review by a fresh Opus agent (no blockers, eleven gaps). `TODO.md` and the plan say the same thing again.
The old step 2 is four steps (plain `--dir`, the `~`, a `~` that cannot be expanded, an empty value), and the break-the-code step is folded into each step.
The docs step names every text that would go stale. The plan gains three acceptance boxes (`~name` with no such user, `--help`, and the `add` form of the missing-home case) and loses none. No code changes.

**Rationale:**
Each finding was checked before it was accepted. Confirmed by probe on Python 3.14.7: `--dir "" list` fails today with `invalid choice`, so the empty-value and `~` tests would have gone red for the wrong reason; a `RuntimeError` from `expanduser` escapes argparse; `Path("/abs").absolute()` works with the cwd deleted where `Path.cwd() / directory` fails.
Changed because of it: `~` expansion moved from `_list_path` into the `--dir` converter, so a `~name` with no such user is a bad option value (exit 2, the text in the message) and not a home-directory error (exit 1), which also fixes a message that blamed the wrong thing.
The path is `args.directory.absolute()`. The fake home is made outside the cwd, as plan box 1 says, and the slip test asserts both are empty.
Both options get `help=` and a test, as the review of PR #29 asked for every option. The exclusion test uses `add`, because "nothing written" means nothing for `list`. Step 9 lists the `README.md` lines that say "in the current directory", the exit codes, and the issue.
Declined: a guard for a relative `HOME`. It would add a branch and a test for a value the user sets on purpose, and POSIX expects an absolute one. The sentence that claimed the printed path always stays absolute now says where it does not. Issue #11 is not edited yet: the M6 entry updated its issue in the docs step, and the plan names the missing boxes there.

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list
- Issue: #11

## [2026-11-08 16:11] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`, `docs/implementation-plan.md`)

**Summary:**
Plan M7 (`--global` and `--dir`). `TODO.md` gets a "Feature: M7 Global list" entry with eight test-first steps, the tests, and the decisions with their costs. The M7 section of the plan gets five more acceptance boxes and a "Decided (2026-11-08)" block. No code changes.

**Rationale:**
The "Think about" points of M7 were open questions, so each is answered before any code, as for M6.
Placement: the options go on the top-level parser. A probe on Python 3.14.7 showed `add Milk -d 2026-11-02` exits 2 there, and silently binds `directory='2026-11-02'` when `--dir` belongs to the `add` subparser, so top-level is the only placement that meets the last acceptance criterion with no guard code of our own.
Four cases the issue does not list came out of checking: `--dir=~/x` is not expanded by Zsh or Bash and would create a directory named `~`; `--dir ""` becomes the current directory; `--global` has the default attribute name `global`, a keyword; and `Path.home()` raises `RuntimeError`, which `main` does not catch (reproduced with the password-file lookup failing).
Each has a box and a step.
`--dir` naming a regular file needs no code: `load` and `save` both raise `OSError` there, and `main` already turns that into one line.
Rejected: requiring a `--dir` directory to exist (a second rule and an extra command to start a list), and the options on every subparser (the silent slip above).
The `~` decision changed during planning: the first draft left it to the shell, until the check showed the shell does not expand it in `--dir=~/x`.
The M7 notes also correct a claim made in conversation: `filelock` is a development dependency pulled in by other tools, not a dependency of the program, so the fix for #27 is not free (`dependencies = []`).

**References:**

- `TODO.md`: 2026-11-08 Feature: M7 Global list
- Issue: #11

## [2026-11-07 16:33] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`, `TODO.md`, `docs/implementation-plan.md`)

**Summary:**
Bring the documents in line with what `delete` does after the review of PR #30. A script can answer the prompt on standard input; `delete` with standard output closed exits 1; the closed-stream and undecodable cases are described as the code handles them; and the ID-reuse step names the gap case. `TODO.md` gets a "Fix: PR #30 review" entry.

**Rationale:**
Review comments 2, 3 and 11 on PR #30, and the changes in the commits before this one.
Comment 2: the output-closed sentence in `README.md` said the commands finish with exit code 0, and it now lists `delete` among them. Reproduced: `delete 1 >&-` exits 1, because the prompt needs standard output. The sentence now names the three commands that do exit 0, and `delete`.
Comment 3: `README.md`, the plan and `TODO.md` said a script cannot delete until `--yes` exists. `echo y | task-tracker delete 1` deleted the task, exit 0, and a test now pins it. The text says what is true: a script with input to read can answer, and `--yes` would save the pipe and add no capability.
Comment 11: step 4 of the M6 entry described a red test that cannot happen. After `delete 3` two tasks remain, so a count gives 3, the same as highest + 1. The gap case (`delete 2`, then `add` gives 4) is the one that fails against a count, and the plan now says that plan box 3 is met by a case that cannot tell the rules apart.
The decisions the review left in place (Ctrl-C exit 1, the prompt on standard output) are written down with their cost, and the commit-type question (comment 10) is recorded as declined, with the reason.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #30 review
- Issue: #10 (PR #30, review comments 2, 3 and 11)

## [2026-11-07 16:32] Commit Summary

**Change Type:** Fix

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
`delete` joins the cases that check a corrupt list file (three kinds of bad content) and a directory in place of the list. Two new tests cover the second read and the write: the list becomes corrupt or a directory while the prompt is open, and `save` raises `OSError`. Each gives exit 1, one error line, and the file left as it was.

**Rationale:**
Review comment 9 on PR #30. The plan says the bad-input rule is pinned in M3, M5 and M6, and M5 got a commit for it. `_delete` has two reads and a write that can each raise `ValueError` or `OSError`, and none had a test.
The behavior was already there, so these pass at once; each was checked against a deliberate break of `_delete`. The first read ignoring a bad file fails the four joined cases. The second read ignoring it fails the corrupt case. Skipping `save` fails the delete tests, and swallowing an `OSError` from `save` fails the new save test.
One result is weaker than it looks: with the second read broken, the directory case still passes, because the `save` onto a directory fails with an `OSError` that gives the same one line. That case still pins "a list that stops being a file gives one error line", but only the corrupt case pins the second read. 384 tests pass.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 6
- Issue: #10 (PR #30, review comment 9)

## [2026-11-07 16:31] Commit Summary

**Change Type:** Fix

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
A real process is given `y` on its standard input (`echo y | task-tracker delete 1`) and deletes the task, exit 0, with the prompt and the result on standard output.

**Rationale:**
Review comments 4 and 3 on PR #30. The `stdin` parameter of `_run_in_a_new_process` had no caller, and the path it was added for, a script that answers the prompt, had no test. Comment 3 also showed that `README.md`, the plan and the PR text said a script cannot delete until `--yes` exists, which is not true; this test is the evidence for the corrected wording.
The behavior was already there, so the test passes at once. To show that it can fail, `_ask` was changed to read the line and then answer "n" whatever it was: the test failed on the output, and nothing else was changed.
The parameter keeps its default of `/dev/null`, so the other real-process tests behave as before. 377 tests pass.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 6
- Issue: #10 (PR #30, review comments 3 and 4)

## [2026-11-07 16:30] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
When a command ends with an error, `main` now flushes standard output first and, if that fails, points it at devnull. A prompt written to a pipe nobody reads no longer turns the exit code into 120.

**Rationale:**
Review comment 1 on PR #30. `input` writes the prompt to a pipe whose reader has gone, swallows the flush error, and leaves the bytes in the buffer. `main` then printed the error and returned 1, and the flush at interpreter exit failed again: `Exception ignored while flushing sys.stdout` and exit code 120. Reproduced before the change with a child whose stdout reader was already closed.
This is the case `_discard_stdout` documents, but it was only used on the success path in `_show`. The fix is in the error path of `main`, and not in `_ask`, because the prompt is also in the buffer when the second `load`, the "changed while the prompt was open" check, or `save` raise after it. A flush that works costs nothing, and a command only builds its lines, so no output is lost.
Red first: `assert 120 == 1` in a real child process. Removing the call makes that one test fail again, and nothing else. 376 tests pass.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 6
- Issue: #10 (PR #30, review comment 1)

## [2026-11-07 16:29] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
When nobody can answer the prompt and standard input is a terminal, an empty line goes to standard error first, so the error starts on its own line.

**Rationale:**
Review comment 6 on PR #30. A terminal echoes `^C` or `^D` after the prompt and leaves the cursor there. Reproduced in a pty before the change: Ctrl-D printed `[y/N] ^D`, two backspaces and the error on the same line, and Ctrl-C did the same. The earlier PR text recorded this for Ctrl-D only.
The newline goes to standard error, where the error goes, and only when `sys.stdin.isatty()`. With a pipe or `/dev/null` nobody is typing, so the error stays the one line the other tests assert.
Red first: the two terminal tests (a stdin stub whose `isatty` is true, with `input` raising `EOFError` and `KeyboardInterrupt`) failed on the missing leading newline. After the change the same two keys were run through a real pty, with a controlling terminal so that Ctrl-C raises SIGINT: each ends `\r\ntask-tracker: error: ...`, exit 1. 375 tests pass.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 6
- Issue: #10 (PR #30, review comment 6)

## [2026-11-07 16:28] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`delete` treats standard input that is not valid text as "no answer", and no longer calls every `RuntimeError` from `input` a missing answer. A closed standard input, output or error is now checked for before `input` is called.

**Rationale:**
Review comment 5 on PR #30, two of its three points.
Too narrow: `input` raises `UnicodeDecodeError` for bytes that are not UTF-8. That is a `ValueError`, so `main` printed the codec message and exit 1 with nothing deleted, but not the `task N was not deleted` line the plan states. It joins `_NO_ANSWER`.
Too wide: catching `RuntimeError` would also have hidden a `RecursionError` or `NotImplementedError` from inside `input` as a polite "no answer". The two cases wanted are the `lost sys.stdin` and `lost sys.stdout` errors, and `input` raises the same for a closed standard error, which was checked with Python 3.14.7.
`_ask` tests for those three `None` streams before it calls `input`, and the catch is gone. A `RuntimeError` from anywhere else now stays a traceback, on purpose, and has a test.
The third point, that Ctrl-C returns 1 and so does not stop a shell loop, is the recorded decision (one error line, exit 1, not 130). It is not changed here.
Red first: the non-UTF-8 test failed with the codec message, the three stream tests with `input was called`, and the `RuntimeError` test with `DID NOT RAISE`. 373 tests pass, and the full CI-parity check passes.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 6
- Issue: #10 (PR #30, review comment 5)

## [2026-11-07 16:26] Commit Summary

**Change Type:** Refactor

**Scope:** cli (`src/task_tracker/cli.py`)

**Summary:**
`_ask(prompt)` now returns the answer, or `None` when nothing can answer. `_delete` words the error (`no answer to the prompt: task N was not deleted`). The three exceptions that mean "no answer" are named once, in `_NO_ANSWER`.

**Rationale:**
Review comment 8 on PR #30. `_ask` took `task_id` only to say what `delete` did not do, so a second command that prompts could not reuse it. Returning `None` keeps the I/O helper free of the caller's wording; `_delete` already knows the task.
The exceptions are a module constant and not a tuple in the `except`, because ruff 0.16 (the lockfile version) rewrites `except (A, B, C):` to `except A, B, C:` once there is no `as` name. That is valid on Python 3.14, but the mypy 2.1.0 and flake8 7.3.0 that CI runs reject it (`multiple exception types must be parenthesized`), while ruff 0.15.17 and black accept both forms.
No `as` name was left to keep the parentheses, and a constant is also a name for the idea.
Behavior is unchanged, so the existing delete tests are the safety net: 369 pass.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 6
- Issue: #10 (PR #30, review comment 8)

## [2026-11-07 16:05] Commit Summary

**Change Type:** Fix

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
The test double that fails the test when `input` is called now raises `AssertionError` instead of calling `pytest.fail`.

**Rationale:**
The `Lint` job on PR #30 failed in `PYTHON_MYPY` with `tests/test_cli.py:1269: Missing return statement`. The function is annotated `-> str` and its only statement was `pytest.fail(...)`. With pytest installed, that call is typed `NoReturn`, so mypy accepts it. The CI run installs no pytest, so the call is `Any` and the function seems to fall off its end.
My earlier local run of mypy installed pytest (`uvx --with pytest mypy`), so it could not see this. It is now run with no extra packages, as CI does it, and fails before the change and passes after it. With pytest installed it still passes.
A plain `raise` has no return path under either setup. `main` catches only `ValueError` and `OSError`, so the `AssertionError` still reaches the test. Checked by making `delete` ask before it looks the task up: the missing-ID, no-file and prompt tests fail.

**Bugfix Context:**
Root cause: a local check that did not match the CI environment. The fix is in the test double, and the local recipe is corrected.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 6
- Issue: #10 (PR #30)

## [2026-11-07 15:59] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`, `CLAUDE.md`, `docs/implementation-plan.md`)

**Summary:**
Document the `delete` command. `README.md` gets the usage line, a `delete ID` entry (the prompt, the answers, the two output lines, the exit codes, and the missing-answer and changed-while-prompting errors), and `delete` joins the stored-before-printing and lost-write notes. `CLAUDE.md` now says features 3 to 7 exist and M1 to M6 are built. The four M6 boxes in the plan are ticked.

**Rationale:**
Each box was ticked against a test that passes: the first and fourth by the yes and no tests, the second by the missing-ID and bad-ID tests, and the third by the ID-reuse test. That test passes under both "highest + 1" and a count for `delete 3`, so the gap case (`delete 2`, then `add` gives 4) is what pins the rule; it was shown to fail against a count.
The `README.md` text first said that after `delete 3` the next `add` gets ID 3. That holds only when 3 is the highest ID, so it now says that deleting the highest-numbered task frees its ID.
`delete` saves before `_show` prints, as `add` and `update` do, so it belongs in the note about output errors.
Two earlier entries had times I guessed instead of reading from the clock (15:40 and 15:55). They now carry the commit times, 15:36 and 15:42.
Issue #10 is not changed in this commit. It still needs the "Decided" block, which waits for the project owner.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 5
- Issue: #10

## [2026-11-07 15:58] Commit Summary

**Change Type:** Fix

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
Rename the unused `prompt` argument of the two `input` replacements that another writer uses to `_prompt`, and say in the comment of the ID-reuse test which case tells "highest + 1" from a count.

**Rationale:**
The CI linters were run on the four M6 commits before the push. Pylint 4.0.6 reported `unused-argument` (W0613) on both replacements and would have failed the `Lint` job. The leading underscore is the form pylint accepts, and `input` is called with the prompt as its only argument, so the name does not matter to the caller.
The comment said a count would number both new tasks 3. That is only true for the gap case: after `delete 3` a count and "highest + 1" agree, which is why the gap case is the one that can fail.
Checked after the change: pylint 10.00, black, isort, flake8, and mypy clean at the CI versions, JSCPD 0 clones, 369 tests pass.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 6
- Issue: #10

## [2026-11-07 15:56] Commit Summary

**Change Type:** Docs

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
Pin that `add` after a `delete` numbers the new task from the highest remaining ID (D5).
Deleting task 3 and adding a task gives ID 3 again.
Deleting task 2 and adding a task gives ID 4, not 3, so the gap is not reused.
No source code changed.

**Rationale:**
Step 4 of M6 (`TODO.md`: 2026-11-07 Feature: M6 Delete).
The highest-ID case passes with the current code, and so does a count-based rule, so the gap case is the one that tells them apart.
Numbering by count was tried as a temporary mutant: the gap case failed with a duplicate-ID error, and the existing numbering test failed too. The mutant was then reverted.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 4
- Issue: #10

## [2026-11-07 15:54] Commit Summary

**Change Type:** Fix

**Scope:** CLI (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
After a yes, `delete` reads the task list again and deletes task `ID` only if it still equals the task that was shown.
A task another writer added while the prompt was open is kept.
If the task was renamed, changed, or removed meanwhile, `delete` prints one error line, exits 1, and deletes nothing.

**Rationale:**
Step 3 of M6 (`TODO.md`: 2026-11-07 Feature: M6 Delete).
The prompt waits on a person, so the list read before it can be minutes old, and saving it would drop a task added from another terminal.
`Task` is a dataclass, so `==` compares every field.
The rest of the file is saved as it was read after the answer.
The remaining window between that read and the save is the same as for every other command (#27).

**Bugfix Context (if applicable):**
The first version of `delete` saved the list read before the prompt.
Any task another process added while the prompt was open was lost on a yes.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 3
- Issue: #10

## [2026-11-07 15:53] Commit Summary

**Change Type:** Feature

**Scope:** CLI (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
Refuse a `delete` that names no task or gets no answer.
An unknown ID exits 1 before the prompt is shown.
An answer that cannot be read (end of input, a closed standard stream, or Ctrl-C) exits 1 with one error line saying the task was not deleted, and no traceback.
The list of bad IDs that `update` already tested is now one shared constant, and `delete` uses it too.

**Rationale:**
Step 2 of M6 (`TODO.md`: 2026-11-07 Feature: M6 Delete).
The three exceptions are caught only around the `input` call, because `main` handles just `ValueError` and `OSError`.
A closed standard output has no stream for the prompt, so the prompt is passed on as it is and `input` raises `RuntimeError` itself.
The shared list keeps the duplicated test cases out of the copypaste check (JSCPD, threshold 0).

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 2
- Issue: #10

## [2026-11-07 15:51] Commit Summary

**Change Type:** Feature

**Scope:** CLI (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
Add the `delete ID` command. It loads the task list, finds the task, and asks `Delete task ID: name? [y/N]` through `input`.
Only `y` or `yes` (any case, spaces around the answer allowed) deletes the task and saves the rest.
Any other answer keeps the task, prints `Kept task ID: name`, and leaves the file unwritten.
The prompt text goes through `_printable`, so a control character in a name is shown as an escape on one line.

**Rationale:**
Step 1 of M6 (`TODO.md`: 2026-11-07 Feature: M6 Delete). The prompt comes with the command, so no delete happens without a yes. The answer rule and the prompt text were settled on 2026-11-07. The file is read once here; a later step re-reads it after the answer, because the prompt waits on a person and the list can change meanwhile.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete, step 1
- Issue: #10

## [2026-11-07 15:42] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`, `docs/implementation-plan.md`)

**Summary:**
Settle the open points left in the M6 plan. The four defaults are confirmed: the default answer is no, `yes` is accepted, declining exits 0, and the list is read again after the answer. Ctrl-C and a closed standard output now join the "no way to answer" case instead of being listed as not handled. The prompt stays on standard output.

**Rationale:**
The project owner answered three questions on 2026-11-07.

- Ctrl-C raises `KeyboardInterrupt`, which `main` does not catch, so the prompt would end in a traceback. It shares the handler with `EOFError` and `RuntimeError` and exits 1, not the usual 130: nothing has changed by then, and one code is easier to state.
- A closed standard output (`>&-`) was checked with Python 3.14.7 and raises `RuntimeError: lost sys.stdout`, so the same handler already covers it. The earlier plan called it "not handled" without having checked what it did.
- The prompt goes to standard output through `input(prompt)`. A redirected output hides it, which is accepted. Rejected: standard error, which moves the tests off the `input` argument and adds a second way to write text next to `_say`.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete
- Issue: #10

## [2026-11-07 15:36] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`, `docs/implementation-plan.md`)

**Summary:**
Plan M6, the `delete` command. `TODO.md` gets the M6 entry with its steps, tests, and trade-offs. The plan's M6 section gets a "Decided (2026-11-07)" block that answers its "Think about" paragraph: what the prompt prints, what a script gets, and what happens when nothing can answer.

**Rationale:**
The prompt exists to catch a reused ID (D5), so it prints the ID and the name, escaped like every other name. The decisions that go beyond the four plan boxes are the ones a review would otherwise find later:

- `input` raises `EOFError` or `RuntimeError` when there is no terminal, and `main` catches neither, so a script would get a traceback. Both become one error line with exit 1. Checked with Python 3.14.7.
- A prompt waits on a person, so a list read before it can be stale when the save comes. The list is read again after the answer, and only a task equal to the one shown is deleted. Rejected: one read (a concurrent `add` would be lost for as long as the person takes) and a lock held across the prompt.
- Four points are taken as defaults and marked as such in both files: the default answer is no, `yes` is accepted, declining exits 0, and the second read.

Ctrl-C at the prompt and a closed standard output while prompting are named as not handled. Issue #10 is not changed in this commit. Its text is copied from the plan, so it needs the same "Decided" block once the project owner agrees.

**References:**

- `TODO.md`: 2026-11-07 Feature: M6 Delete
- Issue: #10

## [2026-11-07 15:15] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`, `TODO.md`)

**Summary:**
Record the three behavior decisions from the PR #29 review in the plan's M5 section (an update never fails because of the clock, a no-change update writes nothing, the ID is plain digits of 1 or more), and bring the M5 steps in `TODO.md` in line with them.

**Rationale:**
The plan, `TODO.md`, `README.md`, and the issue are meant to agree, and the first version of the M5 notes said the opposite of the code in two places: `updated` came straight from the clock, and a no-change update still printed `Updated`. The PR description is corrected in the same round.
The reasons and the rejected alternatives are in the `TODO.md` entry 'Fix: PR #29 review'.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #29 review, step 9
- Issue: #9 (PR #29)

## [2026-11-07 15:14] Commit Summary

**Change Type:** Fix

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
`update` joins the cases that check a corrupt list file (three kinds of bad content) and a directory in place of the list: exit code 1, one error line that names `tasks.json`, and the path left as it was.

**Rationale:**
Review comment 8 on PR #29. `README.md` lists a corrupt or unreadable task file under exit code 1 for `update`, and nothing pinned it for `update` through `main`.
The code already behaved this way, so these tests passed at once, and the check that they bite is a pair of deliberate breaks: `update` treating a corrupt file as an empty list fails three of them, and treating an unreadable file as an empty list fails the directory case.
The other half of the comment, the timeline refusal through `main`, is moot after the fix for comment 1: `update` can no longer produce a timeline error, so there is nothing to pin. The blank name and the rest of the model's refusals keep their tests.

**Bugfix Context:**
`TODO.md`: 2026-11-07 Fix: PR #29 review, step 8|Issue: #9 (PR #29, review comment 8)

**References:**

- Tests added after the behavior, because the behavior was already there and untested. A test that cannot fail proves nothing, so each was shown to fail against a version of `update` that ignores the error.

## [2026-11-07 15:13] Commit Summary

**Change Type:** Docs

**Scope:** tests (`tests/test_task.py`)

**Summary:**
The comment in the test that gives `Task.update` a date as text now says what the test pins. It used to say the model parses text 'as the CLI passes it'.

**Rationale:**
Review comment 5 on PR #29, the part that is agreed. The command line passes the `datetime` that `_due` has already parsed, so the old comment was wrong, and the test with its `type: ignore` looked like it covered a path no caller uses. What it does cover is that `update` applies the constructor's date rule, so text works as it does for `Task(...)`. The test stays and only the comment changes.
Not done, with the reasons in the reply on the thread: the strings from argparse are not converted to `Priority` and `Status` in `_changes`, and its result is not a `TypedDict`. `add` passes the checked strings the same way, `Task` owns the conversion and a test pins it, and `args` attributes are `Any`, so the `TypedDict` would check the keys and little else.

**Bugfix Context:**
`TODO.md`: 2026-11-07 Fix: PR #29 review, step 7|Issue: #9 (PR #29, review comment 5)

**References:**

- A comment change, so no test was written first.

## [2026-11-07 15:12] Commit Summary

**Change Type:** Refactor

**Scope:** cli (`src/task_tracker/cli.py`)

**Summary:**
`add` and `update` now share one list of priority choices (`_PRIORITIES`) and one `--due` definition (`_DUE_OPTION`: the converter, the metavar, and the help text). No behavior change.

**Rationale:**
Review comment 7 on PR #29, the part that is agreed. `update` copied `--priority` and `--due` from `add` word for word, so a change to the accepted format needed two edits. The help output of both commands is the same before and after, and the 329 tests pass unchanged. Two deliberate breaks (the converter dropped from the shared `--due`, `LOW` dropped from the shared choices) each fail tests.
Not done, with the reasons in the reply on the thread: the text of the 'nothing to update' message is not built from the parser, the test keeps its own copy of it, and `_settle_date_completed` is not merged with `_fill_in_defaults`, because after the comment 1 fix they apply different rules.

**Bugfix Context:**
`TODO.md`: 2026-11-07 Fix: PR #29 review, step 6|Issue: #9 (PR #29, review comment 7)

**References:**

- A refactor with the tests as the safety net, so no new test was written first. The shared pieces are a list and a mapping, not a helper function, because a function that takes a parser or a mutually exclusive group would need argparse's private group type in its signature.

## [2026-11-07 15:11] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
Every argument of `update` now has help text: the `ID`, `--name`, `--priority`, `--status`, and `--clear-due` (`--due` already had it). A test reads the `update --help` output for each argument.

**Rationale:**
Review comment 6 on PR #29. `task-tracker update -h` listed `--clear-due, -C` with no description, so the one option whose meaning is not obvious was explained only in `README.md`. The omission looked accidental, since `--due` had help text.
Five of the six cases failed first, and all pass now. Two deliberate breaks (the `--clear-due` text removed, the text of `--status` given to `--priority`) each fail a test. The test reads an argument's row with the lines indented under it, because argparse moves the text of a long option such as `--priority {CRITICAL,...}` to the next line.

**Bugfix Context:**
`TODO.md`: 2026-11-07 Fix: PR #29 review, step 5|Issue: #9 (PR #29, review comment 6)

**References:**

- The help for `--priority` and `--name` is short on purpose (`new priority`, `new name`): the choices are already printed in the usage line. `add` has the same gap for its own options and is not changed here, because the comment is about `update`.

## [2026-11-07 15:09] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`, `README.md`)

**Summary:**
The `ID` of `update` is read by a new `_task_id` converter: ASCII digits and 1 or more. `+1`, `0_1`, an ID with spaces around it, non-ASCII digits, `0`, and `-1` now exit 2 with `expected a whole number of 1 or more`, and the tests cover each.

**Rationale:**
Review comment 3 on PR #29. `type=int` accepted forms that `README.md` does not call whole numbers (`+1`, `0_1`, a padded ID, the Arabic-Indic digit one), so `update 0_1 -n x` changed task 1. `0` and `-1` reached the lookup and exited 1, although an ID below 1 can never exist (`Task` refuses it) and is a bad value like `1.5`.
The reviewer's suggestion is used: a small `type=` function that raises `ArgumentTypeError`, the same pattern as `_due`, so the rule has one home. `delete` in M6 can reuse it.
Six new cases failed first because the command accepted them, and the two old cases failed on the changed message. Three deliberate breaks (back to `int`, no ASCII check, no lower bound) each fail a test.

**Bugfix Context:**
`TODO.md`: 2026-11-07 Fix: PR #29 review, step 4|Issue: #9 (PR #29, review comment 3)

**References:**

- The ASCII check is what rejects `0_1`, a padded ID, a sign, and non-ASCII digits (`isdecimal` alone accepts the last). The lower bound is what rejects `0`. `-1` fails `isdecimal` on its own.

## [2026-11-07 15:08] Commit Summary

**Change Type:** Fix

**Scope:** task, cli (`src/task_tracker/task.py`, `src/task_tracker/cli.py`, `tests/`)

**Summary:**
`Task.update` now returns whether it changed anything. When it did not, `update` leaves the file alone and prints `No change to task N: NAME` (exit code 0) in place of `Updated task N: NAME`. `README.md` says so.

**Rationale:**
Review comment 2 on PR #29. `README.md` promised that giving a task the values it already has "changes nothing", but the command saved anyway: a hand-formatted list was rewritten in the standard layout and the line still said `Updated`. A no-change update also opened the lost-write window of #27 for no reason.
The old test could not see this, because it started from a file `save` had written and a rewrite gives the same bytes. It now starts from a file with a four-space indent. It failed first on the output line, and the model tests on `None` where a bool was expected. Three deliberate breaks (always report a change, always save, save only when nothing changed) each fail tests.
Rejected: only changing the sentence in `README.md`, which would keep the rewrite and the misleading line.

**Bugfix Context:**
`TODO.md`: 2026-11-07 Fix: PR #29 review, step 3|Issue: #9 (PR #29, review comment 2)

**References:**

- The model already compared a snapshot before and after to decide whether to move `updated`, but kept the answer to itself. Returning it lets the caller skip the write.

## [2026-11-07 15:06] Commit Summary

**Change Type:** Fix

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`, `tests/test_cli.py`)

**Summary:**
`Task.update` no longer fails when the clock is behind the task's stored times. `updated` becomes the later of the clock and the stored `updated`, and a date completed set by reaching DONE becomes the later of the clock and `stop`. The model test that expected a refusal is replaced by three that expect the update to work, and one command-level test covers rename and DONE.
`README.md` and the `TODO.md` risk notes are corrected.

**Rationale:**
Review comment 1 on PR #29. Naive local time (D6) can move back between two commands, so a task created under one time zone could not be updated under another: every update failed with `updated must not be before created` until the clock caught up. The reviewer's fix is used as it was suggested.
Five tests failed first with the reviewer's messages and with `updated` moving backwards. Three deliberate breaks (`updated` back to the clock, date completed back to the clock, the floor of `updated` taken from `created`) each fail at least one test.
Rejected: keeping the strict rule and only naming the cause in the message, because no option can repair the task and the user must wait for the clock.

**Bugfix Context:**
`TODO.md`: 2026-11-07 Fix: PR #29 review, step 2|Issue: #9 (PR #29, review comment 1)

**References:**

- Step 1 stamped `updated` and the new date completed straight from the clock, then checked the timeline. When the clock was behind `created` or `stop`, the check refused the whole update. Taking the later of the two values keeps the timeline true by construction, so the check can no longer fail for this reason.

## [2026-11-07 15:05] Commit Summary

**Change Type:** Fix

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
The test that moves a DONE task back to TO_DO or IN_PROGRESS now runs with the fixed clock and checks that `updated` is the clock reading.

**Rationale:**
Review comment 4 on PR #29: the test read the real clock through `Task.update`, so it passed only because the wall clock is later than the stored dates, and it did not check `updated` at all. Every other state-changing `update` test already uses `fixed_clock`.
It failed first on the new assertion, with the real time where the fixed clock reading should be, and passes with the fixture.

**Bugfix Context:**
`TODO.md`: 2026-11-07 Fix: PR #29 review, step 1|Issue: #9 (PR #29, review comment 4)

**References:**

- Without the fixture the test depended on the date it was run, which the project's rule for deterministic tests forbids. It never failed, which is why it went unnoticed.

## [2026-11-07 15:04] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`)

**Summary:**
Plan the review fixes for PR #29 (M5, `update`): a new `TODO.md` entry, "Fix: PR #29 review", with the order of the commits, the tests, and the trade-offs. No code changes.

**Rationale:**
The eight inline comments were each checked before any change: six were reproduced with the command in a scratch directory (a time zone change that blocks every update, a no-op update that rewrites the file, an ID such as `0_1` that is accepted) and two were confirmed from the source and the tests.
Six are to be fixed. Two are fixed in part and answered with a reason, so their threads stay open for the reviewer.
The plan also corrects a claim from step 1, that no command can make a task with a future `created`, `start`, or `stop`: `add` followed by a time zone change does.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #29 review
- Issue: #9 (PR #29, review comments 1 to 8)

## [2026-11-07 14:44] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`, `CLAUDE.md`, `docs/implementation-plan.md`, `TODO.md`)

**Summary:**
Document the `update` command now that it exists. `README.md` gets the `update` example and bullet, exit codes 1 and 2 for the new cases, and a lost-write note that covers `update`. The "stores the task before it prints" bullet now names `update` too. `CLAUDE.md` says features 3 to 6 exist. The six M5 boxes in the plan are ticked, and `TODO.md` records the one edge case found in step 1.

**Rationale:**
The `README.md` and `CLAUDE.md` text was drafted while the code was written, and held back until the command could be checked against it. Before this commit I ran `update` in a scratch directory and compared each claim:
the output line, exit 2 for an unknown status, an ID that is not a whole number and `--due` with `--clear-due`, exit 1 with the file untouched for no task, no option and a blank name, and date completed set and cleared on the status change.
The edge case is a task whose `start` or `stop` is later than the clock: marking it `DONE` is refused. No command can make such a task, so it is recorded as accepted and not handled.
Issue #9 is not changed here. In M4 the boxes were ticked once CI was green, so that waits for the pull request.

**References:**

- `TODO.md`: 2026-11-07 Feature: M5 Update, step 4
- Issue: #9

## [2026-11-07 14:41] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`update` now refuses two commands with a one-line error and exit code 1: one that names no option, and one whose ID matches no task. Both are checked before the file is written, and in the no-option case before it is read. The file is left byte for byte unchanged, and a missing file is not created.
The module-level pylint suppression for `too-many-lines` is now needed, with the reason beside it.

**Rationale:**
A command that gives no change would otherwise exit 0 and print a success line, which hides a forgotten or mistyped flag, as decided for M5. An unknown ID is refused rather than skipped, so the user sees that nothing changed.
The checks use `ValueError`, which `main` already turns into one error line and exit code 1, so the error path is not duplicated.

**References:**

- `TODO.md`: 2026-11-07 Feature: M5 Update, step 3
- Issue: #9

## [2026-11-07 14:39] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`update ID` changes a stored task's name, priority, status, or due date. It passes only the options that were given to `Task.update`, and `--due` and `--clear-due` are mutually exclusive. Every other task is saved unchanged.
The test helper `_done` now builds on a new `_stored` helper, so the record is written in one place.
Refusing an update with no change and refusing an unknown ID come in the next step.

**Rationale:**
The command only parses options and saves, and the rule stays in `Task.update`, as decided for M5. Options default to `None`, so a missing option is told apart from one given with its default value. `due` is left out of the keyword arguments unless a flag is given, because `None` means "clear the date" to `Task.update`.
The short forms are checked against the long forms byte for byte, so a mistake in a short form cannot pass unnoticed.

**References:**

- `TODO.md`: 2026-11-07 Feature: M5 Update, step 2
- Issue: #9

## [2026-11-07 14:33] Commit Summary

**Change Type:** Feature

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`)

**Summary:**
`Task.update` changes an existing task's name, priority, status, and due date. Its arguments are keyword-only. `None` means "not given" for name, priority, and status, while `due` uses the existing `_UNSET` marker so that `None` can clear the date.
The method reads the clock once, moves `updated` only when a field changes, and sets or clears date completed with the status (Q4). When the result breaks a rule, every field is restored from a snapshot before the error is raised.
Passing `id`, `created`, `updated`, `description`, `start`, or `stop` raises `TypeError`, because the method has no such parameter.

**Rationale:**
The update rule sits beside `_now` and `_validate`, so the command added in a later step stays thin and the model can be tested without argparse. The rejected alternative, the command assigning fields itself, would need the clock and the validation copied or moved out of the model. `TODO.md` records it.
A snapshot with restore is used instead of checking the change first, because the timeline rules already check a whole task. Running them on the changed task and undoing on failure reuses every rule without a second copy.

**References:**

- `TODO.md`: 2026-11-07 Feature: M5 Update, step 1
- Issue: #9

## [2026-11-07 14:26] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`, `docs/implementation-plan.md`, `README.md`)

**Summary:**
Plan M5, the `update` command. `TODO.md` gets the M5 entry with its steps, tests, and trade-offs. The plan's M5 section gets a "Decided (2026-11-07)" block, and Q3 is closed: `update` does not set `start` and `stop`. The `README.md` options table gets `--clear-due` (`-C`), and its columns are re-aligned for the wider cell.

**Rationale:**
The M5 "Think about" paragraph asked four questions, and the project owner answered each in turn: the task owns the update rule (`Task.update`), a due date is cleared with `--clear-due`, `update` with no option is an error, and `start` and `stop` stay out of reach. Recording them before any code means the red tests have nothing left to decide.
Four smaller points were taken as defaults and are marked as such in both files: the `-C` short form, no change to `updated` when a value is the same, `DONE` to `DONE` keeping its date completed, and `description` not being settable.
Rejected alternatives are written next to each decision in `TODO.md` and the plan.
Issue #9 is not changed in this commit. Its text is copied from the plan, so it needs the same "Decided" block and is the next step once the project owner agrees.

**References:**

- `TODO.md`: 2026-11-07 Feature: M5 Update
- Issue: #9

## [2026-11-07 13:53] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
The sort key for the done tasks now raises a `ValueError` for a DONE task without a date completed, where it used an `assert`. `main` turns that into the usual one-line error on standard error and exit code 1. Before, the same task gave a traceback, and under `python -O` it sorted without any error.

**Rationale:**
Review comment 2 on PR #28 showed that the assert is removed by `python -O`, and that the comparison then fails only when a broken record is mixed with a good one. The project owner chose the exception over the assert, because it is the same in every mode and reuses the error path `main` already has.
The new test hands the command a DONE task with no date completed, which `load` refuses to build, so the task is passed in directly. It failed first with a bare `AssertionError` from `main`, and a version of the branch that returns instead of raising fails it. I also ran the command under `python -O` with the asserts confirmed stripped: one error line and exit code 1.
The cost is a branch that real data cannot reach, which the new test covers.

**Bugfix Context:**
Not reachable with stored data today, because `Task` and `load` refuse such a record. The change makes the sort say so by itself in every mode, if that rule is ever broken.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #28 review, step 8
- Issue: #8 (PR #28, review comment 2)

## [2026-11-07 13:44] Commit Summary

**Change Type:** Docs

**Scope:** docs (`SUMMARY.md`)

**Summary:**
Corrected two sentences in the 13:03 entry that the review of PR #28 made false. One said `README.md` needed no edit; it now says that was the first judgment and that the Commands section was updated. The other said issue #8 still had its boxes unticked; it now says the issue was edited after that commit. No code changes.
Issue #8 itself was updated on GitHub: its five extra acceptance items and the three decisions from the plan are now in it, all ticked, so it no longer closes without them.

**Rationale:**
Review comment 6 on PR #28. The project `CLAUDE.md` says to update the plan, the matching issue, and `README.md` together, and step 4 of the M4 entry promised the issue would carry the extra items and the decisions. Only the two original boxes had been ticked, and the `Closes #8` in the pull request would have closed the issue without the rest.
The issue text was built from the plan by script, not typed again, so the two cannot differ; a diff of the old and new body showed only the added items, the new section, and one sentence in the footer.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #28 review, step 7
- Issue: #8 (PR #28, review comment 6)

## [2026-11-07 13:43] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`)

**Summary:**
The Commands section of `README.md` now documents `list --all`. The example block gains `uv run task-tracker list --all`.
A new bullet says what the flag shows (every task, the current ones first in the usual order, then the done ones by date completed and ID), that the lines are unchanged so the date completed is not shown, and the `No tasks in <path>` message.
It also says that plain `list` keeps its own message, including when every task is done.

**Rationale:**
The review of PR #28 pointed out that this section is where a user learns the commands, and it never mentioned the flag. The feature list and the options table already named `--all`, which is why the PR description said no change was needed; that was wrong, because they are a spec and a table, not usage. The description is corrected too.
The earlier `SUMMARY.md` entry for the plan and `CLAUDE.md` has the same wrong sentence; it is corrected in the commit for the review comment about issue #8.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #28 review, step 6
- Issue: #8 (PR #28, PR-level comment)

## [2026-11-07 13:42] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`, `SUMMARY.md`)

**Summary:**
Corrected what the documents said about the done-order `assert` under `python -O`. They said the comparison "fails with a `TypeError`, still loudly". It does only when a broken record is compared with a good one; one such record, or several, sort without an error. The `TODO.md` decision and the earlier `SUMMARY.md` entry now say so. No code changes.

**Rationale:**
Review comment 2 on PR #28 reported this, and it was reproduced first: under `python -O` one done task without a date completed sorted as `[1]`, two as `[1, 2]`, and only a mix with a good record raised.
The assert stays. The guarantee is `Task._validate`, which runs on construction and in `restore`, so a broken record cannot reach the sort; the assert only tells the type checker. The decision was made with the wrong sentence among its pros and cons, so the project owner is asked to confirm it.
Superseded: the review of PR #28 replaced the `assert` with a `ValueError` (see the 13:53 entry).
The other part of the comment, a typed accessor on `Task`, is not done: there is one reader today, and the reasons are in the `TODO.md` entry for this review.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #28 review, step 5
- Issue: #8 (PR #28, review comment 2)

## [2026-11-07 13:41] Commit Summary

**Change Type:** Fix

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
Added a test that the done tasks of `list --all` sort on the full date completed, not on the day. Two tasks are completed on 2026-10-05, the lower ID at 17:00 and the higher at 09:00, and the 09:00 one must come first.

**Rationale:**
Review comment 5 on PR #28. Every done task in the earlier tests was completed at midnight, so a key cut to the day passed the whole suite, and the ID tie-break hid the difference. The new case gives the two keys different answers.
The test passes against the current code, so it was checked with a deliberate break instead of a red run: with the key cut to the day, this test fails and the other 263 still pass, which confirms the gap the comment described.

**Bugfix Context:**
Not a bug in the code: the key was already the full timestamp. The gap was in the tests, which could not tell the two apart.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #28 review, step 4
- Issue: #8 (PR #28, review comment 5)

## [2026-11-07 13:40] Commit Summary

**Change Type:** Refactor

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
The `_done` test helper no longer spells out the eleven stored fields. It starts from `asdict(Task(task_id, name))` and overrides the seven values a done task changes (the four stamps, `due`, `status`, and `date_completed`).

**Rationale:**
Review comment 4 on PR #28 said `_done` was a third copy of the stored record, so a new `Task` field would need a change in three test modules. This removes the copy from the new code: the field list now comes from the dataclass. As a check, a throwaway field added to `Task` leaves the eight list tests passing.
The comment suggested moving `stored()` from `test_task.py` into a shared module. Not done: that call cannot build these records, because `stored()` has `created` on 2026-10-10 at 09:00, after the dates completed here, and `restore` refuses an earlier date completed. Making it work overrides nine of eleven fields, and moving it edits M1 tests outside this diff.
The copies in `test_task.py` and `test_storage.py` remain.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #28 review, step 3
- Issue: #8 (PR #28, review comment 4)

## [2026-11-07 13:39] Commit Summary

**Change Type:** Refactor

**Scope:** cli (`src/task_tracker/cli.py`)

**Summary:**
`_list` builds the empty-list message once, from a word that is `tasks` under `--all` and `current tasks` otherwise. Before, it tested the flag a second time and returned from two near-identical branches. The text printed is the same in every case.

**Rationale:**
Review comment 3 on PR #28. One `if` fewer, and the wording choice now sits next to the comment that explains it. No test was added because no behavior changed: the five tests that pin the two messages are the safety net, and swapping the two words makes all five fail.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #28 review, step 2
- Issue: #8 (PR #28, review comment 3)

## [2026-11-07 13:38] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
The help for `list` in `task-tracker --help` now reads `list the current tasks (all tasks with --all)`. It used to say only `list the current tasks`, which told a reader the command could never show finished work.

**Rationale:**
Review comment 1 on PR #28. The new test reads the top-level help and checks that the `list` line names `--all`; it failed on the old text before the change. It sets a wide terminal, so argparse does not wrap the line being checked.

**Bugfix Context:**
The M4 change added the flag and its own help but left the one-line description that the top-level help prints. That line is the first thing a user reads, so it was out of date as soon as the flag existed.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #28 review, step 1
- Issue: #8 (PR #28, review comment 1)

## [2026-11-07 13:37] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`)

**Summary:**
Added the plan for answering the review of PR #28 to `TODO.md`: seven steps, one per comment, the tests each needs, and what is declined and why. No code changes.

**Rationale:**
The project rules ask for the plan before any fix. Each claim in the review was checked first, and one of them showed that a sentence I wrote earlier was wrong: under `python -O` the done-order assert does not always fail loudly. The plan records that, keeps the assert, and asks the project owner to confirm the choice with the corrected facts.
Superseded: the review of PR #28 replaced the `assert` with a `ValueError` (see the 13:53 entry).
Two comments are answered in part with a reason (an accessor on `Task`, and a shared module for the stored record), so their threads stay open for the reviewer.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #28 review
- Issue: #8 (PR #28)

## [2026-11-07 13:22] Commit Summary

**Change Type:** Docs

**Scope:** docs (`SUMMARY.md`)

**Summary:**
Reworded one sentence in the rationale of the previous `SUMMARY.md` entry. It said who wrote the M4 code; it now says only that the sentence removed from `TODO.md` named who would write the code, which is not how M4 was worked. No code changes.

**Rationale:**
The project rules ask for no statements about how the code was generated in the documentation. The previous entry was already pushed, so the wording is corrected in a new commit instead of rewriting history.

**References:**

- `TODO.md`: 2026-11-07 Feature: M4 List all
- Issue: #8

## [2026-11-07 13:21] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`)

**Summary:**
Removed the sentence "You write the tests and the code" from the objective of the M4 entry in `TODO.md`. The entry now says only that it fixes the order and the traps. No code changes.

**Rationale:**
The sentence named who would write the code, which is not how M4 was worked, so it was no longer true. The same sentence in the M2 entry is left as it is: it records how that milestone was worked.
Before this commit the unpushed history was also tidied: the one-word wording fix to the first M4 `SUMMARY.md` entry was folded into the commit it belonged to, so the branch has three code commits as the plan describes. The final tree was identical before and after.

**References:**

- `TODO.md`: 2026-11-07 Feature: M4 List all
- Issue: #8

## [2026-11-07 13:03] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`, `CLAUDE.md`, `SUMMARY.md`)

**Summary:**
Closed out M4 in the docs. The M4 section of the plan gains five Given/When/Then items (done tasks with one date completed, a done task due first, only done tasks, the empty-list wording, a corrupt file), a record of the three decisions, and all seven boxes ticked.
The project `CLAUDE.md` now says that features 3, 4, and 5 exist and that M1 to M4 are built. One earlier `SUMMARY.md` entry said the options table lives in `TODO.md`; it is in `README.md`, and the entry is corrected.

**Rationale:**
The project `CLAUDE.md` says to update the plan, the matching issue, and `README.md` together when a milestone changes. `README.md` was first judged to need no edit, because feature 4 and the options table already name the flag. The review of PR #28 showed that the Commands section did need it, and it was added there.
Each box was ticked only after a passing test covered it. The full suite (262 tests), coverage (97%, with the output-failure branches counted in child processes as before), and the linters CI runs on Python and Markdown were run on this commit's parent, and `list --all` was run by hand in a scratch directory.
Issue #8 was edited on GitHub after this commit: its two boxes were ticked, and the review of PR #28 added the five extra items and the three decisions.

**References:**

- `TODO.md`: 2026-11-07 Feature: M4 List all, step 4
- Issue: #8

## [2026-11-07 12:59] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`list --all` over a missing or empty file now says `No tasks in <path>`, and exits 0. Plain `list` still says `No current tasks in <path>`, including when the file holds only done tasks.
The corrupt-file test also runs `list --all`, and it already passed, because the load error comes before any wording is chosen.

**Rationale:**
`No current tasks` is wrong under `--all`, where done tasks count too. A hint at `--all` in the plain message was rejected, because the spec never asked for it.
The wording is chosen after the lines are built, so the message check stays in one place.

**References:**

- `TODO.md`: 2026-11-07 Feature: M4 List all
- Issue: #8

## [2026-11-07 12:58] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
Added `-a` as the short form of `list --all`. The parametrized test runs both forms and checks that each gives the same order.

**Rationale:**
The short form follows the options table in `README.md` and shares the `dest` of the long form, so the two cannot drift apart.
The test is parametrized on the flag rather than repeated, so a new alias needs one entry in the list.

**References:**

- `TODO.md`: 2026-11-07 Feature: M4 List all
- Issue: #8

## [2026-11-07 12:57] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
Added `list --all`, whose flag is stored as `include_done`. It lists the current tasks in the M3 order, then the done tasks by date completed, then ID. Plain `list` is unchanged.
The existing plain-list ordering test now builds its file with the same shared helper as the new tests, which keeps the copypaste check (threshold 0) at zero clones.

**Rationale:**
The done half sorts by `(date_completed, id)`, not by the M3 key, as `TODO.md` decides. Most done tasks have no due date, and the ID settles ties the same way it does in M3.
The `assert` tells pyright that a DONE task has a date completed. It adds no branch to cover.
Superseded: the review of PR #28 replaced the `assert` with a `ValueError` (see the 13:53 entry).
The done tests build their tasks with `Task.restore`, because the constructor cannot store a past completion date.

**References:**

- `TODO.md`: 2026-11-07 Feature: M4 List all
- Issue: #8

## [2026-11-07 12:52] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`)

**Summary:**
Recorded the four M4 decisions in the `TODO.md` entry, changing "proposed" to "decided" and adding what was rejected.
The done tasks sort by date completed, then ID. The sort key states the "a done task has a date completed" invariant with an `assert` for the type checker.
Superseded: the review of PR #28 replaced the `assert` with a `ValueError` (see the 13:53 entry).
The list line stays as M3 made it. `list --all` over an empty file says `No tasks in <path>`. The flag's value is named `include_done`. No code changes.

**Rationale:**
The project owner went through each proposal and chose the recommended option every time.
The one that got discussion was the order of the done tasks: sorting them by the M3 key (due date, priority, ID) would reuse one key for both halves, but it contradicts `README.md` feature 4 and issue #8.
Most done tasks also have no due date, so they would fall to priority and ID, which say nothing about finished work.
The `assert` was chosen over a `datetime.max` stand-in (dead code that would sort a broken record last) and a `ValueError` (an unreachable branch that needs a forged task to cover). `python -O` strips it, and a broken record would then sort without an error unless it is compared with a good one (corrected in the review of PR #28). It cannot reach the sort, because `Task` checks the date
on every load.
Superseded: the review of PR #28 replaced the `assert` with a `ValueError` (see the 13:53 entry).
The plan, `README.md`, and issue #8 are not edited here: no decision changed their text, because the spec's order stands. They are updated in step 4 of the entry, with the ticked boxes.

**References:**

- `TODO.md`: 2026-11-07 Feature: M4 List all
- Issue: #8

## [2026-11-07 12:36] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`)

**Summary:**
Added the plan for M4, `list --all`, to `TODO.md`: five steps (the `--all` flag, the `-a` short flag, the empty-list wording, the docs, the local checks), the tests to write, and the risks. No code changes.

**Rationale:**
The project rules ask for the plan before any code, on a branch cut from `develop`. M3 merged as PR #26, so the branch starts from a `develop` that has `add` and `list`.
The entry fixes the traps before the tests are written. The done tasks must be built with `Task.restore`, because the constructor rejects a date completed before `created`. The done half must sort by date completed, then ID, and a test with the later ID completed first would fail an ID order.
The sort key, the list line, the empty-list wording, and the name of the flag's destination are proposed with reasons and left open for the project owner to veto, as in the M2 and M3 entries.

**References:**

- `TODO.md`: 2026-11-07 Feature: M4 List all
- Issue: #8

## [2026-11-07 12:11] Commit Summary

**Change Type:** Refactor

**Scope:** task and storage (`src/task_tracker/task.py`, `src/task_tracker/storage.py`, `tests/test_task.py`, `tests/test_storage.py`)

**Summary:**
`Task.restore` takes one argument, the record, instead of the record spread into keyword arguments. `Task.restore(record)` replaces `Task.restore(**record)`, so no stored key can collide with a parameter of the method, whichever parameters it gains later. The positional-only `cls` from the earlier fix and the paragraph that explained it are gone.
The behavior seen from outside is the same: a key named `cls` or `record` is still reported as an unknown field.

**Rationale:**
Review comment 7 said that the `cls` collision was a symptom of spreading an untrusted dict into `**kwargs`, and that taking the mapping removes the class of bug and the special case. I first planned to answer it with a reason, and one of the reasons was wrong. I wrote that a mapping would reverse an earlier decision;
the commit I had in mind is about the dataclass fields, and the one that made `restore` take `**record` (`db9f244`, from the review of PR #25) did it so that the dataclass is the single list of fields. A mapping keeps that, and its stated cost (no field list in the signature) is the same in both shapes.
With that reason gone, what is left against the change is 20 mechanical edits to call sites, which pytest and the type checker verify, so I made the change. The plan in `TODO.md` is corrected to say so.
The tests were converted first and seen failing (48 failures and 8 setup errors, all `takes 1 positional argument`). The `cls` test now also covers a key named `record`, the parameter's own name. The test that checks that positional fields are refused is renamed to say what it protects: a record is one argument, so the fields cannot be swapped.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #26 review, second round, step 10
- Issue: #7 (PR #26, review comment 7)

## [2026-11-07 12:07] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`, `README.md`, `TODO.md`)

**Summary:**
Recorded what the second round of review changed. The plan gains two checked Given/When/Then items (the error line and the bidirectional controls; a failed write and a closed standard output) and two "Decided" bullets, and its escaping bullet now lists the bidirectional controls and says the error line is escaped too.
`README.md` says that text-direction controls are escaped and that a closed standard output ends with exit code 0.
The statements that called the `--due` converter a repetition of the naive-time rule ("two places to change") are corrected in `TODO.md` and the plan: it calls `as_naive_datetime` now.

**Rationale:**
The project `CLAUDE.md` says to update the plan and `README.md` together with a decision. Three decisions changed in this round: the `--due` rule lives in one place, the escaped set grew, and a closed output stream is a success. The earlier text for the first would have misled the next reader into thinking the cost was still there.
The `TODO.md` entry for the first review round is kept as the record of what was decided then, with a sentence that says what changed after it, instead of being rewritten.
Issue #7 does not need an edit: its acceptance criteria are the original nine and are all ticked.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #26 review, second round, step 9
- Issue: #7 (PR #26)

## [2026-11-07 12:06] Commit Summary

**Change Type:** Fix

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
The checked plan item for a name that UTF-8 cannot hold now has a test at the command line. The test that covered a blank name is parametrized with a second case: `main(["add", "bad \udcff"])` exits 1, prints one line saying `name must be valid UTF-8 text`, and writes no file. No production code changes.

**Rationale:**
Review comment 8 noticed that the M3 plan ticks "`add` with a name that UTF-8 cannot hold exits 1 and writes nothing", while the only tests for it were in `test_task.py` and `test_storage.py`, which check the model and the file. Nothing proved that the command line turns the model's refusal into the promised result.
The behavior was already right, as the comment said, so the test passes as soon as it is written. It was checked the other way round instead: removing the name check from `Task` makes this case fail first, ahead of the model and storage tests.
The blank-name test was widened instead of copied, so the two cases share one body. Its name now says what both have in common: a name that cannot be kept.

**Bugfix Context:**
Review comment 8 on PR #26. A gap in the tests, not a defect in the program.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #26 review, second round, step 8
- Issue: #7 (PR #26, review comment 8)

## [2026-11-07 12:05] Commit Summary

**Change Type:** Refactor

**Scope:** cli and task (`src/task_tracker/cli.py`, `src/task_tracker/task.py`)

**Summary:**
`--due` is read with the rule `Task` already applies to every date, instead of a second copy of it. `_due` calls `as_naive_datetime` (the helper in `task.py`, no longer private) and only translates its `ValueError` into the `ArgumentTypeError` that gives the message and exit code 2. Behavior is unchanged: the same 249 tests pass.

**Rationale:**
Review comment 6 found that `_due` re-implemented what `_as_naive_datetime` does: parse an ISO 8601 text, reject a UTC offset, drop the microseconds. I had recorded the repetition as a known cost ("two places to change if D6 changes"), and the review showed the cost was avoidable. The helper only needed a public name; its docstring now says why. Rejected:
leaving the copy because the code is only three lines, since a rule repeated in two files drifts the first time D6 changes.
The test for the refactor is the existing set, which pins the behavior from outside: four bad values, a UTC offset, a timed value, and the short flags. Two deliberate breaks show it still has teeth: a rule that accepts offsets is caught by the CLI tests and the model tests, and a `_due` that does not translate the error is caught by the message checks.
The docs that call the repetition a cost (`TODO.md`, the plan) are corrected in the docs commit that closes this round.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #26 review, second round, step 7
- Issue: #7 (PR #26, review comment 6)

## [2026-11-07 12:04] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
The bidirectional formatting characters are escaped on output: the marks U+061C, U+200E and U+200F, the embeddings and overrides U+202A to U+202E, and the isolates U+2066 to U+2069. A name such as `invoice<U+202E>gpj.exe`, which a terminal that applies the Unicode bidirectional algorithm would draw as `invoiceexe.jpg`, now lists as `invoice‮gpj.exe`.
The zero-width joiner and the wide space are still printed as text, so an emoji sequence and a name in another language are unchanged.

**Rationale:**
Review comment 4 pointed out that a name from a shared file could reorder how the rest of its line is displayed, which is the same threat the escaping answers for control characters. The comment listed 11 characters. I enumerated the Unicode data to check the set and added a twelfth, U+061C ARABIC LETTER MARK, the third bidirectional mark beside U+200E and U+200F:
leaving it out would have made the rule cover two of the three marks, for no reason. U+070F, also a format character with a right-to-left class, is not a bidirectional control and is left as text.
The tests were written first. Eleven failed: four names through `list` and seven range edges. The cases next to each range (including U+200D, U+2010, U+061B and U+061D) pass before and after, and keep the rule from growing.
Seven deliberate changes to the new ranges (dropping U+061C, shortening or shifting each of the two ranges, shortening the marks, and widening a range over U+200D) are each caught.
The comment above the pattern now says why each group is escaped. Its claim of "about 20 times faster" was corrected to "an order of magnitude", which is what I measured (16.7 ms to 1.3 ms for 3000 lines).

**Bugfix Context:**
Review comment 4 on PR #26. Root cause: the escaped set was chosen as the Unicode categories `Cc`, `Zl` and `Zp`, and the bidirectional controls are in `Cf`, a category that also holds the joiner that must stay text.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #26 review, second round, step 6
- Issue: #7 (PR #26, review comment 4)

## [2026-11-07 12:03] Commit Summary

**Change Type:** Refactor

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`_printable` finds the characters to escape with one compiled regular expression, `[\x00-\x1f\x7f-\x9f  ]`, instead of calling `unicodedata.category` on every character. The output is the same. Escaping 3000 typical lines went from 16.7 ms to 1.3 ms. The `unicodedata` import, the `_UNSAFE_CATEGORIES` set, and the per-character `map` are gone.

**Rationale:**
Review comment 5 observed that `Cc`, `Zl` and `Zp` are exactly those ranges. I checked it over all 1,114,112 code points before agreeing: 0 mismatches. A scan of the whole line is faster and shorter than a Python call per character, and the code says in one place what is escaped.
Because a refactor has to leave behavior alone, the safety net came first: two parametrized tests pin the first and last character of each escaped range (NUL, unit separator, DEL, the first and last C1 control, and the two separators) and the character next to each range that must stay text (space, `~`, no-break space, hyphenation point, narrow no-break space).
They passed on the old code, then on the new. Four deliberate breaks of a range edge are each caught. A fifth, which escapes the space, passes, and that is expected: `unicode_escape` leaves a printable space as it is, so the change cannot be seen.
The comment above the pattern records the equivalence with the three categories and the measured gain, so the next reader does not have to rediscover them.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #26 review, second round, step 5
- Issue: #7 (PR #26, review comment 5)

## [2026-11-07 12:01] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
The error line is escaped like the rest of the output. A stored record with the key `key<ESC>[2J<newline>second line` used to make `task-tracker list` write the escape sequence to the terminal and a second line to standard error; the error now reads `unknown field(s): key\x1b[2J\nsecond line` on one line.
All text the program writes goes through one function, `_say(line, stream)`, which escapes it for that stream.
One related case is fixed with it: when standard error is closed, `print(file=None)` wrote the error to standard output, into the output another program may be reading. `_say` now writes nothing to a closed stream.

**Rationale:**
The output escaping answered a real threat (`README.md` expects lists to be shared), but only for standard output. `Task.restore` builds `unknown field(s)` from the record's own keys, so the other sink had the same exposure and broke the "one line" promise for errors as well.
The review offered two shapes, and the one chosen is a small `_say(text, stream)` for both streams, not a second call to `_printable` at each print, so a future print cannot forget it. `_printable` now takes the stream, because the encoding to fall back from belongs to the stream it is written to.
Two tests were written first and seen failing: the hostile key (two lines, raw escape) and the closed standard error (the message appeared on standard output). Three deliberate breaks of the code: the closed-stream guard is caught, and an unescaped error in `main` is caught.
An unescaped "cannot write the output" line is not caught, because that message holds only the operating system's error text and has nothing to escape; it uses `_say` anyway so that the program has one way of writing.

**Bugfix Context:**
Review comment 3 on PR #26. Root cause: escaping was applied by one caller of `print` and not by the other.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #26 review, second round, step 4
- Issue: #7 (PR #26, review comment 3)

## [2026-11-07 12:00] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`task-tracker list >&-` and `task-tracker add x >&-`, with descriptor 1 closed, no longer end in an `AttributeError` traceback. They finish with exit code 0 and print nothing, because there is nowhere to print to. For `add` this matters most: the task was saved first and the traceback came after it.

**Rationale:**
When descriptor 1 is closed at start, which happens under cron and some service managers, `sys.stdout` is `None`. `print` treats that as "nowhere to write", but `_printable` read `sys.stdout.encoding` first, and `_show` would have failed on `sys.stdout.flush()` next. The review named the first; the guard at the top of `_show` covers both with one `if sys.stdout is None:
return 0`. The exit code is 0 because the command did its work and a program with no output stream has not failed. Rejected: `getattr(sys.stdout, "encoding", None)` in `_printable` alone, which fixes the first line and leaves the `flush()` failure behind it.
Two tests were written first and seen failing with the traceback, one for each command. They start the real program through `sh` with descriptor 1 closed, and check that standard error is empty, the exit code is 0, and the stored tasks are as expected. Two deliberate breaks of the code are each caught: no guard, and a guard that returns 1.

**Bugfix Context:**
Review comment 2 on PR #26. Root cause: the code assumed `sys.stdout` is always a stream, and Python documents that it can be `None`.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #26 review, second round, step 3
- Issue: #7 (PR #26, review comment 2)

## [2026-11-07 11:58] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
A write failure that is not a broken pipe now ends with exit code 1 and exactly one line on standard error. It used to print `cannot write the output: ...`, then `Exception ignored while flushing sys.stdout`, and exit with 120. A full disk, a file-size limit, or an I/O error behaved the same way.
Both failure branches of `_show` now call one helper, `_discard_stdout`, and the helper closes the extra descriptor it opens, which the first version leaked.

**Rationale:**
A failed write leaves its bytes in the buffer, and Python flushes stdout once more at exit. Only the broken-pipe branch pointed stdout at devnull, so the other branch let that second flush fail and turn the exit code into 120. This breaks the promise in `README.md` of one error line and a plain exit code 1. The fix is the one the review described:
a single helper used by both branches, with the descriptor closed after `dup2`.
The old test for this case replaced `sys.stdout` with a fake object, so there was no buffer for Python to flush again, which is why it never saw the bug.
The new tests run the real command in a child process with standard output on a read-only descriptor, which fails every write with EBADF, and they check the exit code and the error lines for `list` and for `add` (the task stays saved).
The leaked descriptor cannot be seen from outside a process that is about to exit, so two small in-process tests pin the helper itself: later writes go to devnull, and no extra descriptor stays open. A deliberate break that removed the `close` first survived, which is why that test exists.
The fake `sys.stdout` for those tests is installed inside the test body, because pytest's capture puts its own stream back when the body starts; my first version set it in a fixture and redirected the capture file instead.

**Bugfix Context:**
Review comment 1 on PR #26. Root cause: the cleanup for a failed flush existed in one `except` branch and not in the other.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #26 review, second round, step 2
- Issue: #7 (PR #26, review comment 1)

## [2026-11-07 11:55] Commit Summary

**Change Type:** Refactor

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
The helper that runs `task-tracker list` in a child process is now a context manager, `_list_in_a_new_process(folder, stdout)`. It opens the error file, starts the process, yields it, and waits for it when the block ends. This removes the `# pylint: disable=consider-using-with` line, which had no reason beside it. No behavior changes: the same 215 tests pass.

**Rationale:**
Review comment 9 asked for the reason to be written next to the suppression, because the project `CLAUDE.md` requires one for every pylint suppression and forbids loosening the rules. The reason was that the caller closed the process, which is a promise made across two functions. A context manager makes the promise structural:
`Popen` is entered with `with`, so the check has nothing to flag and nothing to suppress. A reason comment would have kept the suppression and the need to remember it.
The caller no longer has to remember `os.close` order and `with child` either; it uses the child inside one block. The refactor was checked against the two pipe tests with deliberate breaks of the code (no `BrokenPipeError` branch, no flush), and both are still caught.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #26 review, second round, step 1
- Issue: #7 (PR #26, review comment 9)

## [2026-11-07 11:54] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`)

**Summary:**
Planned the work that answers nine more inline review comments on PR #26: nine steps, each with its commit subject, the tests that pin it, and the risks. Eight comments are fixed and one (#7) is answered with a reason instead of a code change.

**Rationale:**
The project rule is to plan in `TODO.md` before any code changes. Every claim in the review was reproduced first:
exit 120 after a failed write, the `AttributeError` with a closed standard output (and the task saved before it), an escape sequence and a second line on standard error from a hostile key, the bidirectional controls passing through, and the 16.7 ms against 0.9 ms for the per-character lookup.
Two points go beyond what the comments asked for, and both are recorded as risks: U+061C joins the escaped bidirectional controls, and the closed-output fix also covers `flush()`, which would fail on `None` the same way as `.encoding`.

**References:**

- `TODO.md`: 2026-11-07 Fix: PR #26 review, second round
- Issue: #7 (PR #26)

## [2026-11-01 18:22] Commit Summary

**Change Type:** Fix

**Scope:** tests and docs (`tests/test_cli.py`, `SUMMARY.md`, `TODO.md`)

**Summary:**
CI's `Lint` job failed on the push of the review fixes: codespell 2.4.2 in super-linter read the three letters before the backslash in the escaped form of an accented example word as a misspelling of "calf" (`SUMMARY.md`, `TODO.md`, and `tests/test_cli.py`). The ASCII-output test now uses the name `Zoë ☕`, expecting `Zo\xeb \u2615`, and the two docs describe the escape in words.
No behavior changes.

**Rationale:**
The escape is correct output, but the word was split by the backslash, so a spell checker sees a fragment. Changing the example is cheaper and clearer than adding a codespell ignore word for the whole repository, and the test checks the same thing with any non-ASCII letter.
The unescaped `café` in the other tests is not flagged, because the checker reads `é` as part of the word.
My local checks run ruff, black, isort, flake8, pylint, mypy, markdownlint, textlint, Prettier, and the duplicate-code check at the CI versions, but not codespell, which is why this reached CI. It now has been run locally at 2.4.2 over every tracked file and reports nothing.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review
- Issue: #7 (PR #26, CI)

## [2026-11-01 18:19] Commit Summary

**Change Type:** Fix

**Scope:** repository (`.gitignore`)

**Summary:**
`.gitignore` now ignores `/tasks.json` and `.tasks.json.*.tmp`. Running the example in `README.md`, `uv run task-tracker add ...`, from the repository root writes `tasks.json` there, and a save that is killed leaves a `.tasks.json.<random>.tmp` file behind. Neither was ignored, so a later `git add .` would have committed a personal task list.

**Rationale:**
Review comment 11. The `/tasks.json` pattern is anchored to the repository root, so it does not touch any other file of that name, and `git check-ignore` confirms it: `tasks.json` and a temporary file in any directory are ignored, `tests/tasks.json` is not, and the existing `!.vscode/tasks.json` exception still leaves that file un-ignored.
`README.md` says the temporary pattern belongs in `.gitignore` when the list lives in a repository.
This change also covers a gap the review noted in the commit before it, `0e0d554` (`update .gitignore`, which added `CLAUDE.local.md`): that commit has no `SUMMARY.md` entry. That is recorded here so the log is complete: it ignores `CLAUDE.local.md`, a private per-project instructions file that is not meant to be checked in.
The subject of that commit is not reworded because that would need a force-push.

**Bugfix Context:**
Review comment 11 on PR #26. Root cause: M3 is the first milestone that writes a file named `tasks.json` in the directory it is run from, and nothing ignored it.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review, step 9
- Issue: #7 (PR #26, review comments 8 and 11)

## [2026-11-01 18:18] Commit Summary

**Change Type:** Docs

**Scope:** docs (`CLAUDE.md`)

**Summary:**
The project `CLAUDE.md` now matches the code. "An early scaffold" and "a placeholder `main()` in `__init__.py`" became a description of the first slice: `main()` and the `add` and `list` commands live in `cli.py`, features 3 and 5 exist for the project list only, and the other five are named as not built. A line records the exit-code convention.
The command example is `uv run task-tracker list`, with a note that a command is required, because a bare `task-tracker` now exits 2.

**Rationale:**
Review comment 10: the file is read at the start of every session, so a stale "none of the seven features" sends the next session looking for a placeholder that no longer exists. The global Definition of Done asks for documentation to be updated with the change, and `CLAUDE.md` is documentation.
The exit-code line is the one fact a future change to `main` most needs and cannot guess from the code alone.
The five features not built are listed by name so the file stays true until M4 to M9 change it, and the text says which milestones the code covers instead of counting tests or lines, which would go stale on the next commit.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review, step 9
- Issue: #7 (PR #26, review comment 10)

## [2026-11-01 18:17] Commit Summary

**Change Type:** Docs

**Scope:** docs (`SUMMARY.md`)

**Summary:**
Four M3 entries now carry the minute of the commit that contains them: 14:25 became 14:19 (`feat(cli): add the add command`), 14:26 became 14:21 (`add the list command`), 14:27 became 14:22 (`report errors without a traceback`), and 14:28 became 14:24 (`record the M3 decisions`). The fifth, 14:17, was already right. Only the four headings changed.

**Rationale:**
Review comment 9 found that the stamps were written ahead of the commits, by 4 to 6 minutes, and a log of decisions is only a trustworthy record if its times are real. The times come from `git log --date=iso` for the commit that added each entry, so the mapping can be checked.
Not changed: the file is still not strictly newest-first below the M3 block. The `14:30` entry came in with commit `20ad501`, made at 13:46, so the M2 entries around it were stamped later than their commits. They belong to PR #25, which is merged, and restamping them is a separate change to another milestone's record, so they are left as they are.
From here on each entry is stamped with the clock at the time of writing.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review, step 9
- Issue: #7 (PR #26, review comment 9)

## [2026-11-01 18:16] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`, `README.md`, `TODO.md`)

**Summary:**
Recorded what the review of PR #26 changed. The plan gains five checked Given/When/Then items and four "Decided" bullets (plain-string priority choices, text UTF-8 cannot hold, output printed after the `try` with escapes, and the corrected limit).
The `--due` and exit-code bullets in the plan and in `TODO.md` now say that an offset exits 2 and that a closed pipe exits 1 quietly. `README.md` says the same in the usage section.
The known limit is reworded from "can take the same ID" to "a task is lost" in all three files, with a pointer to the follow-up issue #27.

**Rationale:**
The project `CLAUDE.md` says to change the plan, the matching issue, and `README.md` together when a decision changes, and two decisions changed: the exit code for a UTC-offset `--due` (1 to 2) and the wording of the concurrency limit. Review comment 6 pointed out that "can take the same ID" understates it:
20 simultaneous `add` commands stored 17, 16 and 14 tasks in three runs, so tasks are lost. The review offered a lock or an honest note; a portable lock needs a design of its own (`fcntl` is Unix-only, and an `O_EXCL` lockfile goes stale after a crash), so the note is here and the lock is issue #27 with three options and acceptance criteria.
Issue #7 still shows the old checklist and is ticked once CI is green, as before.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review, step 8
- Issue: #7 (PR #26, review comment 6), #27 (the lock)

## [2026-11-01 18:13] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
Every line the commands print now goes through `_printable`. Control characters, the C1 controls, and the line and paragraph separators are shown as escapes, so `add $'a\nb'` lists as one line ending `a\nb` and `$'evil\x1b[31mRED'` lists as `evil\x1b[31mRED` instead of sending the escape sequence to the terminal.
Text that standard output cannot encode is shown as an escape too: with `PYTHONIOENCODING=ascii`, an accented letter prints as its escape (`é` as `\xe9`) and the command exits 0 where `list` used to stop partway with a codec error. The stored name is unchanged.

**Rationale:**
A name is whatever was typed or whatever a shared file carries, and `README.md` expects lists to be shared, so it should not reach the terminal raw (global `CLAUDE.md`: "sanitize all outputs"). The review offered two places for the fix.
Rejecting control characters in `Task` would make a single such name in a shared file turn the whole list unloadable, so the fix is at the output, the one place that has the danger.
Only the categories that break a line or drive the terminal are escaped (`Cc`, `Zl`, `Zp`). `str.isprintable` was rejected as the test because it also flags format characters and non-ASCII spaces, which would damage a zero-width joiner in an emoji sequence or an ideographic space in a name written in another language.
Encoding uses `backslashreplace` against the stream's own encoding, so the same function covers the surrogate-free but unencodable case.
Known limit: a literal backslash is not doubled, so a name that really contains `\n` looks like one that contains a newline.
Eight tests were written first and seen failing, and four deliberate breaks of the code are each caught (no `Zl`, no `Cc`, `replace` in place of `backslashreplace`, and over-escaping with `Zs` and `Cf`). The over-escaping break first survived, so the test for unchanged text was widened to a joiner and a wide space.

**Bugfix Context:**
Review comment 3 on PR #26. Root cause: `_describe` and the `add` message interpolated the name into the line unchanged.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review, step 7
- Issue: #7 (PR #26, review comment 3)

## [2026-11-01 18:11] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
A failure to write the output is no longer reported as a problem with the data. `task-tracker list | head -1` prints one line and nothing on standard error, and exits 1 quietly; it used to print `task-tracker: error: [Errno 32] Broken pipe` plus `Exception ignored while flushing sys.stdout` and exit 120. Any other write failure prints `task-tracker: error:
cannot write the output: <reason>` and exits 1, and for `add` the task is already saved.

**Rationale:**
`add` and `list` printed inside the `try` that exists for load and save, so a closed pipe or a full disk was reported as an `error:` about the data, and `add` reported it after it had stored the task, which invited a retry and a duplicate. The commands now return their lines and `main` hands them to `_show` after the `try`.
`_show` flushes inside its own `try`, because a pipe buffers and a reader that has gone shows up at the flush, and on `BrokenPipeError` it points stdout at devnull, the recipe in the Python `signal` documentation. That recipe exits with 1 as well, so a closed pipe keeps one exit code.
Rejected: treating a closed pipe as success (exit 0), which the `signal` note does not do, and restoring the default `SIGPIPE` action, which the same note advises against because it also kills the program on a broken socket.
Four tests were written first and seen failing, then checked with four deliberate breaks of the code: no devnull redirect, exit 0 on a closed pipe, no `BrokenPipeError` branch, and no flush. The last one first survived, because a long list fails mid-stream and never reaches the flush.
A second test starts the child with a pipe whose reader is already closed, which makes the flush the only place the error can appear, and it now catches that break. A real `list | head -1` over 3000 tasks was also checked by hand.

**Bugfix Context:**
Review comment 2 on PR #26 (output failures and the `add` retry). Root cause: output and data errors shared one `try`, so one `except` could not tell them apart.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review, step 6
- Issue: #7 (PR #26, review comment 2)

## [2026-11-01 18:08] Commit Summary

**Change Type:** Fix

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`, `tests/test_storage.py`)

**Summary:**
`Task` now refuses a name or description that UTF-8 cannot hold, such as a lone surrogate. `task-tracker add $'bad \xff'` prints `task-tracker: error: name must be valid UTF-8 text`, exits 1, and writes nothing. A file that holds such text is a corrupt file: `load` reports `<file>: record N:
name must be valid UTF-8 text`, where `list` used to print the earlier tasks and then stop with a codec error.

**Rationale:**
A byte that is not valid UTF-8 in a command-line argument reaches Python as a lone surrogate (`surrogateescape`), and JSON accepts an escaped one, so such text can come from either side. `save` writes UTF-8, so it could never be stored: the first task with that name was lost at the point of saving, and a file that already held one made every later `add` fail.
Refusing it in `_normalize` closes both ends with one rule, and it keeps the invariant M2 set up: what `save` writes is what `load` accepts, and what `load` rejects `save` refuses.
Rejected: replacing the bad characters with `?` or an escape on input, which would store a different name than the user typed, and handling the codec error in `main`, which would leave a corrupt file loadable.
Seven tests were written first and seen failing. One older test could no longer be built: it saved a task constructed with a lone surrogate and expected a `UnicodeEncodeError`. Its promise, that a refused save leaves the old file and no temporary file, is now one more case of the existing save-refusal test, with the surrogate assigned after construction.

**Bugfix Context:**
Review comment 2 on PR #26 (the part about names that load but cannot be encoded). Root cause: `Task` accepted text that the storage layer could not write.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review, step 5
- Issue: #7 (PR #26, review comment 2)

## [2026-11-01 18:07] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
Every bad `--due` now gives one message and one exit code. `--due 2026-13-45` prints `argument --due/-D: expected YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS in local time, not '2026-13-45'` and exits 2.
A value with a UTC offset (`2026-11-02T10:00:00Z`) gets the same message and exit 2, where it used to parse and then fail later with exit 1 and a message that did not name the flag. The old text named the parser (`invalid fromisoformat value`).

**Rationale:**
A small named converter, `_due`, replaces `type=datetime.fromisoformat`. It raises `argparse.ArgumentTypeError`, which argparse shows verbatim after the flag name, and rejects a timezone-aware result. The check repeats a one-line rule that `Task` already enforces (D6, naive local time).
That is the price of one rule and one exit code for every bad `--due`; the project owner chose it over keeping exit 1 for offsets,
which reverses the decision recorded in the plan and `TODO.md` and is updated in the docs commit that follows.
Not changed: `fromisoformat` still accepts more than `README.md` promises (`20261102`, week dates, fractional seconds that `Task` truncates). A stricter parser would be a second spec to keep in step with the standard library, and accepting a superset harms no one.
The test was written first and seen failing four ways: no format in the message, `fromisoformat` in the message, and both offsets not raising `SystemExit` at all.

**Bugfix Context:**
Review comment 5 on PR #26 (and the UTC-offset item of comment 7). Root cause: argparse names the converter in its default message, and the offset rule lived only in the model, so it surfaced after parsing with a different exit code.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review, step 4
- Issue: #7 (PR #26, review comments 5 and 7)

## [2026-11-01 18:06] Commit Summary

**Change Type:** Fix

**Scope:** tests (`tests/test_cli.py`)

**Summary:**
Two documented behaviors of the command line now have a test: `--due` keeps a time of day (`2026-11-02T10:30:45` is stored as that moment, not as midnight), and a bare `task-tracker` with no command exits 2 and says a command is required. No production code changes.

**Rationale:**
Review comment 7 found that every `--due` test passed a bare date, so a version that kept only the date part passed the whole suite, and that dropping `required=True` on the subparsers would only show up when someone ran the program.
Both tests pass as soon as they are written, because the behavior already exists, so they were checked the other way round: each was run against a deliberate break of the code. Dropping the time from the parsed `--due` fails the first test, and `required=False` fails the second. The source was restored and the full suite is green again (192 tests).
The third item in the comment, a UTC-offset `--due`, is pinned in the next commit with the converter that changes what it does.

**Bugfix Context:**
Review comment 7 on PR #26. These were gaps in the tests and not defects in the program.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review, step 3
- Issue: #7 (PR #26, review comment 7)

## [2026-11-01 18:05] Commit Summary

**Change Type:** Fix

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
A wrong `--priority` now says what is valid: `argument --priority/-p: invalid choice: 'URGENT' (choose from 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW')`. It used to say `invalid Priority value: 'URGENT'` and list nothing. Case is still significant, so `-p high` is rejected with the same message. The exit code stays 2.

**Rationale:**
argparse runs `type=` before it checks `choices`, so with `type=Priority` a wrong value died in the converter and the `invalid choice` message was unreachable. Dropping `type=` and passing the labels as plain strings is the change the review suggested, and `Task` already normalizes a string through `Priority(...)`, so nothing else moves.
The choices are `priority.value` strings, not the enum members, because argparse prints each choice with `repr` and a member would show as `<Priority.CRITICAL: 'CRITICAL'>`.
Rejected: `type=str.upper`, which would accept `-p high`. The spec says users type the enum names, and the PR already records the case-sensitive rule as a risk.
The test was written first and seen failing on the missing names. It checks the error line and not the whole output, because the usage line printed above it already lists the four names and would have let the old message pass.

**Bugfix Context:**
Review comment 4 on PR #26. Root cause: the order argparse applies `type` and `choices` made the `choices` check dead code.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review, step 2
- Issue: #7 (PR #26, review comment 4)

## [2026-11-01 18:03] Commit Summary

**Change Type:** Fix

**Scope:** storage (`src/task_tracker/storage.py`, `src/task_tracker/task.py`, `tests/test_storage.py`, `tests/test_task.py`, `tests/test_cli.py`)

**Summary:**
A corrupt task file no longer ends in a traceback in two cases that escaped the CLI's single `except`. A record with a `cls` key is now reported as an unknown field, and a file nested too deeply for `json.load` is reported as `<file>: nested too deeply to read`. Both are one-line errors with exit code 1, from `list` and from `add`, and the file is left alone.

**Rationale:**
`_from_record` spreads a stored record into `Task.restore(**record)`, so a key named `cls` collided with the classmethod's own first parameter and raised a `TypeError`. Making `cls` positional-only is the smallest fix at the root: the key lands in `record` and the existing unknown-field check rejects it.
`json.load` raises `RecursionError` on a file nested 200,000 deep, which is not a `ValueError`, so `_read_records` maps it to the `ValueError` that names the file, as M2 does for every other bad file.
Rejected: catching `TypeError` and `RecursionError` in `main`. That would hide programming mistakes behind the same message, and the contract that a bad file is always a `ValueError` would stay broken for any other caller of `load`. A fuzz of every field against 13 JSON values found no other exception type that escapes `Task.restore`.
Seven tests were written first and seen failing with the raw `TypeError` and `RecursionError`: two in `test_storage.py`, one in `test_task.py`, and four end-to-end cases in `test_cli.py` (both commands, both shapes).

**Bugfix Context:**
Review comment 1 on PR #26. Root cause: `Task.restore(cls, **record)` shared a namespace between the classmethod's parameter and the stored field names, and `load` shared an exception contract with `json.load` that has one hole. Reproduced with `[{"cls": 1}]` and `[` repeated 200,000 times through `task-tracker list` and `task-tracker add`.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review, step 1
- Issue: #7 (PR #26, review comment 1)

## [2026-11-01 18:02] Commit Summary

**Change Type:** Docs

**Scope:** docs (`TODO.md`)

**Summary:**
Planned the work that answers the eleven inline review comments on PR #26: eleven steps, each with its commit subject, the tests that will pin it, and the risks. Eight comments are fixed, one (#5) is fixed in part, and two (#6, #8) are answered with a reason instead of a code change.

**Rationale:**
The project rule is to plan in `TODO.md` before any code changes, and the review fixes touch the exit-code decision, the error path, and the output, so they need a recorded plan as much as a feature does. Every claim in the review was reproduced in a scratch directory before it was triaged: the two tracebacks, the broken pipe, the control characters, the two argparse messages, and the
untracked `tasks.json`.
Two choices were made with the project owner before writing this: a UTC-offset `--due` now exits 2 in a named converter, and the concurrent-`add` limit gets a follow-up issue instead of a lock in this PR.

**References:**

- `TODO.md`: 2026-11-01 Fix: PR #26 review
- Issue: #7 (PR #26)

## [2026-11-01 14:24] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`, `README.md`)

**Summary:**
Ticked the nine M3 boxes in the plan and added five that record what was built beyond them: the highest-ID-plus-one rule, the ID tie-break, the empty-list message, the shape of a list line, and the two failure cases. Added a "Decided (2026-11-01)" list to M3 and closed the half of Q3 that M3 owned. `README.md` gains a short section on `add` and `list` with the exit codes.

**Rationale:**
The project `CLAUDE.md` says to change the plan, the matching issue, and `README.md` together when a decision changes. The usage section only describes behavior I ran in a scratch directory: the three exit codes, the sort order, and the empty-list message.
Issue #7 still shows the old checklist. It is a change on GitHub, so it waits for the project owner along with the push and the pull request.

**References:**

- `TODO.md`: 2026-11-01 Feature: M3 First slice, add and list
- Issue: #7

## [2026-11-01 14:22] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`add` and `list` no longer end in a traceback when something is wrong with the data or the file. A blank name, a corrupt task file, or a path that cannot be read or written prints `task-tracker: error: <message>` on standard error and returns 1. A bad option value still exits 2 inside argparse.

**Rationale:**
One `except (ValueError, OSError)` in `main`. M2 made every corrupt-file failure a `ValueError` that names the file, and `Task` raises `ValueError` for a bad field, so no custom exception class is needed. `OSError` is the case M2 left for the CLI on purpose: a directory where `tasks.json` should be, or a file that cannot be read.
The risk is that a programming mistake that raises `ValueError` is reported as bad input. It still prints its message and exits nonzero, and the fix would be a custom exception, which waits until the two cases need telling apart.
Four tests, written first and seen failing with the raw exception escaping `main`. Five mutations are each caught: `OSError` not caught, `ValueError` not caught, exit 0 on error, the message on standard output, and no program prefix.

**References:**

- `TODO.md`: 2026-11-01 Feature: M3 First slice, add and list
- Issue: #7

## [2026-11-01 14:21] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`task-tracker list` prints the current tasks (everything but `DONE`) sorted by due date with undated tasks last, then by priority rank from `CRITICAL` down, then by ID. One line per task: ID, status, priority, due date (`-` when there is none), name. With nothing current it prints `No current tasks in <path>`.

**Rationale:**
The sort key is `(due or datetime.max, priority rank, id)`. `datetime.max` stands in for a missing due date, which sorts undated tasks last without a separate flag. A stored date always has whole seconds, so it can never equal `max`. Rejected: a leading `due is None` item, which the tests showed was redundant.
The rank is the enum's definition order, not the string value, which sorts `MEDIUM` after `LOW` (Review Focus 1). The ID settles ties, and a test stores the pair in the opposite order to prove it is the ID and not the file order.
The empty message names the file so a second list started from a subdirectory explains itself (D2). `start` and `stop` are not shown (Q3).
Eight tests, written first and seen failing on `invalid choice: 'list'`. Seven mutations are each caught: rank by the raw string, no ID tie-break, including `DONE` tasks, undated first, a different empty message, reversed order, and no due column. Ruff 0.16 flags `datetime.max` (DTZ901) where CI's 0.15.17 does not, so the line carries a `noqa` with the D6 reason, as `task.py` does for
its sentinel.

**References:**

- `TODO.md`: 2026-11-01 Feature: M3 First slice, add and list
- Issue: #7

## [2026-11-01 14:19] Commit Summary

**Change Type:** Feature

**Scope:** cli (`src/task_tracker/cli.py`, `tests/test_cli.py`)

**Summary:**
`task-tracker add NAME [--priority/-p P] [--due/-D DATETIME]` now stores a task in `./tasks.json` and prints `Added task <id>: <name>`. The ID is the highest stored ID plus one.
`main(argv)` moved from `__init__.py` into the new `cli.py` and returns the exit code; `__init__.py` reexports it, so the `task_tracker:main` entry point is unchanged.
`list` and error handling follow in the next commits.

**Rationale:**
argparse subcommands (D3) with `set_defaults(run=...)`, the pattern in the Python documentation, so a new command is one parser plus one function. A bad priority and an unparsable `--due` are left to argparse, which exits 2 as the plan asks; `--due` uses `datetime.fromisoformat` and `Task` does the rest of the normalizing (D6), so the rules are not written twice.
The ID rule lives in `_add` (D5 says the command computes it).
Five tests, written first and seen failing on `main() takes 0 positional arguments`. Mutation checks: `len(tasks) + 1` for the ID, renamed short flags, ignored priority, ignored exit code, and no output are each caught.
One test was too weak. Comparing the long and the short form of the same command passes when both runs drop `--due`, so ignoring `--due` survived until the test also asserted the stored due date. An early mutation run also read a stale `.pyc` (same size, same second), so the runs were repeated with bytecode caching off.

**References:**

- `TODO.md`: 2026-11-01 Feature: M3 First slice, add and list
- Issue: #7

## [2026-11-01 14:17] Commit Summary

**Change Type:** Docs

**Scope:** planning (`TODO.md`)

**Summary:**
Added the M3 entry to `TODO.md`: objective, a five-step approach, the tests beyond the plan's nine, and the decisions the plan left to the implementer. Those are the two exit codes, a single `except` in `main`, how `--due` is parsed, priority rank from the enum's definition order, what `add` and `list` leave out (Q3 and `description`), the shape of a list line, and where the ID and sort
rules live.

**Rationale:**
The global rules say the plan is written before any code. The M3 "Think about" list asks seven questions, and this records an answer to each so the tests that follow have something to be wrong against. I did not stop to ask first: every answer is cheap to change in M4 to M8 and none touches stored data.
Pushing and the pull request are left to the project owner, as the entry says.

**References:**

- `TODO.md`: 2026-11-01 Feature: M3 First slice, add and list
- Issue: #7

## [2026-11-01 14:30] Commit Summary

**Change Type:** Fix

**Scope:** tests (`tests/test_storage.py`)

**Summary:**
Two tests each carried the same ten-line `os.replace` spy. It is now one fixture, `replacements`, that records every call as (source, destination) and still performs it. No product code changed, and the number of tests is the same (165).

**Rationale:**
The `Lint` job on PR #25 failed after the review fixes were pushed. Only one linter failed: JSCPD, the duplicate-code detector in super-linter, with threshold 0, reported the duplicated spy (`tests/test_storage.py` lines 318 to 327 and 474 to 483). I introduced the copy in the symlink commit by pasting the spy from the earlier temporary-file test.
My local mirror of the CI linters covered ruff, black, isort, flake8, pylint, mypy, markdownlint, textlint, and Prettier, but not JSCPD, so this was invisible until CI ran. `jscpd` 5.0.10 with super-linter's own config is now part of the local checks. Run against the pushed version it reports exactly what CI did (1 clone, 9 duplicated lines, 71 tokens), and against this change it reports 0 clones.
One consequence of sharing the fixture: it patches `os.replace` before the test body runs, so the setup `save` in the symlink test is recorded too. That test clears the list before the call it checks.
Tests: 165 pass before and after; the spy tests were run in both shapes.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load
- Issue: #6
- Pull request: #25, failed `Lint` check after the review fixes

## [2026-11-01 14:20] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`, `docs/implementation-plan.md`, `TODO.md`)

**Summary:**
Brought the plan, the `TODO.md` entry, and `README.md` in step with the review of PR #25. The plan gains three boxes (a refused save, stored dates not compared with the clock, the saved file's format) and four decisions.
`TODO.md` drops the rule that stored `created` and `updated` are not later than now, and records the new ones. `README.md` documents the hidden `.tasks.json.*.tmp` file that a killed save can leave and the `.gitignore` pattern for it.

**Rationale:**
The project `CLAUDE.md` says to keep the plan, the matching issue, and `README.md` together when a decision changes. The earlier docs still listed a rule that the code no longer enforces, which would send the next reader back to the wrong behavior.
Review of PR #25, thread 11: a process killed between creating the temporary file and the replace leaves a hidden file beside the list, which `git add .` would commit when the list lives in a repository.
I took the reviewer's minimum option, documenting the pattern. The other option, deleting stale temporary files at the start of `save`, could remove another process's file in the middle of its save, and adds work to every save for a window of milliseconds.
Issue #6 is regenerated from the plan separately, because it is a change on GitHub.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load
- Issue: #6
- Pull request: #25, review thread 11

## [2026-11-01 14:12] Commit Summary

**Change Type:** Fix

**Scope:** tests (`tests/test_storage.py`)

**Summary:**
The test that a directory in place of the file is not reported as a corrupt file no longer matches the operating system's error text. It asserts an `OSError` and that the error is not a `ValueError`.

**Rationale:**
Review of PR #25, thread 10. `open()` on a directory raises `IsADirectoryError: ... Is a directory` on macOS and Linux and `PermissionError: ... Permission denied` on Windows, so `match="directory"` failed there although `load` behaved correctly. I confirmed it by simulating the Windows wording: the old assertion failed on the text alone, and the new one passed.
The `ValueError` check is the part of the old test that mattered: `pytest.raises(OSError)` alone would already fail for a `ValueError`, but the explicit assertion states the intent, that a disk problem is not reported as a corrupt file. A targeted mutation check (an `OSError` reported as corrupt, an `OSError` treated as "no file") fails the test, and the file was verified identical afterwards.
No product code changed.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load
- Issue: #6
- Pull request: #25, review thread 10

## [2026-11-01 14:05] Commit Summary

**Change Type:** Fix

**Scope:** storage (`src/task_tracker/storage.py`, `tests/test_storage.py`)

**Summary:**
`save` now follows a symbolic link and replaces the file it points to, so a list kept in a synced folder or a dotfiles repository stays linked. It also copies the mode of the file it replaces onto the new one. A file that did not exist is still created readable and writable by its owner only.

**Rationale:**
Review of PR #25, thread 5. `os.replace` on a symlink replaces the link itself: after a save the link was a regular file and the real file kept stale content (reproduced). A 0644 file became 0600 because `tempfile.mkstemp` creates owner-only files, so a list someone shared quietly became private.
The fix resolves the path after validation, so errors still name the path the caller gave, and builds the temporary file beside the real file, because `os.replace` is atomic only within one filesystem and a link can point to another one. The mode comes from `shutil.copymode`; for a file that does not exist yet the copy is skipped.
Not done: the review also notes that an atomic save needs write permission on the directory, where a plain write needs it only on the file. That cost comes with replacing by rename and cannot be removed without giving up atomicity, so it is documented in the plan instead.
Test-first: the symlink test and the mode test failed (the link became a regular file, 0644 became 0600); the owner-only test for a new file already passed and now pins the behavior. The mutation check found two gaps in my first tests, a temporary file built beside the link instead of the real file and directories created beside the link, and two more tests close them.
Mutation check: seven breaks (link not followed, mode not kept, a new file treated as an error, the link replaced, the temporary file or the directories beside the link, the mode copied from the wrong file) each fail a test. The file was verified identical afterwards. The mode tests skip on Windows, which has no owner, group, and other bits.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load
- Issue: #6
- Pull request: #25, review thread 5

## [2026-11-01 13:58] Commit Summary

**Change Type:** Fix

**Scope:** storage (`src/task_tracker/storage.py`, `tests/test_storage.py`)

**Summary:**
`save` now writes non-ASCII text as text (`"Café ☕"`, not `"Café ☕"`) and every date in whole seconds (`2026-11-01T09:00:00`), whatever was assigned to a field after the task was built.
Text that cannot be written as UTF-8 (a lone surrogate) now fails the save with `UnicodeEncodeError`, leaves the previous file as it was, and leaves no temporary file.

**Rationale:**
Review of PR #25, threads 4 and 6. The file is meant to be read and edited by a person (D1) and is opened as UTF-8, but `json.dump` defaults to `ensure_ascii=True`, so the encoding never mattered and a name in any other script was unreadable.
The `README.md` promises every date as `YYYY-MM-DDTHH:MM:SS`, but the model drops microseconds only when it builds or restores a task, so `task.due = datetime.now()` (likely in M5's `update`) wrote `…:00.123456`, and `load` then truncated it: the round trip did not hold.
`timespec="seconds"` in the writer closes the file-format half. The in-memory task still holds the microseconds until M5's `update` normalizes what it assigns, which is the known limit already recorded for M5; the loaded copy equals what was saved.
Side effect worth knowing: a command-line argument that is not valid UTF-8 reaches Python as a lone surrogate. Before this change it was written as an escape. Now the write fails (`UnicodeEncodeError` is a `ValueError`, so M3's single catch handles it) and nothing on disk changes. A test pins this.
Test-first: three tests failed (escapes in the file, microseconds in the file, nothing raised for the surrogate), then all 160 passed. Mutation check: five breaks (escapes back on, microseconds kept, minutes only, microseconds padded, no conversion) each fail a test; a sixth was skipped because its pattern matched twice and duplicated the first. The file was verified identical afterwards.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load
- Issue: #6
- Pull request: #25, review threads 4 and 6

## [2026-11-01 13:50] Commit Summary

**Change Type:** Fix

**Scope:** storage (`src/task_tracker/storage.py`, `tests/test_storage.py`)

**Summary:**
`save` now refuses a list of tasks that `load` would reject, with the same `ValueError` naming the file and the record (for example `record 3: duplicate id 1`), before it creates a directory or a temporary file. The previous file is left as it was.
`load` and `save` share one helper, `_restore_all`, so both apply the same rules from one place.

**Rationale:**
Review of PR #25, thread 3. `save([Task(1, "a"), Task(1, "b")], path)` succeeded and the next `load` raised, and the same happened after `task.name = "   "` (the dataclass is mutable, and M5's `update` will assign to fields).
Because `save` replaces the previous good file, the user lost their last valid state and had to repair JSON by hand. The atomic replace protects against a crash partway through a write, but not against writing something unreadable.
The check runs each record through the loader's own path (`_from_record`, which is `Task.restore`), so the rules cannot drift apart, and it needs no clock because the stored-date check was removed in the previous commits. A task the constructor accepts always passes.
Alternative rejected: checking only for duplicate IDs in `save` and leaving per-task rules to M5's `update`. That would cover the case in this review, but not the next bug that assigns a bad value; the extra cost is one pass over the records.
Test-first: three tests failed with `DID NOT RAISE`, then all 157 passed. Mutation check: eight breaks (validation skipped, run after the directory is created, duplicates not detected or never remembered, position or filename wrong, `load` bypassing the helper, a record dropped on write) each fail a test, and the file was verified identical afterwards.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load
- Issue: #6
- Pull request: #25, review thread 3

## [2026-11-01 13:42] Commit Summary

**Change Type:** Refactor

**Scope:** task, storage (`src/task_tracker/task.py`, `src/task_tracker/storage.py`, tests)

**Summary:**
`Task.restore` now takes the stored record as keyword arguments (`restore(**record)`) and reads the field list from the dataclass, so the 11-parameter copy of it is gone. It raises `ValueError` for a missing field and for an unknown one, and `storage._from_record` defers to it, so `_FIELD_NAMES` is gone too. Behavior is unchanged except that the two errors are now raised by the model.
The remaining pylint suppressions now have their reason beside them.

**Rationale:**
Review of PR #25, threads 8 and 9. Adding a `Task` field needed three edits (the dataclass, the `restore` signature, and `_FIELD_NAMES`); it now needs one. The old shape also let a forgotten parameter surface as `TypeError: unexpected keyword`, which the loader does not catch.
Cost accepted: `restore` no longer documents its fields in its signature, and pyright cannot check a misspelled keyword at a call site. Every caller already passes a dictionary, and the dataclass is the one list.
The two `# pylint: disable=protected-access` lines call `_normalize` and `_validate` from a classmethod of the same class. The reason sits in the comment directly above them, the way `DTZ001` is explained in `task.py`. The `redefined-builtin` and `too-many-arguments` suppressions disappeared with the old signature. One new `disable-next` in a test carries its reason on the line above it.
Test-first: three tests failed with the raw `TypeError`s, then all 143 passed. The first mutation check found a real gap: a record without `description` would have been filled in with a default and no test noticed, because the test only dropped `stop` and `due`. A test now drops each of the eleven fields in turn.
Mutation check: eight breaks (each check dropped, an unknown field ignored, a field never assigned, `_normalize` or `_validate` skipped, one dataclass field ignored, a default filled in for a missing field) each fail a test (154 tests), and the file was verified identical afterwards.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load
- Issue: #6
- Pull request: #25, review threads 8 and 9

## [2026-11-01 13:35] Commit Summary

**Change Type:** Fix

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`)

**Summary:**
`Task.restore` no longer compares `created`, `updated`, or `date_completed` with the clock. A stored task is checked for order only: `updated` not before `created`, and the timeline `created <= start <= stop <= date completed`. A new task is still held to the clock for its date completed: one in the future raises `ValueError` at construction, as in M1.

**Rationale:**
Review of PR #25, thread 2, a design call confirmed by the project owner. Times are naive local time (D6). A task saved at 01:30 on the night daylight saving ends could not be loaded when the clock read 01:01: `load` raised `created must not be in the future`.
A changed time zone or a fixed clock does the same for hours, and every command that loads first is then locked out of all tasks, with an error that blames a file that was valid when written.
M1 applied the future check once, at creation, and that is where it stays.
Trade-off accepted: a hand-edited far-future date now loads without complaint. Alternatives rejected: a 24-hour margin (an arbitrary constant that a long clock skew still defeats) and keeping the check (the lockout).
This reverses a rule I added in this pull request and listed as open to veto: `created` and `updated` not later than now. `_validate` no longer takes the clock, and the constructor's check moved into `__post_init__`, where the one clock reading lives.
Three "rejects a future date" restore tests became two "accepts a later stamp" tests. The restore tests no longer pin the clock, because restore no longer reads it.
Test-first: the two new tests failed, then all 142 passed. Mutation check: eight breaks (restore comparing each of `created`, `updated`, and `date_completed` with the clock again, the constructor check dropped or made exclusive, and the three other ordering rules dropped) each fail a test. The file was verified identical afterwards.
Tooling note: my mutation script restored the original within the same second as a same-length mutant, so Python could run a cached `.pyc` of the mutant (it briefly made valid IDs fail). It now clears the cache before every run, and I re-ran all five earlier mutation sets with it: the results are unchanged (38 of 39 caught, the one survivor being the equivalent mutant already reported).

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load
- Issue: #6
- Pull request: #25, review thread 2

## [2026-11-01 13:32] Commit Summary

**Change Type:** Fix

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`, `tests/test_storage.py`)

**Summary:**
A `null` in `created`, `updated`, `start`, or `stop` now raises `ValueError: <field> must be a date or ISO 8601 text`, and an `id` below 1 raises `ValueError: id must be 1 or more`. Only `due` and `date_completed` may be empty.

**Rationale:**
Review of PR #25, threads 1 and 7. A hand-edited `tasks.json` with `"created": null` made `load` fail with a raw `TypeError` from a comparison, not the `ValueError` naming the file and record, and M3's CLI catches only `ValueError`. `Task(start=None)` did the same. An `id` of 0 or -5 loaded without complaint, although IDs are "highest existing ID + 1" (D5) and the first is 1.
No upper bound on `id` was added: Python integers are unbounded, `highest + 1` works for any size, and the JSON parser already raises a `ValueError` for an integer over 4300 digits.
My earlier mutation check never dropped the `None` handling, so it could not have found the first gap; the new one drops each field from the allowed-empty list in turn.
Test-first: 16 new tests failed (10 raw `TypeError`s, 6 `DID NOT RAISE`), then all 143 passed. Mutation check: ten breaks (each of the four stamps allowed to be null, `due` and `date_completed` no longer allowed, the ID bound dropped, off-by-one in each direction) each fail a test. The file was verified identical afterwards.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load
- Issue: #6
- Pull request: #25, review threads 1 and 7

## [2026-11-01 13:48] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`, `CLAUDE.md`)

**Summary:**
Ticked the seven M2 boxes in the plan and added three that record what was built beyond them: the rules a stored record must meet, the handling of a file that is empty, binary, or not a list, and the failure cases for the atomic save. Added a "Decided" list for M2 and noted that audit findings G2 and G3 are addressed. The project `CLAUDE.md` "Project state" now names `Task.restore` and
`storage.py`.

**Rationale:**
The project `CLAUDE.md` says to keep the plan, the matching issue, and `README.md` in step. `README.md` needs no change: it already names JSON and the file locations, and M2 changed neither. Issue #6 is regenerated from the plan separately, because it is a change on GitHub.
The plan now says why the fails-partway test writes `[{` into the open file before raising, so the next reader does not "simplify" it into the version that passes against a plain overwrite (G2).

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load, step 6
- Issue: #6

## [2026-11-01 13:31] Commit Summary

**Change Type:** Feature

**Scope:** storage (`src/task_tracker/storage.py`, `tests/test_storage.py`)

**Summary:**
`save` is now atomic. It writes the new content to a temporary file in the same directory as the target and moves it over the target with `os.replace`. A failure at any point leaves the previous file exactly as it was, and the temporary file is removed.

**Rationale:**
A plain overwrite truncates the file first, so a crash or a full disk partway through destroys every task, and `save` rewrites the whole file on every change (D1).
The temporary file sits next to the target because `os.replace` is atomic only within one filesystem and may fail across two. `tempfile.mkstemp` creates it readable and writable only by its owner, so the saved file takes that mode.
Audit finding G2 was a test that passes against a non-atomic save. The cause is a test that makes serialization fail before any byte is written. Here the fake serializer writes `[{` into the open file and then raises.
The test was run against the plain write from the previous commit first: it failed because the old contents had been replaced with `[{`, and a first failed save left a stray `tasks.json`. A second test makes `os.replace` raise, and a third checks that the temporary file is built beside the target.
A `ponytail:` comment marks the one corner cut: no `flush` and `fsync` before the replace, so a power cut right after a save can still leave the old or an empty file. The upgrade path is in the comment.
Test-first: four of five new tests failed against the plain write, then all 127 passed. Mutation check: eight breaks (temporary file in the system temp directory, never removed, `unlink` insisting it exists, `rename` instead of `os.replace`, writing straight to the target, no `mkdir`, no trailing newline, the replace skipped) each fail a test, and the file was verified identical afterwards.
Coverage of `storage.py` is 100%, and `ruff`, `pyright`, and the CI-version Python linters are clean.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load, step 5
- Issue: #6

## [2026-11-01 13:12] Commit Summary

**Change Type:** Feature

**Scope:** storage (`src/task_tracker/storage.py`, `tests/test_storage.py`)

**Summary:**
`load` now rejects a corrupt file with a `ValueError` that names the file and, for a bad task, its position, such as `tasks.json: record 2: name must not be blank`.
It rejects content that is not JSON (an empty file and binary garbage included), JSON that is not a list, a record that is not an object, a missing field, an unknown field, any value `Task.restore` refuses, and two records with the same `id`. The file is never touched.

**Rationale:**
A hand-edited `tasks.json` is the realistic source of bad data, and the next `add` would build its ID from it. Every rule is enforced, not only the one the plan names (`not json`), because each describes an impossible file.
Unknown fields are rejected, not ignored: `save` rewrites the whole file, so ignoring a field would silently delete it on the next save.
One error type: `JSONDecodeError`, `UnicodeDecodeError`, and the `ValueError` from `Task` are all `ValueError`s, so M3's CLI catches one type for a corrupt file and for `add ""`. A custom exception class waits until M3 needs to tell them apart. A failure to read the file (a directory in its place, no permission) stays an `OSError`, because the content is not at fault.
A missing file stays `[]`. A missing directory does too, because `load` never creates anything.
Test-first: 16 new tests failed (the messages had no filename or position, and a non-list or non-object file was not caught), then all 122 passed.
Mutation check: ten breaks each fail a test (each rule dropped, the position starting at 0, the filename left out, an `OSError` reported as corrupt or as "no file"). One mutant survived and is equivalent: ignoring unknown fields at the final call changes nothing, because the earlier check already raises. The file was verified identical afterwards.
Coverage of `storage.py` is 100%, and `ruff`, `pyright`, and the CI-version Python linters are clean.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load, step 4
- Issue: #6

## [2026-11-01 12:58] Commit Summary

**Change Type:** Feature

**Scope:** storage (`src/task_tracker/storage.py`, `tests/test_storage.py`)

**Summary:**
Added `load(path)` and `save(tasks, path)`. `save` writes a JSON list of plain records and creates the directories above the file. `load` rebuilds each task with `Task.restore`, and a file that does not exist is an empty list: nothing is created, not even the directory.
The file holds one object per task with all eleven fields. Dates are ISO 8601 text (D6), the enums are their labels, and a missing value is `null`.

**Rationale:**
This is the round trip M3 builds on. The conversion between a task and plain data is two private functions in `storage.py`, as decided in `TODO.md`. The field names come from `dataclasses.fields(Task)`, so a new field cannot be forgotten.
`save` is a plain write for now. The next commits make `load` strict (step 4) and `save` atomic (step 5), each test-first. The plain version is deliberate: the fails-partway test must be seen failing against it before the atomic version exists, or it proves nothing (audit finding G2).
`load` opens the file and catches `FileNotFoundError` instead of checking `exists()` first, so there is no gap between the check and the open.
The round-trip test builds its second task (`DONE`, completed 2026-10-15) with `Task.restore`, because the constructor cannot build a task done in the past.
Test-first: collection failed (no module), then all 105 tests passed. Mutation check: six breaks (no `mkdir`, `mkdir` without `parents`, no trailing newline, a missing file no longer giving `[]`, dates not converted, a field dropped) each fail a test, and the file was verified identical afterwards. Coverage of `storage.py` is 100%, and `ruff`, `pyright`, and the CI-version Python linters
are clean.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load, step 3
- Issue: #6

## [2026-11-01 12:41] Commit Summary

**Change Type:** Feature

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`)

**Summary:**
Added `Task.restore(...)`, the one way to rebuild a task that already existed. It keeps the stored `created` and `updated`, runs the same rules as the constructor, and fills nothing in.
The model also gained rules that a stored record needs and the constructor now shares: `updated` is not before `created`, neither is later than now, a `DONE` task has a date completed, `id` is an `int` and not a `bool`, and `description` is a string.
`restore` rejects a `DONE` record without a date completed; the constructor still fills in "now".

**Rationale:**
M1 closed the constructor to `created` and `updated`, so the M2 loader needs a deliberate door. `restore` builds the object without calling `__init__`, assigns the stored fields, then runs `_normalize` and `_validate`, the same two steps the constructor uses. That keeps one rule set.
Alternatives rejected: hidden `_created` and `_updated` init parameters (a back door for a false history), and a second copy of the rules inside `restore` (they drift apart when M5 changes one).
The `id` and `description` checks close two gaps from M1 that a hand-edited `tasks.json` could reach: `"id": "1"` or `"id": true` would load and then break `highest + 1`, and `"description": null` would load as `None`. They raise `ValueError`, like the other fields, so the loader catches one type.
Because the checks sit in the shared step, `Task(id="1", ...)` now fails too; that is intended (D5: `id` is a required `int`).
Test-first: 35 new tests failed (28 because `restore` did not exist, 7 `DID NOT RAISE`), then all 98 passed.
Mutation check: 14 breaks each fail a test (each new rule dropped, `restore` skipping `_normalize` or `_validate`, stored stamps replaced by the clock, a boundary made exclusive), and the file was verified identical to the green version afterwards.
Coverage of `task.py` is 100%. `ruff`, `pyright`, and the CI-version Python linters are clean.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load, step 2
- Issue: #6

## [2026-11-01 12:24] Commit Summary

**Change Type:** Refactor

**Scope:** task (`src/task_tracker/task.py`)

**Summary:**
Split `Task.__post_init__` into four steps: stamp `created` and `updated`, `_normalize`, `_fill_in_defaults`, and `_validate`. Behavior is unchanged.

**Rationale:**
`Task.restore` (next commit) must run the same rules as the constructor, but with stored `created` and `updated` instead of the clock. Before this change the rules were interleaved with the defaults: `_settle_date_completed` both filled in a missing date and checked it. Now filling in is separate from checking, so `restore` can skip the defaults (a stored record is complete) and still
run every check.
Proof of no change: the 63 existing tests pass unmodified, and `ruff`, `pyright`, and the CI-version Python linters (pylint, isort, black, flake8, mypy) are clean.

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load, step 1
- Issue: #6

## [2026-11-01 12:20] Commit Summary

**Change Type:** Docs

**Scope:** planning (`TODO.md`)

**Summary:**
Added the plan for M2 save and load: seven commits in order, the tests beyond the plan's seven boxes, and the risks. It records two decisions made today. `Task.restore` shares one validation with the constructor, and the task-to-data conversion lives in `storage.py`.

**Rationale:**
The project rules ask for a `TODO.md` entry before any code.
The entry adds rules for a stored record that the plan does not state: `updated` not before `created`, neither later than now, a `DONE` record has a date completed, every field present and none unknown, `id` an `int` and not a `bool`, and unique IDs. Unknown fields are rejected because `save` rewrites the whole file, so ignoring them would delete them on the next save.
Alternatives rejected: hidden `_created` and `_updated` init parameters (a back door for a false history), a second copy of the rules inside `restore` (they drift apart), and `to_record` and `from_record` methods on `Task` (the model would know its storage format).

**References:**

- `TODO.md`: 2026-11-01 Feature: M2 Save and load
- Issue: #6

## [2026-10-31 14:51] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`, `docs/implementation-plan.md`)

**Summary:**
Recorded the full timeline where the spec lives. `README.md` now gives `start` and `stop` their complete limits. The plan replaces the two-rule boxes with one that lists every broken link, one that states a new task can only be done when it is created, and a corrected done-task box. M2's `restore` box now also covers a stored timeline out of order and the first place a past date
completed can be tested.

**Rationale:**
The project `CLAUDE.md` says to keep the plan, the matching issue, and `README.md` in step. Issues #5 and #6 are regenerated from the plan after this commit.
One plan box said a date completed in the past "is kept", which stopped being true for a new task once the timeline became enforced, so it is corrected here rather than left to contradict the code.

**References:**

- `TODO.md`: 2026-10-31 Feature: system-stamped created and updated, and a consistent timeline, step 4
- Issues: #5, #6
- Pull request: #23

## [2026-10-31 14:50] Commit Summary

**Change Type:** Feature

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`)

**Summary:**
A task's timeline is now fully enforced: `created <= start <= stop <= date completed`, where the last link applies when the task has a date completed. Each broken link raises a `ValueError` with its own message. The default `stop` is the later of now and `start`.

**Rationale:**
Decision from the project owner on 2026-10-31, and the owner's remark that these rules should have been a given. The earlier "exactly the two stated rules" option left `stop` before `start` and a date completed before `created` possible, which are impossible histories. The model now checks every link, including the one that follows from the others.
That way a date completed before `created` gets its own clear message and not a confusing complaint about `start`.
Consequence the owner was told about: `created` is always the moment of creation, so a new task can only be done at that moment. A past date completed is rejected at construction. It belongs to a task that already existed, so those cases move to `Task.restore()` in M2 and `update` in M5.
The done-task default for `stop` added earlier the same day could then never differ from "now", so it was removed as dead code. The default is now the later of now and `start`, which keeps a planned future `start` valid.
Test-first: five tests failed (four `DID NOT RAISE`, one default), then all 63 passed. Four earlier tests could no longer be built through the constructor and were rewritten as rejections or removed, and the "this very moment" test now uses the controlled clock, because a real clock could cross a second boundary between two reads and make it flaky.
Mutation check: eleven breaks fail a test, covering each of the five links being dropped, the default ignoring a future start, and each of the five boundaries being made exclusive. The file was verified identical to the green version afterwards.

**References:**

- `TODO.md`: 2026-10-31 Feature: system-stamped created and updated, and a consistent timeline, step 4
- Issues: #5, #6
- Pull request: #23

## [2026-10-31 14:48] Commit Summary

**Change Type:** Docs

**Scope:** planning (`TODO.md`)

**Summary:**
Amended the timeline entry in `TODO.md` for the owner's follow-up of 2026-10-31: the full timeline, `created <= start <= stop <= date completed`.

**Rationale:**
The project rules require the plan before any code. The owner chose "exactly your two rules" earlier and now asks for the full timeline, which was the other option offered. The entry records the cost that option carried: a new task can only be done at the moment it is created.
So a past date completed is unreachable through the constructor, and its tests move to `Task.restore()` in M2 and `update` in M5.
It also removes a default added earlier the same day. A done task's `stop` defaulting to its date completed can no longer differ from "now", so it would be dead code. The default becomes the later of now and `start`, so a planned future `start` does not collide with it.

**References:**

- `TODO.md`: 2026-10-31 Feature: system-stamped created and updated, and a consistent timeline, step 4
- Issues: #5, #6
- Pull request: #23

## [2026-10-31 14:42] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`, `docs/implementation-plan.md`, `TODO.md`)

**Summary:**
Recorded the owner's timestamp decisions of 2026-10-31 where the spec lives. `README.md` says `created` and `updated` are set by the tool and never given by the user, that `start` is never before `created`, and that `stop` is never after the date completed. The plan replaces the old shared-reading box with four, updates the defaults line, and gives M2 a new first box for `Task.restore()`.

**Rationale:**
The project `CLAUDE.md` says to keep the plan, the matching issue, and `README.md` in step. Issues #5 and #6 are updated from the plan after this commit.
The M2 box matters most. Because the constructor no longer accepts `created` or `updated`, the M2 round trip cannot pass without a deliberate restore path, so the plan now says so before M2 starts, instead of leaving its implementer to find a wall.
The shared-reading box now explains why a controlled clock is needed: whole-second timestamps make two real clock reads agree almost always, so a real-clock test cannot tell one reading from two.
The two rules not enforced are written down in the plan so they are a recorded choice and not an omission: `stop` before `start`, and a date completed before `created`.

**References:**

- `TODO.md`: 2026-10-31 Feature: system-stamped created and updated, and a consistent timeline, step 3
- Issues: #5, #6
- Pull request: #23

## [2026-10-31 14:41] Commit Summary

**Change Type:** Feature

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`)

**Summary:**
A task's `start` can no longer be before its `created`, and its `stop` can no longer be after its date completed. Both raise `ValueError` naming the field. A done task's default `stop` is its date completed.

**Rationale:**
Decision from the project owner on 2026-10-31: start is never before created, and stop is never after the done date. Only those two rules were enforced, as chosen from two options. `stop` before `start` and a date completed before `created` stay allowed, and are recorded as such in `TODO.md`.
The default for `stop` matters: with a default of "now", a done task given a past date completed would have a `stop` after that date and be rejected by the new rule. So a done task stops when it was done. For a task that is not done, `stop` still defaults to now and has no upper limit.
Both boundaries are inclusive: a `start` equal to `created` and a `stop` equal to the date completed are accepted, which is also what the defaults produce.
Test-first: three tests failed (two `DID NOT RAISE`, and a default `stop` of now), then all 59 passed. Three guards pass before and after on purpose: a later `start`, a `stop` equal to the date completed, and an open task's unlimited `stop`.
Mutation check: six breaks each fail a test, including both off-by-one comparisons and a limit wrongly applied to open tasks, and the file was verified identical to the green version afterwards.

**References:**

- `TODO.md`: 2026-10-31 Feature: system-stamped created and updated, and a consistent timeline, step 2
- Issues: #5
- Pull request: #23

## [2026-10-31 14:40] Commit Summary

**Change Type:** Feature

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`)

**Summary:**
`created` and `updated` are no longer constructor arguments. The model stamps both with the one clock reading it takes when the task is built. A small private `_now()` function supplies that reading, so tests can control the clock.

**Rationale:**
Decision from the project owner on 2026-10-31, chosen from three options: `created` and `updated` are the moment of creation or update and are never set by the user. Because the constructor no longer accepts them, a caller cannot pass a false history.
The M2 loader will restore stored values through a deliberate `Task.restore()`, which the plan now assigns to M2. M5's `update` stamps `updated` through the model.
Test-first: the new test for passing `created` or `updated` failed with `DID NOT RAISE TypeError`, then all 53 tests passed.
A mutation check found a hole that I introduced earlier. The survivor "updated read from a second clock call" passed every test. Since the normalization commit truncates timestamps to whole seconds, two consecutive clock reads almost always land in the same second, so the loop-based "shared reading" tests could only fail at a second boundary. They had been weak since then.
Fixed with a seam, not by repeating more: `_now()` is a named production function, and the tests replace it with a clock that hands out a new second on every call. The two loop tests became deterministic, and one asserts that the next reading is still unused, so the task took exactly one. All six clock and argument mutants now fail a test.
This partly answers the reviewer's request to control the clock in the tests, which I had declined on 2026-10-31. A named seam avoids the objection I gave, that patching `datetime` ties the tests to the import style.

**References:**

- `TODO.md`: 2026-10-31 Feature: system-stamped created and updated, and a consistent timeline, step 1
- Issues: #5
- Pull request: #23

## [2026-10-31 14:34] Commit Summary

**Change Type:** Docs

**Scope:** planning (`TODO.md`)

**Summary:**
Added the `TODO.md` entry for the project owner's decisions of 2026-10-31 on timestamps: the model stamps `created` and `updated`, `start` is never before `created`, and `stop` is never after the date completed.

**Rationale:**
The project rules require the plan before any code. Two choices were put to the owner with pros and cons.
First, how to keep `created` and `updated` out of the user's hands: the model stamps them, with a deliberate `Task.restore()` for storage, over a convention that the CLI never exposes them, or an automatic bump on every change.
Second, how strict the timeline should be: exactly the two stated rules, over also requiring `stop` not before `start`.
The entry records what the choice costs: the M2 round trip needs `Task.restore()`, and `stop` before `start` and a date completed before `created` stay allowed.

**References:**

- `TODO.md`: 2026-10-31 Feature: system-stamped created and updated, and a consistent timeline
- Issues: #5, #6
- Pull request: #23

## [2026-10-31 14:25] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`, `docs/implementation-plan.md`, `TODO.md`)

**Summary:**
Recorded the project owner's decisions of 2026-10-31 where the spec lives.
`README.md` now says a done task defaults its date completed to the moment it was marked done and cannot be given a future date, and that every datetime is stored and shown as `YYYY-MM-DDTHH:MM:SS`.
The plan amends Q4 and D6 to match, replaces the open `DONE` box with three ticked ones, and `TODO.md` no longer lists the question as open.

**Rationale:**
The project `CLAUDE.md` says to keep the plan, the matching issue, and `README.md` in step, and issue #5 is regenerated from the plan after this commit.
The amendments are marked with their date and source so the original 2026-10-23 decisions stay readable beside them. Q4 and D6 are amended in place and not given new numbers, because they are the same questions with a fuller answer.
The M2 loader and the M3 `list` command are told which call to use for the canonical form, `isoformat()`, so neither invents a second format.

**References:**

- `TODO.md`: 2026-10-31 Feature: DONE date and one date form, step 3
- Issues: #5 (regenerated from the plan after this commit)
- Pull request: #23

## [2026-10-31 14:24] Commit Summary

**Change Type:** Feature

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`)

**Summary:**
A `DONE` task now always has a date completed. If none is given it defaults to the same clock reading as the task's other timestamps. A date completed that is passed in, as an object or as text, cannot be later than that reading: it raises `ValueError`.

**Rationale:**
Decision from the project owner on 2026-10-31, answering the open half of the review thread on `task.py` line 21 and audit finding G9: if a task is marked done it gets the date it was marked done, a date passed in is allowed but cannot be in the future.
Test-first: four tests failed (`None is not None`, and `DID NOT RAISE` for a future object and for two future strings), then all 53 passed. Three guards pass before and after on purpose, since they protect allowed paths: a past date is kept, a task that is not `DONE` still has none, and a date completed of this very moment is accepted.
That last guard exists because of a subtlety: `datetime.now()` carries microseconds, so comparing it with the truncated reading would wrongly reject "now". The date is normalized to whole seconds before the comparison.
Mutation check: a `DONE` task with no default, a future date accepted, `>=` instead of `>`, an open task allowed a date, and a second clock read for the default each fail a test, and the file was restored byte-for-byte.
Two existing tests used 2026-11-02 as a completed date. With today at 2026-10-31 that is in the future, which the new rule rightly rejects, so they now use a fixed past date.
Known trade-off, recorded in `TODO.md`: the model cannot tell "marked done now" from "loaded from a file", so a hand-edited `DONE` record with no date would receive the load time.

**References:**

- `TODO.md`: 2026-10-31 Feature: DONE date and one date form, step 2
- Issues: #5
- Pull request: #23 (review thread on `task.py` line 21)

## [2026-10-31 14:23] Commit Summary

**Change Type:** Feature

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`)

**Summary:**
Every datetime field now ends up in one form however it is passed in. An ISO 8601 string, a `date`, or a `datetime` becomes a naive local `datetime` with whole seconds, so `isoformat()` always reads `YYYY-MM-DDTHH:MM:SS`. A bare date means midnight (Q6). An invalid string, a value with a UTC offset, or a value of another type raises `ValueError` that names the field.

**Rationale:**
Decision from the project owner on 2026-10-31: all dates are formatted the same whatever way the user passes them in. The model is the one place the CLI and the M2 loader both go through, so one normalizer covers both, as the enum coercion does for labels.
Whole seconds is my reading of "the same": `created` carried microseconds while a typed date did not, and a save at second precision would then make the M2 round trip lose them. The reading is flagged in `TODO.md` for correction.
Test-first: 13 new tests failed for the expected reasons (raw strings stored as text, a `date` not equal to a datetime, microseconds present, four bad inputs not rejected), then all 46 tests passed. The existing before/after clock test now truncates its lower bound to whole seconds, since the stored value is truncated the same way.
Mutation check: keeping microseconds, not parsing strings, reading a bare date as noon, accepting a UTC offset, and leaving the field name out of the error each fail a test, and the file was restored byte-for-byte.
The aware-datetime check moved into the normalizer, so a string such as `2026-11-02T09:00:00+00:00` is rejected after parsing. That also covers audit finding G6 at the model level. The `dataclasses.fields` loop it replaced is gone, because strings must be handled before a field can be recognized as a datetime.
The field types stay `datetime`; strings and dates are accepted at the boundary, as labels are for the enums.

**References:**

- `TODO.md`: 2026-10-31 Feature: DONE date and one date form, step 1
- Issues: #5
- Pull request: #23

## [2026-10-31 14:21] Commit Summary

**Change Type:** Docs

**Scope:** planning (`TODO.md`)

**Summary:**
Added the `TODO.md` entry for the decisions the project owner gave on 2026-10-31: a `DONE` task gets a date completed by default, a date completed cannot be in the future, and all datetimes share one form.

**Rationale:**
The project rules require the plan before any code. The decisions answer the open half of the review thread on `task.py` line 21 of PR #23, and audit finding G9.
One interpretation is mine and is flagged in the entry for correction: "formatted the same" is read as one canonical form, whole seconds in ISO 8601, with a bare date meaning midnight (Q6). Whole seconds, because `created` carries microseconds while a typed date does not, and a save at second precision would then break the M2 round trip.
The entry records a trade-off the owner may want to revisit: the model cannot tell "marked done now" from "loaded from a file", so a hand-edited `DONE` record with no date would get the load time.

**References:**

- `TODO.md`: 2026-10-31 Feature: DONE date and one date form
- Issues: #5
- Pull request: #23

## [2026-10-31 14:13] Commit Summary

**Change Type:** Fix

**Scope:** lint (`.github/linters/.ruff.toml`, `CLAUDE.md`)

**Summary:**
Fixed the `Lint` failure on the review-fix push to PR #23: super-linter's `PYTHON_RUFF_FORMAT` reported that `tests/test_task.py` would be reformatted. Added a repository-level ruff config with `line-length = 88`.

**Rationale:**
Reproduced before changing anything, with CI's own ruff 0.15.17 and super-linter's template config: it wants a wrapped `parametrize` decorator joined onto one line. The same file passes `black`, local ruff, and the pre-commit hook, because the template sets `line-length = 120` while those three use 88.
So the template contradicts itself, and any call between 89 and 120 characters passes one formatter and fails the other.
Fixed at the cause, as with the isort config: super-linter reads `.github/linters/.ruff.toml` before its default, and the new file keeps the template's cache directory and `E203` ignore and changes only the width. Rejected: setting 120 project-wide, which would make `black` fail instead, and joining the decorator onto one line, which would break the local pre-commit hook.
After the change, ruff 0.15.17 format and check pass on all six Python files, black and local ruff 0.16.6 still pass, and the full set of Python checks is green.
My earlier verification missed this because it ran the lockfile's ruff with the default width, not CI's version with CI's config. The script now runs both CI-version ruff checks.

**Bugfix Context:**
Root cause: super-linter's default ruff width (120) differs from the width used by the other formatters here (88), and the earlier local check did not use CI's config.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5
- Pull request: #23

## [2026-10-31 14:08] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`, `TODO.md`)

**Summary:**
Recorded the review-driven `Task` behavior in the plan's M1 section and in `TODO.md`: six new ticked boxes, a non-UTC time zone in the timestamp test, the answers to two "Think about" questions, and the open spec question about `DONE`.

**Rationale:**
The project `CLAUDE.md` says to keep the plan, the matching issue, and `README.md` in step. The five code commits before this one changed what `Task` accepts, so the plan's description of M1 would otherwise be out of date, and issue #5 is regenerated from it.
The "Think about" answers now say what was decided and why, in the same place the question was asked, instead of leaving a question that the code already answers.
Two things stay open on purpose and are written down so they are not lost: whether `DONE` requires a date completed (Q4 is silent, audit finding G9), and that `update` in M5 must re-validate because assigning an attribute skips `__post_init__`.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5 (regenerated from the plan after this commit)
- Pull request: #23

## [2026-10-31 14:07] Commit Summary

**Change Type:** Fix

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`)

**Summary:**
A new `Task` now reads the clock once and shares that reading across `created`, `updated`, `start`, and `stop`, and the default-timestamp test runs under a non-UTC `TZ`.

**Rationale:**
Two review comments on PR #23. With four separate `datetime.now()` calls, `created != updated` on 568 of 2000 new tasks in my run (the reviewer saw 614). Anything that reads `updated > created` as "was modified" would misclassify an untouched task, and the audit had left this open as finding G13.
Mechanism chosen with the user on 2026-10-31 from four options: a private sentinel default that `__post_init__` replaces with one shared reading. The fields stay typed `datetime`, so pyright needs no `None` checks in the M2 loader and the M3 `add`, and `Task(id=1, name="x")` keeps working. The cost is an unusual-looking default, which carries a comment.
Rejected: `None` defaults (the fields would become `datetime | None`), a `Task.new()` factory (two construction paths), and keeping the skew.
The sentinel is compared with `is`, so a caller who passes an equal date keeps it.
Second comment: a default read from UTC but stored naive passed both timestamp tests on a UTC machine such as the CI runner, so the "local" half of D6 was not pinned. The test now sets `TZ=Asia/Kolkata`, which has no daylight saving and differs from UTC all year, so that mutant fails everywhere.
Test-first: both shared-clock tests failed, showing `created` and `updated` one microsecond apart, then all 33 tests passed.
Mutation check on the final `task.py`: eight breaks (naive-UTC default, separate clock reads, aware datetimes allowed, Q4 unenforced, positional fields, unstripped name, no enum coercion, null name) each fail at least one test, and the file was restored byte-for-byte.
Not done: patching the clock inside the tests. The bracket pattern is the plan's own, patching would tie the tests to the module's import style, and the real gap was the missing non-UTC zone.

**Bugfix Context:**
Root cause: each timestamp field had its own `default_factory`, so every default was a separate clock read, and the tests could not tell a local default from a UTC one.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5
- Pull request: #23 (review threads on `task.py` line 18 and `test_task.py` line 38)

## [2026-10-31 14:06] Commit Summary

**Change Type:** Fix

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`)

**Summary:**
Every `Task` field after `id` and `name` is now keyword-only, using a `KW_ONLY` marker. `Task(1, "Buy milk")` still works.

**Rationale:**
Review comment on PR #23. All 11 fields could be passed positionally and six share the `datetime` type, so `Task(1, "n", "d", later, earlier)` stored `created=later, updated=earlier` and no type checker could object (reproduced). The M2 loader and the M3 `add` command are about to construct tasks in volume, so the class of bug is closed before they exist.
Test-first: the positional-arguments test failed with `DID NOT RAISE TypeError`, then all 31 tests passed. A second test, that `id` and `name` still work positionally, passes before and after on purpose: it guards the shorthand the reviewer's suggestion kept.
`id` and `name` stay positional-or-keyword because the reviewer's suggestion placed the marker after them, and they are the two required, differently typed fields. The marker is `dataclasses.KW_ONLY`, so no new dependency and no change to the generated field order.

**Bugfix Context:**
Root cause: a dataclass accepts every field positionally by default, and type checking cannot tell two `datetime` arguments apart.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5
- Pull request: #23 (review thread on `task.py` line 15)

## [2026-10-31 14:05] Commit Summary

**Change Type:** Fix

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`)

**Summary:**
`Task` now enforces two invariants that were only documented: no datetime field may be timezone-aware (D6), and only a `DONE` task may have a date completed (the half of Q4 that the spec states).

**Rationale:**
Two review comments on PR #23. D6 says naive local time, but `Task(due=<aware>)` was accepted, and sorting one aware task against a naive one raised `TypeError: can't compare offset-naive and offset-aware datetimes` (reproduced). The check loops over `dataclasses.fields`, so a field added later is covered without remembering to list it.
Q4 says a task that is not `DONE` always has no date completed, but `Task(status=TO_DO, date_completed=<now>)` was accepted and would land in the wrong section of `list` and `list --all`. A loader reading a hand-edited file now gets a `ValueError` for it.
Test-first: eight new tests failed with `DID NOT RAISE ValueError`, then all 29 passed. One more test, that a `DONE` task keeps its date, passes before and after on purpose: it guards the allowed path against the new rule.
Deliberately not decided here: whether `DONE` requires a date completed. Q4 is silent, and `Task(status=DONE)` still has none. The review thread stays open for that spec question, and the audit's finding G9 (M4's sort must cope with it) is unchanged.

**Bugfix Context:**
Root cause: both rules lived only in the plan and `README.md`, and the model validated nothing but the name.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5
- Pull request: #23 (review threads on `task.py` lines 20 and 21)

## [2026-10-31 14:04] Commit Summary

**Change Type:** Fix

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`)

**Summary:**
`Task` now normalizes and validates its inputs at construction: a non-string name raises `ValueError`, the name is stored stripped, and `status` and `priority` are coerced to `Status` and `Priority` members, so an unknown label raises `ValueError`.

**Rationale:**
Three review comments on PR #23, reproduced before changing anything.
`Task(id=1, name=None)` raised `AttributeError`, so a hand-edited `tasks.json` with a null name would surface a traceback and a caller catching `ValueError` would miss it.
`Task(id=1, name="  Buy milk  ").name` kept its padding, so the delete prompt, any name filter and duplicate detection would see different text than the user meant.
`Task(1, "x", priority="HIGH")` stored a plain `str`, so `t.priority is Priority.HIGH` was `False`. Because both are `StrEnum`s, an equality assertion in the M2 round-trip test would have passed anyway.
Test-first: five new tests failed for the expected reasons (`AttributeError`, the padded name, `'DONE' is not Status.DONE`, two `DID NOT RAISE`), then all 20 tests passed.
`ValueError` for a non-string name is a decision, not an oversight. Ruff's `TRY004` prefers `TypeError`, but the loader should catch one exception type for any bad field, which a bad enum label already raises. The suppression sits on that line with the reason beside it.
Storing the stripped name in the model, not only at the command line, puts the rule in one place for the loader and for `add`.

**Bugfix Context:**
Root cause: `__post_init__` validated the name only after calling `.strip()` on it, and trusted the annotations for the enum fields, although the annotations are not checked at runtime.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5
- Pull request: #23 (review threads on `task.py` lines 22 and 28)

## [2026-10-31 14:03] Commit Summary

**Change Type:** Fix

**Scope:** test (`tests/test_priority.py`)

**Summary:**
The priority test now asserts the member name as well as the value: `Priority[name].name == name` and `Priority(name) is Priority[name]`.

**Rationale:**
Review comment on PR #23. The old test checked only `Priority(name).value == name`, so an enum written as `MED = "MEDIUM"` passed while `Priority.MEDIUM` did not exist. Q1 says users type and see the enum names, and M3 will parse them with `Priority[name]`, so that break would have shipped with the test green.
Red step for a test-only change: the new test fails against exactly that mutant with `KeyError: 'MEDIUM'` (3 other cases pass), and passes against the real enum. The mutated file was restored byte-for-byte.

**Bugfix Context:**
Root cause: the assertion covered the lookup by value but not the lookup by name, which are different enum operations.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5
- Pull request: #23 (review thread on `tests/test_priority.py`)

## [2026-10-31 13:26] Commit Summary

**Change Type:** Fix

**Scope:** lint (`.github/linters/.isort.cfg`, `src/task_tracker/task.py`, `tests/`, `CLAUDE.md`)

**Summary:**
Fixed the `Lint` failure on PR #23. Super-linter's `PYTHON_ISORT` rejected the two test files, and `PYTHON_PYLINT` scored the code 8.67 for a missing docstring in each test module and function, and for `Task` having 11 instance attributes against a limit of 7. The new `Tests` workflow itself passed on GitHub.

**Rationale:**
Both checks passed on earlier pull requests only because there was almost no Python. Local verification covered ruff, pyright, and the Markdown linters, but not the five Python linters super-linter runs separately (pylint, isort, black, flake8, mypy).
Reproduced before fixing: pylint 4.0.6 and isort 8.0.1 with the super-linter v8.7.0 default configs gave the same score, the same eight messages, and the same two files as the CI log. After the fix all five linters pass at CI's versions, and pylint scores 10.00.
isort: it does not see the `src` layout, so it treats `task_tracker` as a third-party package and rejects the usual empty line before project imports.
Fixed at the cause with `known_first_party` in a repository-level config, `.github/linters/.isort.cfg`, which super-linter reads before its default.
A controlled check confirmed it: the repository config exits 0 on the unchanged files, the default config still fails them. Rejected: deleting the empty lines to suit the default, which would recur in every later milestone.
pylint: inline suppressions with the reason beside them, matching how `DTZ005` was handled.
The test modules get a docstring and one file-level `missing-function-docstring` disable, since the test names already state the intent.
`Task` gets a class-level `too-many-instance-attributes` disable, because `README.md` defines the 11 fields.
Rejected: a docstring on every test that repeats its name, and raising pylint limits project-wide, which would also loosen future classes.

**Bugfix Context:**
Root cause: the verification routine omitted super-linter's Python linters. The project `CLAUDE.md` now lists them, and the saved lint-recipe memory covers them too.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5
- Pull request: #23

## [2026-10-31 13:03] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`)

**Summary:**
Ticked the eight M1 boxes and updated the plan to match what was built: the rename test wording, the CI template, and the outcomes of two "Think about" questions.

**Rationale:**
The rename bullet now describes the test that exists, which parses each name `README.md` promises, because a test that a removed name stays removed fails only on a redesign. The CI bullet now says to follow `super-linter.yml` and not `version-bump.yml`, which closes audit finding G11: the bump job needs `contents: write`, a test job should have `contents: read` only.
The timestamp and empty-name questions keep their text and gain the current answer. The empty-name note records a known limit for M5: `__post_init__` covers construction, but assigning `task.name = ""` later skips it.
Ticked after the full verification run: tests, coverage gate at 96.77%, ruff, pyright, all pre-commit hooks, and both Markdown linters. The Tests workflow itself is still unproven on GitHub, so issue #5 stays open and unticked until this pull request's CI result is in.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5 (boxes ticked after CI passes)
- Pull request: pending

## [2026-10-31 13:01] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`)

**Summary:**
Added the Tests badge next to the Lint badge (M1 step 5). It points at the `Tests` workflow on `main` and links to the workflow page.

**Rationale:**
The Lint badge only reports linting, so without this one nothing on the page says the tests pass.
Checked before adding it: the Lint badge returns HTTP 200 and reads "Lint - passing", while the Tests badge returns HTTP 404 today, because `tests.yml` exists only on this branch and GitHub serves a workflow badge only once the file is on the default branch.
Consequence, accepted: the badge shows as a broken image when `README.md` is viewed on `develop`. After `develop` is promoted to `main` it should read "no status" until the first run on `main`, then "passing". `main` itself is unaffected until then, because its `README.md` does not contain the badge yet.
Rejected: pointing the badge at `develop`, which would show a real status sooner but would not mirror the Lint badge or describe the branch users install from.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model, step 5
- Issues: #5
- Pull request: pending

## [2026-10-31 13:00] Commit Summary

**Change Type:** Feature

**Scope:** ci (`.github/workflows/tests.yml`, `CLAUDE.md`)

**Summary:**
Added the `Tests` workflow (M1 step 4). On every push and pull request it checks out the code, installs uv with caching, runs `uv sync --locked`, then `uv run pytest`. The project `CLAUDE.md` documents the workflow and the Markdown linting gap that failed PR #20.

**Rationale:**
Added after the model tests exist, because pytest exits with code 5 when it collects no tests and a workflow merged earlier would fail on its first run.
The audit (G11) warned that copying `version-bump.yml` would also copy its `contents: write`. This workflow follows `super-linter.yml` instead: top-level `permissions: {}`, job-level `contents: read` only, and `persist-credentials: false`. Both pinned action SHAs are the ones already used in the other workflows.
The step order and `--locked` follow the uv GitHub Actions guide, and `enable-cache` follows your CI rule to cache dependencies.
Configuration is the one case where test-first does not apply, so it was validated with the tools super-linter runs. zizmor 1.31.1 (offline), actionlint, and Prettier report nothing, and yamllint reports only the line-length warning that `version-bump.yml` also has. Running the two `run` commands locally passed: the lockfile satisfies `--locked` and all 15 tests pass.
Not verified: the first real run on GitHub, including uv downloading the Python version pinned in `.python-version` and the cache behavior. That is what this pull request's CI will show.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model, step 4
- Issues: #5
- Pull request: pending

## [2026-10-31 12:59] Commit Summary

**Change Type:** Feature

**Scope:** task (`src/task_tracker/task.py`, `tests/test_task.py`, `CLAUDE.md`)

**Summary:**
Added the `Task` dataclass (M1 step 3): required `id` and `name`, `description` defaulting to `""`, four timestamps defaulting to the current local time, `due` and `date_completed` defaulting to `None`, `status` `TO_DO`, `priority` `LOW`. A blank or whitespace-only name raises `ValueError`.
Fields follow the `README.md` "Task object" order. The project `CLAUDE.md` now describes the code and the test setup as they are.

**Rationale:**
Written in three red-green cycles, each test watched failing for the expected reason first: module missing, attribute missing, and `DID NOT RAISE`. The full suite then passed: 15 tests, 100% coverage on `task.py`, ruff and pyright clean.
Mutation check, done by breaking a backed-up copy of `task.py` and restoring it byte-for-byte: a default frozen at import, a timezone-aware default, a wrong default priority, removed validation, and a name check without `strip()` each fail at least one test.
The name check lives in `__post_init__`, so every way of constructing a task hits it. Updating an existing task's name later (M5) will need the same rule, because assigning an attribute skips `__post_init__`.
Open question from the plan, defaulted: each timestamp has its own `default_factory`, so `created` and `updated` on one new task can differ by microseconds. This is the simplest option and no current test depends on equality; sharing one "now" would need a classmethod or a custom `__post_init__`.
Ruff 0.16.6 enables `DTZ005` by default, which flags the test's `datetime.now()` calls. D6 chose naive local time, so the two lines carry `# noqa: DTZ005` with the reason beside them. No project-wide ignore was added.
The required `id` has no dedicated test: a test that fails only when someone gives it a default would be a change detector. Every test passes an `id`, which keeps the decision exercised.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model, step 3
- Issues: #5
- Pull request: pending

## [2026-10-31 12:55] Commit Summary

**Change Type:** Refactor

**Scope:** priority (`src/task_tracker/priority.py`, `tests/test_priority.py`, `CLAUDE.md`)

**Summary:**
Renamed `Priority.MED` to `Priority.MEDIUM` (value `"MEDIUM"`), added the first test file, and removed the now-false "until M1 lands the rename" sentence from the project `CLAUDE.md`.

**Rationale:**
Q1: users type and see the enum names, and `README.md` says `MEDIUM`. The stored value is the enum value, so the rename had to land before any task file exists.
Test-first: the new test failed with `ValueError: 'MEDIUM' is not a valid Priority` for exactly the `MEDIUM` case and passed for the other three; after the rename the whole suite, ruff, and pyright are clean.
Deliberate departure from the plan's wording "a test that `Priority.MEDIUM` exists and `Priority.MED` does not": asserting that a removed symbol stays removed only fails on a redesign, never on a bug.
The test instead parses each of the four names `README.md` promises users can type, with the expected values taken from the `README.md` literal list. That is the behavior the `--priority` option and the JSON loader will depend on.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model, step 2
- Issues: #5
- Pull request: pending

## [2026-10-31 12:54] Commit Summary

**Change Type:** Feature

**Scope:** deps (`pyproject.toml`, `uv.lock`)

**Summary:**
Added `pytest` and `pytest-cov` to the `dev` dependency group (M1 step 1). The lockfile gained 147 lines and lost none.

**Rationale:**
Decision D4 chose pytest with pytest-cov: `tmp_path`, `monkeypatch`, and `capsys` cover what this CLI needs, and `--cov-fail-under` gates coverage with one flag. Done first so every later M1 step can start with a failing test.
`uv add --dev` writes to `[dependency-groups]`, which `pyproject.toml` already used (checked against the uv documentation). The lock was taken after the `main` sync, so the earlier `virtualenv` bump is untouched.
Also confirmed on this machine that `uv run pytest` exits with code 5 when it collects no tests, which is why the CI workflow waits until the model tests exist.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model, step 1
- Issues: #5
- Pull request: pending

## [2026-10-31 12:45] Commit Summary

**Change Type:** Fix

**Scope:** deps (`uv.lock`)

**Summary:**
Merged `main` into `develop`. The only change that comes across is Dependabot PR #18, which bumps `virtualenv` from 21.7.13 to 21.14.13 in `uv.lock`.

**Rationale:**
Dependabot targets the default branch, so its pull request merged into `main` and left `develop` three commits behind (the bump, its merge, and the earlier promotion merge). M1 step 1, `uv add --dev pytest pytest-cov`, rewrites `uv.lock` on a branch cut from `develop`. Syncing first means that change starts from the current lockfile and cannot conflict with the bump when `develop` is
promoted to `main`.
Chosen with the user on 2026-10-31 over deferring the sync to promotion time. The merge was made without committing so this entry could go in the same commit, as the project rules require.
Not addressed here: the repository has no `dependabot.yml`, so the divergence will recur on the next security bump. Redirecting Dependabot to `develop` was not part of this change and has not been checked against the Dependabot documentation.

**Bugfix Context:**
The bump is a dependency security update. Developing against the older `virtualenv` would leave `develop` behind the fix that `main` already has.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model (step 1 touches `uv.lock`)
- Issues: none
- Pull request: pending

## [2026-10-31 12:33] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`)

**Summary:**
Reordered the M1 checklist to match `TODO.md`: pytest first, then the `MEDIUM` rename with a failing test, then the model tests, then the CI workflow and the Tests badge. Added the reason for the CI placement and a link to the pytest exit-code documentation.

**Rationale:**
Finding G12 of the Opus spec-gap audit: the plan and `TODO.md` disagreed on M1 step order, and the project `CLAUDE.md` says to keep the plan, the matching issue, and `README.md` in step.
The order is not cosmetic. pytest exits with code 5 when it collects no tests, so a CI workflow merged before any test exists fails its first run. The rename now carries its own failing test so it follows the same red, green cycle as the model.
The documentation URL returned HTTP 200 when checked earlier in this session.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5 (synced in the next step of this branch)
- Pull request: pending

## [2026-10-31 12:32] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`, `TODO.md`)

**Summary:**
Reworded the M1 naive-datetime test to cover only datetime fields that are not `None`, and added a "Think about" question on whether a new task shares one timestamp across `created`, `updated`, `start`, and `stop`. Mirrored both in `TODO.md`.

**Rationale:**
Findings G4 (naive-datetime part) and G13 of the Opus spec-gap audit.
The old wording said every datetime field is naive, but `due` and date completed default to `None` and `None.tzinfo` raises, so the test could not be written as stated.
The timestamp question is left open as a question, not decided: it is a design choice the implementer owns, and either answer passes the existing "between before and after" test.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5 (synced in a later step of this branch)
- Pull request: pending

## [2026-10-31 12:31] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`, `TODO.md`)

**Summary:**
Decided that a task's `id` is a required `int`. Added the decision to D5 in the plan, reworded the first M1 test to start from ID 1, replaced the open ID question in M1's "Think about" and in `TODO.md` with the decision.

**Rationale:**
Finding G1 of the Opus spec-gap audit: `README.md` marks the ID required, but the first M1 test built a task from only its name, so the open ID question had to be answered one way before that test could be written.
Chosen with the user on 2026-10-31. A required `int` leaves no `None` state, so no save has to guard against a task without an ID, and it matches the reasoning used to default `description` to the empty string.
Rejected: an optional `id` set when the task is added. It makes the first test work as written, but contradicts "required" and needs an extra M2 test that rejects an unsaved ID.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5 (synced in a later step of this branch)
- Pull request: pending

## [2026-10-31 12:30] Commit Summary

**Change Type:** Fix

**Scope:** docs (`SUMMARY.md`, `TODO.md`)

**Summary:**
Fixed the four linting errors that failed the `Lint` workflow on PR #20: two `SUMMARY.md` lines over 400 characters (MD013), one bare `README` in `SUMMARY.md`, and `Tradeoffs` in the `TODO.md` heading.

**Rationale:**
Edited the content instead of excluding files, matching the 2026-10-23 decision.
The `TODO.md` heading now reads "Risks & Trade-offs". This is a deliberate change from the global template wording, because textlint's terminology rule rejects the unhyphenated form.

**Bugfix Context:**
Root cause: pre-commit runs ruff and the shell linters but not markdownlint or textlint, so the push went out unchecked. This is the same gap recorded on 2026-10-23.
Reproduced the exact four findings locally with markdownlint-cli 0.49.0 and textlint 15.7.1, installed in the session scratchpad outside the repository, and confirmed all five Markdown files pass after the fix.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5
- Pull request: #20

## [2026-10-31 12:07] Commit Summary

**Change Type:** Docs

**Scope:** planning (`TODO.md`)

**Summary:**
Created `TODO.md` with the M1 (Task model) entry: objective, a six-step commit-sized approach, the tests, and risks. No code changed.

**Rationale:**
The plan's "How to work each milestone" requires a `TODO.md` entry before coding starts, and the file did not exist.
Two deliberate departures from the plan's M1 checklist order: pytest is added first (every later step is test-first, so a runner must exist), and the CI workflow moves after the model tests, because pytest exits with code 5 when it collects no tests and the first CI run would fail.
Both facts were checked against current pytest documentation.
The entry also records a trap verified by running it: `created: datetime = datetime.now()` raises no error and shares one frozen timestamp across instances, because the dataclass guard only rejects unhashable defaults. The ID-entry question from the plan's "Think about" is left open for the user to decide before the model is written.
Both cited documentation URLs returned HTTP 200 and the dataclasses anchor exists.

**References:**

- `TODO.md`: 2026-10-31 Feature: M1 Task model
- Issues: #5 (M1)
- Pull request: pending

## [2026-10-31 12:06] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`, `docs/implementation-plan.md`)

**Summary:**
Recorded that a task's `description` defaults to the empty string. `README.md` now reads "task description (string, default empty)", the plan's Global Constraints list it with the other defaults, and the first M1 test also asserts it.

**Rationale:**
`README.md` listed `description` with no default, which left M1's `Task` model underspecified.
Chosen with the user on 2026-10-31 from three options. `""` keeps the field a plain `str`, so pyright and display code need no `None` checks, and "no description" has one representation.
Rejected: `None` (consistent with `due`, but forces a `str | None` check everywhere it is printed) and leaving the field out of M1 (diverges from the `README.md` spec).
Whether `add` and `update` expose `--description` stays deferred to M3 and M5, as Q3 did for `start` and `stop`.

**References:**

- `TODO.md`: none yet (the M1 entry follows in the next commit)
- Issues: #5 needs the same one-line test change (pending, see Pull request)
- Pull request: pending

## [2026-10-31 12:04] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`)

**Summary:**
Ticked the M0 box "Tag `v0.1.0` on `main` and push the tag" in the plan.

**Rationale:**
The tag was pushed on 2026-10-23 but the box stayed unticked, so the plan contradicted M0's own "Done when" line. Checked before ticking: `git ls-remote --tags origin` lists `refs/tags/v0.1.0` at `9e974fb`. Issue #4 already shows 15 of 15 boxes ticked and is closed, so nothing else mirrors this line.

**References:**

- `TODO.md`: none (a one-character fix to a status box)
- Issues: #4 (closed, already ticked)
- Pull request: pending

## [2026-10-23 13:46] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`, `docs/implementation-plan.md`)

**Summary:**
Added four status badges under the title of `README.md`: Lint (the `super-linter.yml` workflow on `main`), License (MIT), Latest tag, and Python (read from `pyproject.toml`). Added two follow-up boxes to the plan: a Tests badge in M1, and a check in M9 that the tag badge shows `v0.2.0`.

**Rationale:**
Each badge URL was fetched and its displayed text read before it was chosen.
The first badge is named Lint because no workflow runs pytest yet, so a generic build badge would claim more than CI checks. The Tests badge waits for the pytest workflow in M1.
The Python badge reads `requires-python` from `pyproject.toml` on `main`, so it cannot drift from the real floor the way a hardcoded badge would.
Rejected: GitHub Releases (no releases exist, only tags), PyPI version and coverage (nothing published, no tests yet), OpenSSF Scorecard (invalid repository path), Version Bump workflow (no status on `main`), and the Ruff, uv, and pre-commit badges as decorative.

**References:**

- `TODO.md`: none (no entry was written before this change)
- Issues: #5 and #13 updated to mirror the plan, ahead of this change merging
- Pull request: pending

## [2026-10-23 13:22] Commit Summary

**Change Type:** Docs

**Scope:** docs (`docs/implementation-plan.md`, `README.md`)

**Summary:**
Follow-up to the commit that recorded the M0 decisions. Removed wording in the plan that still described the decisions as pending, ticked the two M0 boxes that are complete, and added the test runner to the developer requirements in `README.md`.

**Rationale:**
The previous pass searched for the new text it had added, not for old text that had become false, so three statements still said the decisions were owed: the plan introduction, the "Decisions to make before M1" heading, and the "answer in `README.md` during M0" heading.
The M0 boxes for creating `develop` and for the decisions are now ticked in the plan to match issue #4.
The decision about pytest (D4) was missing from `README.md`, so it now lists pytest with pytest-cov.
This is a new commit, not an amend, because the pull request is already open and an amend would need a force push.

**References:**

- `TODO.md`: none (no entry was written before this change)
- Issue: #4 (M0). Not complete: the `v0.1.0` tag is still outstanding
- Pull request: #14

## [2026-10-23 13:10] Commit Summary

**Change Type:** Docs

**Scope:** docs (`README.md`, `docs/implementation-plan.md`, `CLAUDE.md`)

**Summary:**
Recorded every M0 decision where it is consumed. `README.md` now types the Task object (datetime fields, nullable `due`, ID rule), lists the enum names, gains an Options table with short and long forms, and names the commands in features 3 to 7.
The plan marks D1 to D6 and Q1 to Q6 as decided and updates the M1 to M7 checklists to match.
Project `CLAUDE.md` replaces the label-mismatch note and says the plan, the matching issue, and `README.md` change together.

**Rationale:**
The plan was written with recommendations; the decisions replace them so the milestones stop describing options.
Each decision pins a test where behavior could silently drift: the `MEDIUM` rename, a naive datetime check, a null `due` round trip, undated tasks sorting last, a mandatory delete confirmation, short-form parity, and a `-d` versus `-D` slip that must create nothing.
GitHub issues #4 to #13 were edited in place to mirror the plan, so the plan stays the source and the issues are copies.
Two choices differ from the recommendation given at the time: plain `start` and `stop` fields (Q3) and `-d` for `--dir`.
Alternatives not taken: recording D1 to D6 as ADRs, and splitting this into one commit per file, which would leave the plan, `README.md`, and `CLAUDE.md` disagreeing between commits.

**References:**

- `TODO.md`: none (no entry was written before this change)
- Issues: #4 to #13 (M0 to M9), updated on GitHub, not part of this commit
- Pending code change: rename `Priority.MED` to `MEDIUM` in `src/task_tracker/priority.py`, the first box in M1 (#5)

## [2026-10-23 12:18] Commit Summary

**Change Type:** Fix

**Scope:** docs (`CLAUDE.md`, `docs/implementation-plan.md`)

**Summary:**
Resolved the markdownlint and textlint failures that broke the `Lint` workflow on `703cfbb`. Wrapped the 471-character bullet in `CLAUDE.md`, and corrected terminology in both files (capitalization, hyphenation, `README` written as the `README.md` filename).

**Rationale:**
The fix edits the content instead of excluding the files from super-linter, so the documents keep being linted. `textlint --fix` was not used: it would rewrite the `README.md` filename to "readme" and the "To-do" status label to "todo", and `CLAUDE.md` says to reconcile that label deliberately.

**Bugfix Context:**
Root cause: `703cfbb` added the first Markdown files other than `README.md`. Super-linter's default configuration then reported MD013 (line over 400 characters) and 27 `terminology` errors.
Neither pre-commit nor ruff runs those linters, so nothing caught it before the push. Verified locally with the same linter versions CI uses (markdownlint-cli 0.49.0, textlint 15.7.1, prettier 3.8.4): all exit 0.

**References:**

- `TODO.md`: none (no entry was written before this fix)
- Failing run: GitHub Actions `Lint` 40007580901 (`develop`) and 40007472521 (`main`)
