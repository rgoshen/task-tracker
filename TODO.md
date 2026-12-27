# TODO

## [2026-12-27] Fix: Keep the `DTZ` rules under ruff 0.17

**Objective:**
Ruff 0.17 drops the `DTZ` rules from its defaults, so 40 `noqa` comments become unused and pull request 87 fails `Run locked ruff`.

**Approach:**
Select `DTZ` in `pyproject.toml` and `.github/linters/.ruff.toml`, and move the pre-commit hook to `v0.17.8`.

**Tests:**
`ruff check` and `ruff format --check` with both configs on 0.16.6, 0.16.8, and 0.17.8.

**Risks & Trade-offs:**
Other rules that 0.17 adds to or drops from its defaults still take effect unannounced.

## [2026-12-27] Fix: Merge `0.x` minor updates without review

**Objective:**
Only major updates need the maintainer's review. The sweep also held every new minor of a `0.x` package (pull requests 87 and 88).

**Approach:**
`level` calls a minor step `minor` whatever the major number.
No CI job runs the ruff version in `uv.lock`, so add a `Run locked ruff` job to `tests.yml` and list it in `EXPECTED_CHECKS`; a release that breaks the lint then holds itself.
A separate job, not a step: a pull request opened before it has no such check and is held until it is rebased.
The Dependabot groups stay as they are, so a failing ruff update cannot hold another package.

**Tests:**
`level` on `0.x` minor steps, three and four parts; the workflow runs the locked ruff and the sweep expects the check; `jscpd` on the repeated setup steps.

**Risks & Trade-offs:**
A `0.x` minor of anything but ruff now merges on the existing checks. `shellcheck-py` is not run from `uv.lock` in CI; 0.12 reports `SC2337` three times in `scripts/smoke-test.sh`.
Ruff 0.17 cannot merge until the `DTZ` suppressions are settled.

## [2026-12-27] Fix: Make Lint pass on the setup-uv 10.4.2 update

**Objective:**
Pull request 83 fails `Lint` on `jscpd`. Fix the cause without loosening a rule project-wide (issue #92).

**Approach:**
The install job in `package.yml` repeats the setup steps of `tests.yml` at 49 tokens, one under the `jscpd` minimum; the new SHA pin lexes as one token more.
Exclude those steps with the `jscpd:ignore` markers the other two `package.yml` jobs already use.

**Tests:**
Run `jscpd` 5.3.0 before and after, on the real pin and with every pin replaced by a token-heavy SHA; then pytest and the pull request checks.

**Risks & Trade-offs:**
Duplication inside the excluded steps is not reported. A composite action would remove the repetition, but the checkout step cannot move into a local action.

## [2026-12-27] Fix: Make Lint pass on super-linter 9.0.0

**Objective:**
Pull request 82 fails `Lint` on `ruff`, `jscpd`, and `zizmor`. Fix each cause without loosening a rule project-wide (issue #92).

**Approach:**
Declare the Python version in the CI Ruff config, keep `jscpd` off the append-only logs and `.claude/`, and suppress `self-repository` on the four local workflow calls, whose new syntax `actionlint` rejects.

**Tests:**
Run `ruff`, `jscpd`, `zizmor`, and `actionlint` at the CI versions before and after, then pytest and the `Lint` run on the pull request.

**Risks & Trade-offs:**
Duplication inside `SUMMARY.md` and `TODO.md` is not reported. The old `jscpd` did not report it either, because it skipped files of that size.

## [2026-12-25] Feature: Dependabot automation

**Objective:**
Merge minor and patch dependency updates into `develop` unattended, promote `main`, and release when a shipped dependency changes.

**Approach:**
See `docs/superpowers/plans/2026-12-25-dependabot-automation.md`: `dependabot.yml` and the sweep job.
The maintainer removes `Branch Naming` from the required checks, because a bot commit cannot earn it.

**Tests:**
pytest for eligibility, promotion, and the driver against real Git repositories; a dry-run dispatch.

**Risks & Trade-offs:**
A bad PyInstaller release can publish with no human check.

## [2026-12-25] Fix: Move the version bump from merge to cut

**Objective:** The v0.7.0 cut proved the gap: a bump computed only at merge left the release pull request with no diff when `main` was already synced, and a maintainer finished the cut by hand (PR #76 papered over it with an empty commit). Hotfixes had no automated path at all.

**Approach:** The Cut Release workflow gains a `base_ref` dispatch input (`develop` or `hotfix/*`, validated before anything lands), keeps the bump script's edits, and commits them to the release branch as `chore(release): vX.Y.Z` under the bot identity, so the pull request always shows a genuine diff.
`version-bump.yml` on merge reads the committed version, fails loudly if the tag exists, tags the merge commit, and invokes `release.yml` — no second bump. #76's empty-commit mechanism is removed; `release.yml` and `scripts/bump-version.sh` are untouched.

**Tests:** Five structural pins in `tests/test_release_workflows.py` replace the synced-main assertion: the cut commits the bump and never discards it, validates `base_ref` before the commit step, keeps the no-work and existing-branch guards, the merge tags without bumping again, and the merge guards an existing tag. Written failing first.

**Risks & Trade-offs:** A hotfix branch cut before the last tag scans from the older tag and over-counts — a maintainer rule (cut from current `main`), documented, not enforced. The hotfix push is a plain fast-forward; a moved remote rejects it loudly. A release-shaped pull request merged without its cut fails at the tag guard instead of releasing.

## [2026-12-25] Fix: Enforce the branch naming convention in CI

**Objective:** CONTRIBUTING.md documents the branch convention (`feature/`, `release/`, `hotfix/`, `bugfix/`; never commit directly to `main` or `develop`), but nothing enforced it — a misspelled or free-form branch name surfaced only at review time.

**Approach:** A small Branch Naming workflow checks every branch push and pull request against one pattern regular expression taken from the documented convention and fails with a message naming it. Tag pushes are excluded by the `branches` filter.
The owner chose the hard gate: once the workflow has merged and run, its check becomes a required status check on the "Protect main" and "Protect develop from deletion" rulesets.
(Superseded 2026-12-25 by the Dependabot automation: the requirement is removed, and the check only reports.)

**Tests:** `tests/test_branch_naming.py` extracts the workflow's PATTERN and runs the documented and counterexample branch names through it, written failing first; a third test pins the push/PR triggers.

**Risks & Trade-offs:** A required check blocks a merge until the check has run, and GitHub-created throwaway branches (the web UI's `patch-NNNN`) are refused until named by convention — that refusal is the point, and the UI's branch-name field accepts a conforming name.

## [2026-12-25] Fix: Cut Release when main is already synced

**Objective:** Make the Cut Release workflow finish on its own when a develop→main sync merged first (the v0.7.0 cut computed its version and pushed `release/0.7.0`, then GitHub refused an empty pull request, and a maintainer finished it by hand).

**Approach:** In the release-branch step, compare the branch with `origin/main` and add one `--allow-empty` `chore(release)` commit when nothing is ahead; no content changes, and `version-bump.yml` and `release.yml` still own the bump, changelog, tag, and publish on merge.

**Tests:** A structural assertion in `tests/test_release_workflows.py`, written failing first, pins the sync check, the empty commit, the bot identity, and the commit-before-push order.

**Risks & Trade-offs:** The empty commit rides into main's history when the release PR merges; its message says why. The alternative — refusing the cut until main moves — would make the documented flow order-dependent.

## [2026-12-24] Feature: M15 filter and search in list (plan)

**Objective:**
Plan issue #61: let a person narrow a long list with `list --priority P`, `list --status S`,
`list --due-before DATE`, and `list --search TEXT`, combined with AND, in the usual order. This
commit records the plan only; implementation follows it task by task.

**Approach:**
Follow `docs/superpowers/plans/2026-12-24-m15-filter-and-search.md`: one pure rule `filter_tasks`
in `domain/task_list.py`, four options and a repeat-refusing argparse action on the `list`
subparser, wiring in `_list` that filters before the unchanged current/done split, then a
documentation-sync task covering `README.md`, `docs/user-guide.md`, `docs/implementation-plan.md`,
`CLAUDE.md`, `ARCHITECTURE.md`, `AGENTS.md`, and issue #61, then the full quality gate and a draft
pull request into `develop`. The issue's four proposals are adopted: `--status DONE` implies
`--all`; `--search` also reads descriptions because #60 shipped in `v0.6.0`; options cannot
repeat; `--due-before` is exclusive and no `--due-after` is built. New decisions: short forms
`-p`/`-s`/`-D`/`-S`, `casefold` substring matching, empty search matches everything, and
`No matching tasks in <path>` only when a filter was given.

**Tests:**
No product code in this commit. The plan pins failing-first tests: domain filter rules
(`tests/test_task_list.py`), a new `tests/test_cli_list_filters.py` for the command behavior, and
extensions to the concurrency and error parametrizations. The CI gate stays total coverage ≥ 95%.

**Risks & Trade-offs:**
Adopting the description-search proposal amends the issue's acceptance criterion, so Task 3
updates issue #61 itself. `-D` means `--due` on `add`/`update` but `--due-before` on `list`, and
`-s`/`-S` differ by one Shift; both are read-only on `list`, so a slip changes the view but never
writes, and the README.md documents the pairing. Default argparse abbreviation makes `list --due`
mean `--due-before`; the plan pins and documents that instead of special-casing it.

## [2026-12-24] Feature: M16 JSON output (plan)

**Objective:** Give scripts a stable JSON interface to the tasks selected by `list` and `show` (issue #62).

**Approach:** Follow [the M16 plan](docs/superpowers/plans/2026-12-24-m16-json-output.md): reuse the ordered list and task record conversion, emit UTF-8 through the CLI output boundary, then document the schema.

**Tests:** Plan CLI contract tests for ordering, empty results, every field, UTF-8 bytes, legacy files, and output failures; check parity with #61 filters once available.

**Risks & Trade-offs:** Human terminal escaping can corrupt JSON. Preserve round-trip text and existing error behavior, and pin the public schema independently of storage.

## [2026-12-24] Docs: Close M14 in the plan record

**Objective:**
Record that M14 is complete now that `v0.6.0` is published, replacing the trailing line that still says
issue #60 stays open until the implementation pull request merges.

**Approach:**
Follow the M13 close: replace the M14 section's trailing status line with a dated **Closed** paragraph
naming the release, what its first-dispatch run verified, and the issue's closure at the merge of #67. No
acceptance criterion or decision changes.

**Tests:**
No product code changes. Run the local Markdown gates on the changed files and let CI run the rest.

**Risks & Trade-offs:**
The close records what the release run verified and rewrites nothing else in the milestone record, matching
how M13 was closed.

## [2026-12-24] Docs: Add a contributing guide and refresh the agent docs

**Objective:**
Give human contributors one entry point for setup, workflow, and quality gates, and correct the two stale
statements in `AGENTS.md` that predate the current milestone range.

**Approach:**
Add `CONTRIBUTING.md` covering the development setup, the test-first and layer rules, the branch and
Conventional Commits workflow, the record-keeping rules, and how releases are computed. Fix `AGENTS.md`:
the plan now pins milestones M0–M14, and `tests/test_cli.py` no longer exists, so the single-test example
names a module that does. Link the guide from the README's developer section.

**Tests:**
No product code changes. Run the local Markdown gates (Prettier, markdownlint, codespell) on the changed
files and let CI run the rest. Confirm `scripts/bump-version.sh` still reports nothing to release, because
`docs` commits never bump the version.

**Risks & Trade-offs:**
The guide summarizes rules that also live in `CLAUDE.md` and `AGENTS.md`; it points at them instead of
restating every detail, so the summaries can drift if a rule changes. The commit type is `docs`, so the
change ships in the next release cut without affecting its version.

## [2026-12-24] Fix: Address M14 review comments

**Objective:**
Resolve the six review threads on PR #67 without changing the documented flags or the shared terminal output.

**Approach:**
Use distinct stored timestamps in the `show` assertion and update stale test names and comments. Document the
ambiguous option abbreviations, how to enter a real line break, and the shell and operating system limits on
arguments. Correct the two summary headings using their commit times.

**Tests:**
Verify the focused and full suites. In a scratch copy, swap timestamp fields to make sure the stronger output
test catches the error. Run the documented multiline example and the local lint and formatting gates.

**Risks & Trade-offs:**
The display still leaves literal backslashes alone, and abbreviated flags can be ambiguous. The docs explain
how to enter the intended text and use the full due-date options instead of adding hidden aliases.

## [2026-12-24] Feature: M14 task descriptions and show command

**Objective:**
Let users set, change, clear, and read unlimited multiline task descriptions, and inspect every field of one
task with `show ID` (#60).

**Approach:**
Follow `docs/superpowers/plans/2026-12-24-m14-descriptions-and-show.md`: extend `Task.update`, wire `add`,
`update`, and `done` in `cli.py`, add a read-only `show`, then synchronize `README.md`, `docs/user-guide.md`,
`docs/implementation-plan.md`, `CLAUDE.md`, `ARCHITECTURE.md`, and issue #60. The four carried-forward
decisions:

1. `--description` and `-m` work on `add` and `update`; `--clear-description` is long-only and cannot be
   combined with either on `update`.
2. Descriptions have no length limit, may be empty or multiline, and are kept exactly, surrounding whitespace
   included.
3. `list` and `list --all` keep their six columns; descriptions appear through `show`.
4. `start` and `stop` get no setters; `show` displays their stored values.

A stored record without a `description` key loads as empty and is not rewritten; every other field stays
required and unknown fields stay rejected. `show ID` prints `ID`, `Name`, `Description`, `Created`, `Updated`,
`Due`, `Completed`, `Status`, `Priority`, `Start`, and `Stop`, one `Label: value` line each, with `-` for an
absent `Due` or `Completed`, and every value escaped like other output. A missing task prints exactly
`task-tracker: error: No task with ID n` on standard error and exits 1.

**Tests:**
Failing first: the legacy default, exact description updates, no-ops, and rollback; both option spellings,
clearing, and mutual exclusion; the `show` output, errors, and read-only behavior. Total coverage stays at
least 95%.

**Risks & Trade-offs:**
Defaulting more than `description` would hide corrupt files, so only that key has a default. A multiline
description prints as one escaped line, trading readability for terminal safety.

## [2026-12-17] Fix: Close M13 in the plan

**Objective:**
M13 (#59) was met by `v0.5.0` and its issue is closed, but the plan's M13 section still carries its
status line deferring to a release that has now happened.

**Approach:**
Replace the status line with the M12-pattern Closed record: what `v0.5.0` met, the pipefail-unsafe
interface probe the first release run exposed (fixed in #65, re-dispatched against the same tag), and the one
gap no live run covered (the old-tag probe branch, exercised by simulation). Only `docs` commits, so no
release is created.

**Tests:**
No code changes. The Markdown linters and the terminology check pass.

**Risks & Trade-offs:**
None; the record now matches the closed issue and the published release.

## [2026-12-17] Fix: The release workflow's interface probe fails under pipefail

**Objective:**
The first `v0.5.0` release run stopped before publishing on all four platforms: the release workflow's smoke
step fell to the one-argument branch on every platform, and the new `smoke-test.sh` refused that call with a
usage error.

**Approach:**
GitHub runs `shell: bash` steps with `-eo pipefail`, so the probe's deliberate usage-error exit poisoned the
pipeline even when the grep matched. The steps now capture the probe's output (`usage=$(... || true)`) and grep
the captured text; the `verify-package.sh` probe gets the same fix. The wiring tests pin the capture pattern.

**Tests:**
The two workflow tests went RED against the piped probe and GREEN against the capture. A local
`bash -eo pipefail` simulation drives the fixed step with both script generations: the current one gets the
two-argument call, a simulated old one gets the one-argument call. After the hotfix merges, the release is
re-dispatched against tag `v0.5.0`.

**Risks & Trade-offs:**
The probe runs the script with no arguments on every release run (harmless: both generations print usage and
exit before touching anything). The re-dispatched release reuses tag `v0.5.0`; the build checks out the tag,
so the fixed workflow (from `main`) drives the run and the tag's scripts stay untouched. Nothing was published
by the failed run, so there is no orphan state to clean.

## [2026-12-16] Feature: M13 version reporting and done shortcut

**Objective:**
`task-tracker --version` must report the released version in every supported execution environment, and `task-tracker done ID` must complete a task exactly like `update ID --status DONE` (#59).

**Approach:**
On `feature/m13-version-and-done` (from `develop`). Read the version from `importlib.metadata` so `pyproject.toml`
stays the only source, add `--copy-metadata task-tracker` to the PyInstaller build so frozen executables report it too,
and make every version check exact: smoke tests, package verification, the formula verification, and the generated
Homebrew formula all compare against the expected version.
Register `done` as an argparse entry whose handler is the existing `_update`, with a single-ID decision (no batch
completion) so completion, locking, timestamps, output, and no-op behavior cannot diverge from `update`.
Update `README.md`, add a task-oriented `docs/user-guide.md`, update `docs/implementation-plan.md`, and synchronize
issue #59.

**Tests:**
Version flags print the exact declared version with no command, no task file, and no lockfile; the frozen build's
`--version` is exercised on a real executable; smoke-test mismatches fail with both versions named; the rendered
formula asserts exact version equality; `done` matches `update` on output, timestamps, chosen lists, errors, no-op
byte preservation, and lock event order; documentation checks and a fresh-reader review of the guide.

**Risks & Trade-offs:**
A frozen build fails version lookup unless the metadata is bundled, so the real-executable smoke test is required. The `-v` short form is taken by version, not verbose. `done` has no batch semantics by decision; several IDs at once stay out of scope.

## [2026-12-16] Fix: Close M12 in the plan

**Objective:**
M12 (#53) was met by `v0.4.0` and its issue is closed, but the four acceptance boxes in the plan were still unticked.

**Approach:**
Tick the four boxes and record what was not covered. Only `docs` commits, so no release is created.

**Tests:**
No code changes. The Markdown linters and the terminology check pass.

**Risks & Trade-offs:**
None; the record now matches the closed issue.

## [2026-12-16] Fix: Ruby lint failure on the Homebrew formula

**Objective:**
Super-linter's Ruby check fails on `Formula/task-tracker.rb`, which the release committed to `main`. The release bot's pushes trigger no workflows, so the first lint run to see the file was a pull request, and every later pull request would fail the same way.

**Approach:**
Add `.github/linters/.ruby-lint.yml`: the default configuration plus exclusions of the formula from two style cops. Homebrew requires the filename to match the formula name, hyphen included (`Naming/FileName`), and does not ask for a frozen string literal comment.

**Tests:**
Reproduced in a container with the CI's rubocop version: two offenses with the default configuration, none with the new one. The Lint check on the pull request.

**Risks & Trade-offs:**
Other cops still apply to the formula. A change to the generated formula that breaks one of them fails lint, which is the intended check.

## [2026-12-16] Fix: README.md for people who only want to use the tool

**Objective:**
The owner asked that someone who is not a developer can read `README.md` and install the tool correctly. Only the install steps had been fixed: installation started at line 95 of 256, after a specification full of developer terms, and maintainer procedures sat between the user sections.

**Approach:**
Reorder and reword, losing no content. The order is now a plain-language introduction, install, quick start, uninstalling, the command reference, then the technical reference and the developer and maintainer sections. Jargon moves out of the first screen, and the links between sections are updated.

**Tests:**
No code changes. The Markdown linters and Prettier pass; a diff of the old and new lines shows only moved headings and deliberate rewording.

**Risks & Trade-offs:**
Anyone with a bookmark to an old section anchor (such as `#usage`) lands at the top of the page. Nothing else in the repository linked to one.

## [2026-12-16] Fix: Windows save retry (#50)

**Objective:**
One of twenty simultaneous `add` commands failed on Windows about one run in six, with `[WinError 5] Access is denied` on the swap of the temporary file over `tasks.json`. A release builds and tests on Windows, so the failure could stop a release. The owner reserved the decision on this failure (2026-12-15).

**Approach:**
`save` retries a refused swap, on Windows only, every 50 ms for up to 5 seconds, then raises the refusal as before. Elsewhere a `PermissionError` is raised at once, since waiting does not change it. The cause is not proven: the likely one is that a virus scanner or an indexer briefly has the new file open, and the evidence is the error, which comes from the swap and never from the lock.

**Tests:**
Three unit tests with a simulated refusal: it passes after a few tries; it stays and the old list survives with no temporary file; it is not retried off Windows. Measured on `windows-latest`: 13 failures in 75 runs of the concurrency test before, 0 in 75 after.

**Risks & Trade-offs:**
A scanner that holds the file for longer than 5 seconds still fails the command, with the same error and the list intact. The 5 seconds are a guess, not a measurement. The lock in `locking.py` is unchanged.

## [2026-12-16] Feature: Native installers and Homebrew

**Objective:**
A release offers a bare executable for macOS and Linux, which is not something a user can install. The owner requires unsigned installers and Homebrew, replacing M11's "standalone binaries only" scope.

**Approach:**
On `feature/native-installers` (from `develop`). `scripts/package-artifact.sh` turns the built executable into a `.pkg` (macOS) or a `.deb` (Linux) plus a `.tar.gz` for Homebrew, each with a checksum; the bare macOS and Linux executables are no longer published, and Windows keeps the `.exe`.
`scripts/render_formula.py` writes `Formula/task-tracker.rb`, which the release commits to `main`, so this repository is its own tap: no second repository, no token. `scripts/smoke-test.sh` is shared by the pull request and release pipelines, which both install each package and run the installed command.

**Tests:**
Package contents, names, and checksums; formula URLs and checksums, and a missing checksum. The pull request pipeline installs the `.pkg`, the `.deb` files, and the formula on real runners.

**Risks & Trade-offs:**
The packages are unsigned, so macOS blocks the `.pkg` until the user allows it in System Settings. Homebrew does not have that step. Installers first appear in the next release, not in `v0.3.0`. The intermittent Windows concurrency failure (#50) can still stop a release.

## [2026-12-16] Fix: Release pipeline deadlock and install instructions

**Objective:**
`v0.3.0` was tagged but got no GitHub Release, so there was nothing to download except GitHub's source archives. Also, `README.md` presents `uv tool install .` in a way that a reader who is not a developer would take as the way to install the tool.

**Approach:**
On `hotfix/release-pipeline` (from `main`): give `release.yml` a concurrency group of its own, keyed by the tag (inside a reusable workflow `github.workflow` is the caller's name, so it shared the caller's group and GitHub cancelled the call as a deadlock).
In `README.md`, put the standalone download first as the way to install, and label the checkout install as development only. The `v0.3.0` release was built by dispatching `release.yml` and published by hand.
The owner then ruled that publishing must not be manual: `release.yml` now publishes, replacing M11's draft gate, and the plan, `README.md`, and issue #46 say so.

**Tests:**
Tests that fail while any reusable workflow builds its concurrency group from `github.workflow`, or while `release.yml` creates a draft. A real `version-bump.yml` to `release.yml` call can only be proven by the next release merge.

**Risks & Trade-offs:**
Only `ci:` and `docs:` commits, so merging into `main` creates no new version. `main` must then be merged back into `develop`. The intermittent Windows concurrency failure (issue #50) can still stop a release build and is not addressed here.

## [2026-12-15] Feature: Concurrency failure diagnostics

**Objective:**
Make the intermittent Windows failure of `test_twenty_adds_at_once_store_twenty_tasks_with_twenty_ids` diagnosable: one of 20 concurrent `add` children exits 1, and the harness sent every child's stderr to devnull, so the error line was unrecoverable. Owner decision 2026-12-15: instrument and track; any product fix still goes to the owner first (M10's assumed `msvcrt` territory).

**Approach:**
`_commands_at_once` gives each child its own `errors-<n>.txt` in the test folder (a file never blocks on an unread pipe, and per-child files cannot overwrite each other); the twenty-adds assertion carries the failing children's error lines as its message. No product code and no assertion contract changed.

**Tests:**
A deliberately failing child (`add ""`) captured `task-tracker: error: name must not be blank` with exit 1; the full suite stays green (530 passed, coverage 100%). The next Windows reproduction names the exact error.

**Risks & Trade-offs:**
Extra files in the test folder — no concurrency test asserts folder contents, verified. The failure itself remains open until a reproduction with diagnostics; tracked in a GitHub issue.

## [2026-12-15] Feature: Cut Release automation and release-user documentation

**Objective:**
Automate the mechanical parts of cutting a release (owner decision: keep the GitFlow `release/*` bump gate, add a dispatch workflow that creates the release branch and PR), and make `README.md` serve release users — commands without `uv run`, a how-it-works overview, and a Releases section.

**Approach:**
On `feature/cut-release-workflow` (from `develop`): add `.github/workflows/cut-release.yml` — `workflow_dispatch` with no inputs; checks out `develop`, computes the next version by running `scripts/bump-version.sh` on the scratch checkout and discarding its edits, pushes `release/<version>`, and opens a PR into `main`. Merging that PR runs the existing bump → tag → release pipeline →
draft; publication stays the owner's click. `README.md`: add a "How it works" overview, switch the Commands examples to the installed executable with a `uv run` note for contributors, and add a "Releases" section (contents, versioning, the cut sequence).

**Tests:**
YAML lint and prettier; the compute step simulated on a scratch clone (bump path computes 0.3.0 and restores clean; no-bump path outputs empty); CI on the PR; the first real dispatch after the workflow lands on `main` — dispatch resolution requires the default branch, so it bootstraps via the pending `release/0.3.0` cut.

**Risks & Trade-offs:**
The version is computed twice (scratch and merge) — same commits, same result. A branch-exists guard fails with a clear message. No dispatch inputs keeps CKV_GHA_7 passing without a skip. `README.md` documents the workflow in the same PR that adds it.

## [2026-12-15] Feature: M11 releases-only distribution

**Objective:**
Ship standalone one-file binaries of `task-tracker` for Windows x64, macOS ARM64, Linux x64, and Linux ARM64 on versioned GitHub Releases, with SHA-256 checksums and a human-approved publication gate. Scope reduced 2026-12-15: PyPI, Homebrew, WinGet/Scoop, and signing are deferred; `uv tool install .` stays the contributor path. Issue #46 amended to match.

**Approach:**
On `feature/m11-native-distribution` (from `develop`), execute the eight tasks of `docs/superpowers/plans/2026-12-15-m11-releases-only-distribution.md`: scope record; PyInstaller packaging setup (`native` dev group, `packaging/frozen-main.py`, `scripts/build-artifact.sh`); `release.yml` with a version-consistency gate, four-native-runner matrix, smoke tests, checksums, and draft-only
publication; `version-bump.yml` invoking it via `workflow_call` (GITHUB_TOKEN tag pushes suppress workflow runs); four-platform `tests.yml`; `package.yml` PR validation; `README.md` installation matrix; then a real release cut end-to-end. Decision record: `docs/superpowers/specs/2026-12-15-m11-releases-only-distribution-design.md`.

**Tests:**
Four-platform CI on push/PR; `release.yml` verified by a positive dispatch (`tag=v0.2.0`, draft deleted afterward) and a negative dispatch (`tag=v9.9.9` must fail the gate); packaged-binary smoke sequence with expected exit codes (0,0,0,0,0,2,2); `uv build` metadata validation; full pytest suite with coverage ≥ 95 on every platform; the closing `v0.3.0` release exercises the whole pipeline.

**Risks & Trade-offs:**
GITHUB_TOKEN trigger suppression is solved by the reusable-workflow call, not a PAT. The first real `msvcrt` locking run on `windows-latest` may expose behavior M10 only assumed — stop-and-ask policy applies, no silent product or matrix changes. Unsigned artifacts warn under Gatekeeper/SmartScreen; checksums cover integrity, documented trade-off. One-file builds cost ~100–300 ms startup.
Linux binaries carry the build runner's glibc floor.

## [2026-12-12] Feature: Reject past due dates on add

**Objective:**
Prevent `task-tracker add` from creating a task with a due date before today's local calendar date, while leaving `update --due` and existing overdue records unchanged.

**Approach:**
On `feature/reject-past-due-on-add`, add failing CLI tests first, then an add-specific argparse callable that reuses `_due` and compares calendar dates. Today is accepted; update remains permissive. Keep domain, storage, restore behavior, schema, and ordering unchanged, and update `README.md` examples and rules.

**Tests:**
Add yesterday bare-date and timestamp cases that exit 2 and create no file; accept today at midnight and future dates; prove update still accepts a past date; run the full pytest suite with at least 95% coverage plus pyright, ruff, and pre-commit.

**Risks & Trade-offs:**
The rule belongs at the add CLI boundary, not in `Task`, so restored historical overdue tasks remain valid. Comparing calendar dates accepts today all day, matching the selected due-date semantics. The exact current time is not part of the rule.

## [2026-12-12] Feature: CLI help, validation and readable listings

**Objective:**
Make the installed CLI easier to learn and safer to use on one `feature/cli-usability` branch cut from `develop`. Clarify quoting for multiword task names, accept only case variants of the existing priority and status labels, show completion dates in consistent six-column tables, and document installation, usage, and uninstallation without deleting task data.

**Approach:**
Deliver three test-first slices with atomic Conventional Commits and no direct commits to `main` or `develop`:

1. [x] Normalize priority and status case at the argparse boundary while retaining canonical choices and uppercase storage. Explain double quotes with a `"Pay rent"` example in `add` and `update` help, and preserve the existing `DONE` timestamp guidance.
2. [x] Render both list forms through one standard-library six-column table: ID, Status, Priority, Due, Completed, and Name. Preserve ordering, empty-list messages, timestamp rules, escaping, and output-failure behavior.
3. [x] Add `README.md` installation and command examples, mixed-case enum examples, table and completion-reset guidance, and `uv tool uninstall task-tracker` with an explicit data-retention note.

**Tests:**
Add failing-first help and parsing tests for every enum case variant, invalid mixed-case values, exit code 2, canonical choice errors, and no-write guarantees. Add table, completion, escaping, Unicode, encoding, broken-pipe, and documentation regression checks. Run the full pytest suite with at least 95% total coverage, pyright, pre-commit, and the required CI-equivalent lint verification.

**Risks & Trade-offs:**
Case conversion must occur before argparse checks `choices`, without accepting near-matches or changing stored JSON compatibility. Invalid `add` must create no file and invalid `update` must leave the file byte-for-byte unchanged.
A shared wider table favors consistency over compactness; it must escape names before measuring cells and must not truncate them. Keep runtime dependencies empty, `cli.py` as one module, and domain, storage, locking, and layer boundaries unchanged.
PR #42 exposed inherited `CHANGELOG.md` formatting and terminology failures; an explicit follow-up authorizes the minimal `IDs` and end-of-file correction without changing release entries.
All three tasks stay on this single branch; pushing, pull requests, merges, releases, and GitHub issue updates are outside this implementation scope.

## [2026-10-31] Feature: M1 Task model

**Objective:**
Define the `Task` dataclass for the `README.md` "Task object", and put pytest and a CI workflow behind it so "passing" is checked by a machine from here on. Covers issue #5 and the M1 section of `docs/implementation-plan.md`. No CLI and no storage yet. You write the tests and the code; this entry fixes the order and the traps.

**Approach:**
Branch `feature/task-model` (from `develop`). Each step is one atomic commit with its own `SUMMARY.md` entry. The order differs from the plan's checklist in two places, for the reasons under Risks.

1. `uv add --dev pytest pytest-cov`. Commit: `chore(deps): add pytest and pytest-cov`. First, because every later step is test-first.
2. Rename `Priority.MED` to `Priority.MEDIUM` in `src/task_tracker/priority.py`. Red: a test that `Priority.MEDIUM` exists and `Priority.MED` does not. Green: the rename. Commit: `refactor(priority): rename MED to MEDIUM`. Done before any task file exists, because the stored value is the enum value.
3. `Task` in `src/task_tracker/task.py`, one module per type like `priority.py` and `status.py`. Red: the four tests below, one at a time. Green: the least code. Refactor while green. Commit: `feat(task): add Task model`.
4. CI workflow running `uv run pytest` on push and pull request. Copy the `permissions` shape and the SHA-pinned `actions/checkout` and `astral-sh/setup-uv` from `.github/workflows/version-bump.yml`. Commit: `ci(tests): run pytest on push and pull request`. After step 3, never before.
5. Tests badge in `README.md` next to the Lint badge. Commit: `docs(readme): add tests badge`.
6. Open a PR into `develop`. Done when the tests pass locally and in CI.

**Tests:**
All Given/When/Then with exact values are in the M1 section of the plan. In short:

- Defaults from ID 1 and the name "Buy milk": status `Status.TO_DO`, priority `Priority.LOW`, description `""`, due `None`, date completed `None`.
- `created`, `updated`, `start`, and `stop` each fall between a timestamp taken just before and just after creation, run under a non-UTC time zone so a UTC default fails. `due` is excluded (Q2).
- A new task takes one clock reading for `created`, `updated`, `start`, and `stop` (proved with a controlled clock). `created` and `updated` cannot be given; `start` and `stop` can, within the rules in the entry below.
- Every datetime field that is not `None` is naive, `tzinfo is None` (D6), and a timezone-aware value raises `ValueError`. `None` has no `tzinfo`.
- A name of `""` or `"   "`, or one that is not a string, raises `ValueError`; a padded name is stored stripped.
- `status` and `priority` given as strings become enum members; an unknown label raises `ValueError`.
- A date completed on a task that is not `DONE` raises `ValueError` (Q4). The rest of the `DONE` rules are in the entry below.
- Fields after `id` and `name` are keyword-only.
- Coverage: `uv run pytest --cov=task_tracker --cov-report=term-missing --cov-fail-under=80`.

**Risks & Trade-offs:**

- **Frozen timestamps.** `created: datetime = datetime.now()` raises no error. Checked on 2026-10-31: two instances created 0.2 s apart shared one object. The dataclass guard only rejects unhashable defaults ([dataclasses]), and a `datetime` passes. The "between before and after" test catches it. The code now reads the clock once in `__post_init__`.
- **Empty test run fails CI.** pytest exits with code 5 when it collects no tests ([pytest exit codes]), so the workflow must not merge before step 3 has real tests.
- **ID entry, decided 2026-10-31 (D5).** `id` is a required `int` and a task never assigns its own ID. `add` computes highest + 1 and passes it in (M3), so every M1 test passes an ID such as 1.
- **One "now", decided 2026-10-31 in review of PR #23 (audit finding G13).** A new task shares a single clock reading across its four timestamps through a private sentinel default, so the fields stay typed `datetime`.
- **`DONE` and its date, decided 2026-10-31 by the project owner.** A `DONE` task always has a date completed, defaulting to the moment it was marked done, and a date passed in cannot be in the future. M4's sort no longer has to cope with a `DONE` task that has none (audit finding G9). See the entry below.
- **Known limit for M5.** The model validates at construction. Assigning `task.name = ""` later skips the check, so `update` must re-validate.
- **`uv.lock` overlap.** `uv add --dev` rewrites `uv.lock`, and Dependabot PR #18 (base `main`) also changes it. Expect a possible conflict when `develop` is promoted to `main`.
- **Tests badge starts empty.** The Lint badge points at `main`, so the Tests badge will probably show no status until the workflow has run there (unverified). Merge it anyway; check it after the next promotion.
- **Scope held back.** `description` is a plain field with a default. Whether `add` and `update` expose it waits for M3 and M5, as Q3 did for `start` and `stop`.

## [2026-10-31] Feature: DONE date and one date form

**Objective:**
Apply three decisions from the project owner on 2026-10-31. A `DONE` task always has a date completed, defaulting to the moment it is created or marked done. A date completed that is passed in cannot be in the future. Every datetime is held in one form, whatever way it is passed in.
This answers the open half of the review thread on `task.py` line 21 of PR #23 and audit finding G9. Model only: no CLI and no storage.

**Approach:**
Test-first on `feature/task-model`, in this order, one commit each.

1. Normalize every datetime field. An ISO 8601 string, a `date`, or a `datetime` all become a naive `datetime` with whole seconds, so `isoformat()` always reads `YYYY-MM-DDTHH:MM:SS`. A bare date is midnight (Q6).
2. A `DONE` task with no date completed gets the shared clock reading. A date completed later than that reading raises `ValueError`.
3. Update `README.md`, the plan (Q4, D6, M1), and issue #5.

**Tests:**

- Equivalent inputs (`"2026-11-02"`, `"2026-11-02T00:00:00"`, `"2026-11-02 00:00:00"`, a `date`, a `datetime` with microseconds) give the same `due`, and `isoformat()` reads `2026-11-02T00:00:00`.
- Default timestamps carry no microseconds.
- An invalid string, a string with a UTC offset, or a value of another type raises `ValueError` that names the field.
- `Task(status=DONE)` has a date completed equal to `created`; a task that is not `DONE` has none.
- A past date completed is kept, a future one raises `ValueError`, and `datetime.now()` itself is accepted.

**Risks & Trade-offs:**

- Dropping microseconds changes values silently. That is harmless for a task list, and it keeps the M2 round trip exact when dates are saved at whole seconds.
- The model cannot tell "marked done now" from "loaded from a file", so a hand-edited `DONE` record with no date gets the load time. M2's loader must check the raw record if that matters.
- Strings and dates are accepted next to `datetime`, as labels are accepted for the enums. The field types stay `datetime`.
- Only the date completed is checked against the future. A due date may be in the future, and no other field was asked about.

## [2026-10-31] Feature: system-stamped created and updated, and a consistent timeline

**Objective:**
Apply two decisions from the project owner on 2026-10-31. `created` and `updated` are always the moment the task was created or updated and are never set by the user. A task's `start` is never before its `created`, and its `stop` is never after its date completed. Model only: no CLI and no storage.

**Approach:**
Test-first on `feature/task-model`, in this order, one commit each.

1. `created` and `updated` stop being constructor arguments. The model sets both to the shared clock reading when the task is built. The M2 loader restores stored values through a deliberate `Task.restore()`, which M2 adds; M5's `update` stamps `updated` through the model.
2. `start` before `created` raises `ValueError`. `stop` after the date completed raises `ValueError`. A done task's default `stop` is its date completed, so a past date completed does not collide with a default of "now".
3. Update `README.md`, the plan (M1 and M2), and issues #5 and #6.
4. Amended the same day by the owner: the full timeline, `created <= start <= stop <= date completed`. This adds `stop` not before `start` or `created`, and `start` not after `stop` or the date completed. A new task can then only be done at the moment it is created, so step 2's done-task default for `stop` can never differ from "now" and is removed.
   The default `stop` becomes the later of now and `start`, so a planned future `start` does not collide with it.

**Tests:**

- Passing `created` or `updated` raises `TypeError`.
- A new task has `created`, `updated`, and `start` equal to the one clock reading.
- A `start` before `created` raises `ValueError` naming the field; a later `start` is kept.
- A `stop` after the date completed raises `ValueError`; a `stop` equal to it is accepted; a task that is not done has no limit on `stop`.
- A done task given a past date completed has that date as its default `stop`.

**Risks & Trade-offs:**

- Without a constructor path for `created` and `updated`, the M2 round trip needs `Task.restore()`. That is deliberate, but M2 must now build it, and the plan says so.
- The full timeline makes a past date completed unreachable through the constructor, because `created` is always now. A new task can only be done now. Past dates matter for a task that already existed, so M2's `Task.restore()` and M5's `update` carry the tests for them.
- A planned future `start` needs `stop` to be at least that late, so the default `stop` follows `start`.
- A `start` after `created` is allowed, including a date in the future, because only "not before created" was asked.

## [2026-11-01] Feature: M2 Save and load

**Objective:**
Save a list of tasks to a JSON file and load it back unchanged, so M3 can build `add` and `list` on top. Covers issue #6 and the M2 section of `docs/implementation-plan.md`.
Produces `load(path)` (a list of tasks, empty when the file is missing), `save(tasks, path)` (atomic, creating parent directories), and `Task.restore()`, the one deliberate way to rebuild a task with its stored `created` and `updated`. No CLI yet. You write the tests and the code; this entry fixes the order and the traps.

**Approach:**
Branch `feature/task-storage` (from `develop`). One atomic commit per step, each with its own `SUMMARY.md` entry. New module `src/task_tracker/storage.py` with tests in `tests/test_storage.py`; the `Task.restore` tests go in `tests/test_task.py`. Standard library only, so `uv.lock` does not change.

1. Refactor while green: separate the stamping of `created` and `updated` from the validation in `Task.__post_init__`, so a second entry point can run the same rules. The existing tests are the safety net, so no new test. Commit: `refactor(task): separate stamping from validation`.
2. `Task.restore(...)`, test-first. It takes every field, including `created`, `updated`, `start`, and `stop`, and applies the constructor's rules with two differences: it never fills in a missing value (a stored record is complete), and the timeline is checked against the stored `created`, not the clock. Commit: `feat(task): add Task.restore for stored records`.
3. `load` of a missing file (`[]`, nothing created), then `save` and `load` together for the round trip, creating missing directories. The round trip needs `restore` because task 2 is `DONE` with a past date completed. Commit: `feat(storage): save and load tasks`.
4. `load` strictness: bad JSON, wrong shape, missing or unknown fields, a wrong `id` type, duplicate IDs. Every error names the file and the record. Commit: `feat(storage): reject a corrupt task file`.
5. Atomic `save`. Write the fails-partway test while `save` is still a plain write and watch it fail because the old contents are gone. Then write a temp file in the target's own directory and `os.replace` it over the target, removing the temp file on failure. Once green, break the atomic code on purpose and confirm the test goes red again. Commit: `feat(storage): write the task file atomically`.
6. Docs: tick the M2 boxes in the plan and issue #6, record the extra rules below in both, and add audit findings G2 and G3 to the plan (queued until PR #23 merged). Commit: `docs(plan): record the M2 rules`.
7. Open a PR into `develop`. Done when the tests pass locally and in CI, coverage on changed code is at least 80%, and the CI-version Python linters and the Markdown linters are clean locally.

**Tests:**
The seven Given/When/Then items are in the M2 section of the plan. In addition:

- `Task.restore` keeps the stored `created` and `updated`, accepts a past date completed (created 2026-10-10, completed 2026-10-15), and raises `ValueError` for each broken timeline link with its own message, as the constructor does.
- `Task.restore` raises `ValueError` when `updated` is before `created`, when a `DONE` record has no date completed (the constructor would fill in "now"; a stored record must not), and when a task that is not `DONE` has one.
- `Task.restore` turns ISO 8601 strings into the one datetime form, as the constructor does. The constructor still raises `TypeError` for `created=`.
- The fails-partway test makes the serializer write some output and then raise, and asserts that the old contents are unchanged and no temp file is left in the directory. A failure that raises before any byte is written passes against a plain write too (audit finding G2). A second test makes `os.replace` raise and checks the same two things.
- Corrupt file: `not json`, an empty file, JSON that is an object instead of a list, a list of non-objects, a record with a missing field, a record with an unknown field, an `id` that is a string or `true`, and two records with the same `id`. Each raises `ValueError` naming the file, and the file is unchanged.
- Saving `[]` writes a file that loads as `[]`.

**Risks & Trade-offs:**

- **Rules beyond the plan, proposed 2026-11-01 (veto any).** A stored record must be complete and internally consistent: `updated` not before `created`; a `DONE` record has a date completed; every field present; no unknown fields; `id` an `int` of 1 or more and not a `bool`; no null `created`, `updated`, `start`, or `stop`; unique IDs.
  Unknown fields are rejected, not ignored, because `save` rewrites the whole file (D1), so ignoring them would delete them on the next save.
  Changed on review of PR #25 (2026-11-01): a "not later than now" check on stored stamps was dropped. Naive local time (D6) means a clock set back an hour, a changed time zone, or a fixed clock would make a file that was valid when saved unloadable, and every command that loads first would be locked out of all tasks.
  The constructor still rejects a future date completed, as M1 did; a hand-edited far-future date on a stored task now loads.
- **`restore` shares the validation, decided 2026-11-01.** `__post_init__` is split into stamping and validation (step 1). `restore` builds the object without calling `__init__`, assigns the stored fields, and runs the same validation.
  Rejected: hidden `_created` and `_updated` init parameters, which reopen the back door M1 closed, and a second copy of the rules, which drifts apart when M5 changes one.
- **Conversion lives in `storage.py`, decided 2026-11-01.** Private `_to_record` and `_from_record` functions sit beside `save` and `load`, and the expected field names come from `dataclasses.fields(Task)` so a new field cannot be forgotten. Rejected for now: `Task.to_record()` and `Task.from_record()`, which make the model aware of its storage format. M8 revisits.
- **`restore` is a door.** The constructor stays closed to `created` and `updated` (M1 owner decision), so `restore` must not become a general way to skip validation. It runs the same checks and differs only in where the two stamps come from.
- **One error type.** `json.JSONDecodeError` and `UnicodeDecodeError` are `ValueError` subclasses ([JSONDecodeError]), and `Task` already raises `ValueError` for any bad field. The loader catches `ValueError`, adds the file path and the record position, and raises `ValueError`.
  M3's CLI then catches one type for a corrupt file and for `add ""`. A custom exception class waits until M3 needs to tell the cases apart. An `OSError` (unreadable file, a directory in the way) propagates.
- **Same directory for the temp file.** `os.replace` is atomic on success, but may fail when the source and target are on different filesystems ([os.replace]), so the temp file lives next to the target, not in the system temp directory.
- **Cleanup.** A failed write must remove its temp file. A process killed between creating the temp file and the replace leaves a stray temp file; `load` ignores it, but Git does not: the project list often lives in a repository, and `git add .` would pick up the hidden `.tasks.json.*.tmp` file.
  `README.md` documents the `.gitignore` pattern (review of PR #25, 2026-11-01). Rejected: deleting stale temporary files at the start of `save`, which could remove another process's file in the middle of its save and adds work to every save for a window of milliseconds.
- **No `fsync`.** Without `flush()` and `os.fsync()` before the replace, a power loss can still leave the old or an empty file ([os.fsync]). Accepted for a personal task list; mark it with a `# ponytail:` comment naming this ceiling and the upgrade path.
- **Permissions.** A temp file from `tempfile.mkstemp` is readable and writable only by its owner ([tempfile]), so `save` copies the mode of the file it replaces, and a new file stays owner-only (review of PR #25). An atomic save needs write permission on the directory, where a plain write needs it only on the file; that comes with replacing by rename.
- **Lost updates.** Two processes that load, change, and save at once: the last save wins. No lock, because this is a single-user CLI.
- **Encoding.** Read and write with an explicit `encoding="utf-8"` so the file does not depend on the machine's locale. `json.dump` uses `ensure_ascii=False`, so non-ASCII text stays readable in the file; text that cannot be encoded fails the save and keeps the old file.
- **Review of PR #25, decided 2026-11-01.** All eleven threads were accepted, some in part:
  `restore` takes a record and reads the field list from the dataclass; a missing or unknown field is a `ValueError` raised by `Task`. It first took keyword arguments (`restore(**record)`); the second review of PR #26 made it one mapping argument (`restore(record)`), so a stored key cannot collide with a parameter.
  Null stamps and an `id` below 1 are rejected. `save` runs every record through the same rules as `load` before it creates a directory or a temporary file, so it cannot replace the last good file with one `load` rejects.
  `save` follows a symbolic link, keeps an existing file's mode, writes UTF-8 text and whole-second dates. No upper bound on `id`: integers are unbounded and the JSON parser already raises `ValueError` past 4300 digits.
- **Scope held back.** No version field in the file (D5 kept a bare list), no ID assignment (M3), no sorting (M3 and M4). M8 revisits where the task-to-data conversion lives.

## [2026-11-01] Feature: M3 First slice, add and list

**Objective:**
Make `uv run task-tracker add "Buy milk"` and `uv run task-tracker list` work end-to-end against `./tasks.json` in the current directory, so the first real command exists before the other five. Covers issue #7 and the M3 section of `docs/implementation-plan.md`. Features 3 and 5 of `README.md`, project-level list only: `--dir` and `--global` arrive in M7.

**Approach:**
Branch `feature/add-and-list` (from `develop`). Test-first, one atomic commit per step, each with its own `SUMMARY.md` entry. New module `src/task_tracker/cli.py` with tests in `tests/test_cli.py`. `main(argv)` moves out of `__init__.py`, which reexports it so the `task_tracker:main` entry point is unchanged. Standard library only, so `uv.lock` does not change.

1. `add`: parse with argparse subcommands, take the next ID from the stored tasks, save, and print the new ID. Commit: `feat(cli): add the add command`.
2. `list`: current tasks only, sorted by due date (undated last), then priority rank, then ID. Commit: `feat(cli): add the list command`.
3. Bad input and failures: a one-line error and a nonzero exit instead of a traceback. Commit: `feat(cli): report errors without a traceback`.
4. Docs: tick the M3 boxes in the plan and issue #7 and record the decisions below in both. Commit: `docs(plan): record the M3 decisions`.
5. Done when the tests pass locally, coverage on changed code is at least 80%, the CI-version linters are clean locally, and the two commands work in a scratch directory. Pushing and opening the PR into `develop` wait for the project owner.

**Tests:**
The nine Given/When/Then items are in the M3 section of the plan. In addition:

- `add` takes ID highest + 1, not the count: with stored IDs 1 and 5 the new task is 6 (D5).
- Two current tasks with the same due date and priority list the lower ID first, even when the file holds them in the other order.
- `list` with nothing current prints a message that names the file it read (D2) and exits 0.
- A directory where `tasks.json` should be gives a one-line error and a nonzero exit, not a traceback (the `OSError` that M2 left for the CLI).
- A corrupt file leaves `add` without a new task and the file unchanged.

**Risks & Trade-offs:**

- **Exit codes, decided 2026-11-01.** 2 for a bad option value, which argparse reports itself (an unknown priority, an unparsable `--due`). 1 for everything else that goes wrong at runtime: a blank name, a corrupt file, an unreadable file. Both print one error line on standard error and never a traceback. The plan only requires nonzero for the second group.
  A reader that closes the pipe early also ends with 1, quietly, and a failed write of the output prints `cannot write the output` and returns 1 (PR #26 review).
- **One `except` in `main`, decided 2026-11-01.** It catches `ValueError` (from `Task` and `load`) and `OSError` and prints `task-tracker: error: <message>`. M2 already made every corrupt-file failure a `ValueError` naming the file, so no custom exception class is needed yet.
- **`--due` is read by `_due`, a converter around `datetime.fromisoformat`.** A malformed value exits 2 as the plan says. A value with a UTC offset also exits 2: it parses, but D6 stores local time only. Changed 2026-11-01 in the review of PR #26; it first exited 1 from `Task`, with a message that did not name the flag.
  The converter first repeated the naive-time rule that `Task` enforces. In the second review round it started to call `as_naive_datetime`, the helper `Task` uses, so the rule (D6) lives in one place and the converter only translates the error.
- **Priority rank comes from the enum's definition order** (`CRITICAL` first), not from the string value, which sorts `MEDIUM` after `LOW` (Review Focus 1). A test pins the order, so reordering the enum fails loudly.
- **Q3 and `description`, decided 2026-11-01.** `add` does not set `start`, `stop`, or `description`, and `list` does not show `start` or `stop`: they stay plain fields with their defaults until a milestone needs them. Cheap to add later; each would need a short flag the options table does not assign yet.
- **List line.** One line per task: ID, status, priority, due date (`-` when there is none), name. No header, no color. Every datetime prints through `isoformat()`, the form M2 stores.
- **Where the rules live.** "Highest ID + 1" and the sort key are private functions in `cli.py`. M4 reuses the sort key for the first half of `list --all`. M8 revisits the module layout.
- **Known limit.** Two processes running `add` at once can both read the same list, so the second save replaces the first: a task is lost, and both took the same ID. No lock, as in M2; tracked in #27.

## [2026-11-01] Fix: PR #26 review

**Objective:**
Answer the eleven inline comments on PR #26 (M3, `add` and `list`). Each claim was reproduced in a scratch directory before it was triaged. Eight are fixed, #5 is fixed in part, and #6 and #8 are answered with a reason.

**Approach:**
Same branch, `feature/add-and-list`. Test-first, one atomic commit per comment, each with its own `SUMMARY.md` entry. The tests are written and seen failing before the code that passes them.

1. #1, a corrupt file can still end in a traceback: `Task.restore` takes `cls` positionally only, so a record with a `cls` key is an unknown field. `RecursionError` from a deeply nested file becomes the `ValueError` that names the file. Commit: `fix(storage): turn every corrupt-file shape into a ValueError`.
2. #4, the priority error lists the valid values: drop `type=Priority`, keep `choices` as plain strings, and let `Task` normalize. Commit: `fix(cli): list the valid priorities in the error`.
3. #7, three untested behaviors: a timed `--due`, a bare `task-tracker`, and a UTC-offset `--due`. The first two pass at once, so they are mutation-checked. Commit: `test(cli): pin a timed due date and the missing command`.
4. #5, one converter for `--due` that names the flag and the format, and sends an offset to exit 2. Commit: `fix(cli): report every bad due date as one exit 2 error`.
5. #2 (names `save` cannot write): `Task` rejects text that UTF-8 cannot hold, in the name and the description. Commit: `fix(task): reject text that UTF-8 cannot hold`.
6. #2 (output failures): the commands return their lines and `main` prints them outside the `try`. A closed pipe exits quietly; any other write failure has its own message. Commit: `fix(cli): keep output failures out of the data-error path`.
7. #3, control characters in a name: escape them, and anything standard output cannot encode, as the line is printed. Commit: `fix(cli): escape control characters and unencodable text on output`.
8. #6 wording, the M3 decisions, and `README.md`: `docs(plan): record the PR #26 review changes`.
9. #9, #10, #11: restamp the M3 `SUMMARY.md` entries with their commit times, update the project `CLAUDE.md`, and ignore `tasks.json` and its temp files.
10. Done when the tests pass locally, coverage is at least 80%, the CI-version linters are clean, and every reply is posted. Pushing waits until the last commit; threads that were fixed are resolved after the push.

**Tests:**

- A record with a `cls` key, and a file nested 200,000 deep, each give the one-line error from `list` and `add` and leave the file alone.
- A wrong `--priority` names all four valid values on the error line. A bad `--due` names the flag and the format and exits 2, for a malformed date and for a UTC offset.
- A real pipeline closed early (`list | head -1` over 3,000 tasks) writes nothing to standard error. A write that fails reports "cannot write the output" and leaves the stored task in place.
- A name with a lone surrogate is rejected by `Task` and by `load`, naming the record. A name with a newline or an escape sequence prints on one line as escapes. A task named with an accented letter and a symbol prints both as escapes (`\xeb`, `\u2615`) when standard output is ASCII.

**Risks & Trade-offs:**

- **Offset `--due` now exits 2, decided 2026-11-01.** The converter first repeated the one-line naive-time rule that `Task` enforces (D6), at the cost of two places to change. The second review round removed that cost: it calls `as_naive_datetime` now, and the gain is one rule and one exit code for every bad `--due`.
- **A superset of ISO 8601 is still accepted** (`20261102`, week dates, fractional seconds that are truncated). Rejected: a stricter parser, which would be a second spec to keep in step with `fromisoformat`.
- **Control characters are escaped on output, not rejected by `Task`.** One such name in a shared file would otherwise make the whole list unloadable. A literal backslash followed by `n` prints the same as an escaped newline.
- **Surrogates are rejected by `Task`**, so a file that holds one is now a corrupt file naming its record, where `list` used to abort partway.
- **Concurrent `add` can lose a task, not only an ID.** The wording is corrected in this plan, `README.md`, and the PR. The lock is deferred to its own issue: `fcntl` is Unix-only and an `O_EXCL` lockfile goes stale after a crash.
- **#8, the subject of `0e0d554`, is not reworded.** That needs a force-push, which this work never does, and the merge commit keeps the subject in history. The missing `SUMMARY.md` entry is recorded in the `.gitignore` commit.

## [2026-11-07] Fix: PR #26 review, second round

**Objective:**
Answer nine more inline comments on PR #26, from a second code review, run after the first round was pushed. Each claim was reproduced before it was triaged: the exit code 120, the traceback with a closed standard output, the escape sequence in an error line, the bidirectional controls, and the 16.7 ms against 0.9 ms.
All nine are fixed. #7 (`Task.restore` taking a mapping) was first planned as an answer with a reason, but the main reason I gave for it was wrong (see step 10 and the last risk), so it is fixed as well.

**Approach:**
Same branch, `feature/add-and-list`. Test-first, one atomic commit per comment, each with its own `SUMMARY.md` entry.

1. `#9` (test helper): the child-process helper becomes a context manager, which removes the pylint suppression that had no reason. Commit: `test(cli): start child processes through one context manager`.
2. `#1`: one `_discard_stdout` helper, used by the broken-pipe and the other write-failure branches, so the exit-time flush cannot fail again (exit 120). Commit: `fix(cli): discard standard output after any failed write`.
3. `#2`: a closed standard output (`sys.stdout is None`) exits 0 without a traceback. Commit: `fix(cli): say nothing when standard output is closed`.
4. `#3`: the error line goes through the same escaping as the output, in one `_say` used for both streams. Commit: `fix(cli): escape the error line like the output`.
5. `#5`: one compiled regular expression replaces the per-character category lookup, with the same behavior. Commit: `refactor(cli): escape with one regular expression`.
6. `#4`: the bidirectional controls are escaped too. Commit: `fix(cli): escape bidirectional controls`.
7. `#6`: `--due` calls the model's date rule instead of repeating it. Commit: `refactor(cli): read --due with the model's date rule`.
8. `#8`: an unencodable name is tested through `main`. Commit: `test(cli): pin the unencodable name at the command line`.
9. Docs: the plan, `README.md`, and this entry record the changes. Commit: `docs(plan): record the second round of PR #26 review changes`.
10. `#7`: `Task.restore` takes one mapping, not keyword arguments, so no stored key can collide with a parameter and the positional-only `/` is not needed. Commit: `refactor(task): restore takes one record`.

**Tests:**

- A child whose standard output is a read-only descriptor gets one stderr line and exit 1 from `list` and `add`, and the task stays saved. A child started with descriptor 1 closed exits 0 with an empty stderr.
- A stored record with a key that holds an escape character and a newline gives a one-line error with no raw escape character.
- A name with U+202E, U+2066, U+200E, or U+061C prints as escapes, and U+200D and U+3000 still print as text.
- `main(["add", "bad \udcff"])` exits 1 with `UTF-8` in the one-line error, and writes nothing.

**Risks & Trade-offs:**

- **Coverage of the failure branches is measured in child processes**, so pytest-cov does not count them. The in-process figure for `cli.py` drops; the tests still fail when the branch breaks, which the deliberate breaks show.
- **`as_naive_datetime` becomes public.** It was private to `task.py`. The gain is that the naive-time rule of D6 lives in one place; the docs that called the repetition a cost are corrected.
- **U+061C is escaped although the comment did not list it.** It is the third Unicode bidirectional mark, next to U+200E and U+200F, and leaving it would make the rule incoherent. U+200D and U+3000 stay text.
- **#7 was first not going to change, and does.** I planned to answer it with a reason, and the main reason was that a mapping argument would reverse an earlier decision. That was a mistake in my reading of the history:
  the commit that made `restore` take `**record` (`db9f244`, from the review of PR #25) did it so that the dataclass is the one list of fields, and a mapping keeps that exactly. What remains against the change is churn, 20 call sites in the tests, which is mechanical and checked by the type checker;
  for it, the whole class of key-against-parameter collisions goes away and so does the `/` special case.

## [2026-11-07] Feature: M4 List all

**Objective:**
Make `uv run task-tracker list --all` (short `-a`) show every task: the current ones first in the M3 order, then the completed ones by date completed, oldest first. Covers issue #8 and the M4 section of `docs/implementation-plan.md`. Feature 4 of `README.md`, project-level list only: `--dir` and `--global` arrive in M7.
This entry fixes the order and the traps.

**Approach:**
Branch `feature/list-all` (from `develop`, after M3 merged as PR #26). Test-first, one atomic commit per step, each with its own `SUMMARY.md` entry. The change stays in `src/task_tracker/cli.py` and `tests/test_cli.py`. Standard library only, so `uv.lock` does not change. `_current_order` stays as it is, and the M3 tests are its safety net.

1. `--all` on the `list` subparser (`action="store_true"`, `dest="include_done"`). Red: `list --all` exits 2 because argparse does not know the flag. Green: the current tasks in `_current_order`, then the done tasks by date completed, then ID. Commit: `feat(cli): add list --all`.
2. `-a`, the short form from the options table. Red: `list -a` exits 2. Commit: `feat(cli): add the -a short flag for list --all`.
3. The empty case: `list --all` over a missing or empty file says `No tasks in <path>`, and plain `list` keeps `No current tasks in <path>`. Commit: `feat(cli): say no tasks when list --all finds none`.
4. Docs: tick the M4 boxes in the plan and issue #8, record the decisions below in both, and update the project state in `CLAUDE.md` (features 3, 4, and 5 exist). Commit: `docs(plan): record the M4 decisions`.
5. Done when the tests pass locally, coverage on changed code is at least 80%, the CI-version linters and the Markdown linters are clean locally, and `list --all` works in a scratch directory. Pushing and opening the PR into `develop` wait for the project owner.

**Tests:**
The two Given/When/Then items are in the M4 section of the plan. In addition:

- Build the done tasks with `Task.restore` and a full record, not the constructor. The constructor stamps `created` with the clock and rejects a date completed before it, so a task completed on 2026-10-10 cannot be built that way (the same trap as M2 step 3). The record must also keep `created <= start <= stop <= date_completed`, so all four sit before 2026-10-05.
- The done half orders by date completed, not by ID. With A to E at IDs 1 to 5 and F at ID 6, F (completed first) must come before D (ID 4); an ID order would give D, F and fail.
- Two done tasks with the same date completed list the lower ID first, even when the file holds them the other way round (the M3 tie rule).
- A done task with the earliest due date still comes after every current task.
- `list -a` and `list --all` print the same output, and both equal the expected order.
- Plain `list` still leaves the done tasks out. A file with only done tasks lists them under `--all`, and plain `list` still says `No current tasks in <path>`.
- A corrupt list file gives the same one-line error and exit 1 under `--all`; add `["list", "--all"]` to the existing parametrized case.

**Risks & Trade-offs:**

- **Sort key of the done half, decided 2026-11-07.** `(date_completed, id)`: the same "ID settles ties" rule as M3, so the order never depends on how the file was written. The half is only the `DONE` tasks, so none of them lacks a date completed.
  Rejected: sorting the done half by the M3 key (due date, priority, ID). It would give one key for both halves, but it contradicts `README.md` feature 4 and issue #8, most done tasks have no due date and would fall to priority (meaningless for finished work) and ID (creation order), and nothing would read `date_completed`.
- **Typing of that key, decided 2026-11-07 and changed the same day in the review of PR #28.** `Task` guarantees that a `DONE` task has a date completed (the constructor fills it in, `restore` and `load` reject a record without one), but the field's type is `datetime | None`, so pyright rejects the bare comparison.
  The key first used `assert task.date_completed is not None`, which adds no branch. It now raises `ValueError("task <id> is DONE but has no date completed")`, which `main` already turns into one error line and exit 1. The owner chose it after the review showed what the assert does under `python -O` (see the risks of the review entry).
  Rejected: the `datetime.max` stand-in from `_current_order`, which is dead code here and would quietly sort a broken record last. The exception is the same in every mode; the cost is a branch that real data cannot reach, covered by a test that hands the command a broken task directly because `load` refuses to build one.
- **The list line stays as M3 made it, decided 2026-11-07.** It shows the due date, not the date completed, so a reader cannot see why F precedes D. Rejected for now: a completed column under `--all` (two line formats depending on a flag) and in every list (it changes a format that tests pin, and plain `list` would carry a column that is always empty). Cheap to add later.
- **Empty wording, decided 2026-11-07.** `No current tasks in <path>` is wrong under `--all`, where done tasks count, so `--all` says `No tasks in <path>` and plain `list` keeps its message. Rejected: one message for both, which would mislead under `--all`, and a hint at `--all` in plain `list`, which is behavior the spec never asked for.
- **No header or divider between the halves** (M3: no header, one line per task). The status column tells them apart. A divider would break "one line per task" for anyone who parses the output.
- **Flag name in the code, decided 2026-11-07.** argparse derives `dest` from the first long option string ([argparse dest]), so `--all` would become `args.all`. The flag gets `dest="include_done"`, which says what it does where `_list` branches on it and does not read like the built-in `all()`. The cost is one keyword argument, and a name that differs from the flag text.
- **Clock changes.** Date completed is naive local time (D6), so a clock set back could reorder tasks completed in the repeated hour. Accepted, as in M2.
- **Scope held back.** No filtering beyond `--all`, no `--dir` or `--global` (M7), and no change to the layout of `cli.py` (M8).

## [2026-11-07] Fix: PR #28 review

**Objective:**
Answer the six inline comments and the one PR-level comment on PR #28 (M4, `list --all`). Each claim was checked first: the stale top-level help, the behavior of the assert under `python -O`, the `stored()` call that would build a done record, and the gap in the done-order tests.
Five are fixed (#1, #3, #5, #6, and the PR-level `README.md` comment). Two are fixed in part and answered with a reason for the rest (#2 and #4), so those two threads stay open for the reviewer.

**Approach:**
Same branch, `feature/list-all`. Test-first where behavior changes, one atomic commit per comment, each with its own `SUMMARY.md` entry. Pushing waits until the last commit; fixed threads are resolved after the push.

1. #1, the top-level help: red test that `task-tracker --help` names `--all`; green: the help text for `list`. Commit: `fix(cli): name --all in the help for list`.
2. #3, one message built once: a `scope` word picks `tasks` or `current tasks`. The output is the same, so the existing empty-list tests are the safety net, and a swapped wording must fail them. Commit: `refactor(cli): build the empty-list message once`.
3. #4, the third copy of the record: `_done` takes its fields from `asdict(Task(...))` and overrides only what a done task changes. Commit: `test(cli): take the done record's fields from Task`.
4. #5, the full timestamp: two done tasks completed on one day, the lower ID later in the day. Passing at once, so it is mutation-checked: cutting the key to the day must fail it. Commit: `test(cli): pin that the done half sorts on the full timestamp`.
5. #2, the claim about `python -O`, corrected in this file, in `SUMMARY.md`, and in the PR description. Commit: `docs(plan): correct what python -O does to the done-order assert`.
6. PR-level comment, `README.md`: the Commands section documents `list --all`, `-a`, the empty message, and the done half's order. Commit: `docs(readme): document list --all`.
7. #6, issue #8 and stale statements: issue #8 gains the five extra items and the three decisions (a change on GitHub), and the two statements in the 13:03 `SUMMARY.md` entry that the review made false are corrected. Commit: `docs(summary): correct two statements the review made stale`.
8. #2, the assert, decided by the owner after the review: a `ValueError` replaces it, so a DONE task without a date completed gives the one-line error and exit 1 in every mode. Red first: the command is handed such a task and fails with a bare `AssertionError`. Commit: `fix(cli): fail loudly on a done task without a date completed`.

**Tests:**

- Top-level `--help` names `--all` next to `list`.
- Two done tasks completed on the same day, the lower ID at 17:00 and the higher at 09:00, list the 09:00 one first. A mutant that cuts the key to `.date()` fails it.
- The empty-list wording for `list` and `list --all` is covered by the existing tests; a mutant that swaps the two words fails them.
- A DONE task with no date completed, handed to `list --all` directly because `load` refuses it, gives one error line naming the task and exit 1. A version of the branch that returns instead of raising fails it.

**Risks & Trade-offs:**

- **The `python -O` claim was wrong, found 2026-11-07.** I wrote that without the assert the comparison "fails with a `TypeError`, still loudly". Run under `python -O`, one DONE task with no date completed sorts without error, two sort by ID, and only a mix with a good one raises.
  The decision to use the assert was made with that sentence among its pros and cons, so the owner was asked again with the corrected facts and chose the `ValueError` (step 8). Run under `python -O` with the asserts confirmed stripped, a broken task now gives the one-line error and exit 1.
  The guarantee is still `Task._validate`, which runs on construction and in `restore`, so on every `load`; a broken record cannot reach `_done_order` today. The `ValueError` says so by itself in every mode if that rule is ever broken.
- **No accessor or narrower type on `Task` for `date_completed`, declined in part of #2.** There is one consumer. `update` writes the field and `delete` does not read it. A typed accessor changes the M1 model for one caller and is decided against on 2026-11-07; M8 revisits the layout. Rejected for now, not forever: a second reader of the field is the point to reopen it.
- **`stored()` is not moved into a shared module, declined in part of #4.** The call the comment suggests cannot build these records: `stored()` has `created` on 2026-10-10 at 09:00, after the dates completed here, and `restore` refuses a date completed before `created`. Making it work overrides nine of eleven fields. Moving it also edits the M1 tests, outside this diff.
  What is fixed is the new code's copy: `_done` takes the field list from the dataclass. The older copies in `test_task.py` and `test_storage.py` remain.
- **Scope held back.** No change to `Task`, no change to the older tests, no new `tests/` helper module.

[argparse dest]: https://docs.python.org/3/library/argparse.html#dest
[dataclasses]: https://docs.python.org/3/library/dataclasses.html#mutable-default-values
[pytest exit codes]: https://docs.pytest.org/en/stable/reference/exit-codes.html
[JSONDecodeError]: https://docs.python.org/3/library/json.html#json.JSONDecodeError
[os.replace]: https://docs.python.org/3/library/os.html#os.replace
[os.fsync]: https://docs.python.org/3/library/os.html#os.fsync
[tempfile]: https://docs.python.org/3/library/tempfile.html#tempfile.mkstemp

## [2026-11-07] Feature: M5 Update

**Objective:**
Make `uv run task-tracker update ID [options]` change a stored task: its name, priority, status, and due date. Covers issue #9 and the M5 section of `docs/implementation-plan.md`. Feature 6 of `README.md`, project-level list only: `--dir` and `--global` arrive in M7.
This entry records the four decisions the "Think about" paragraph asked for, so the code steps have nothing left to decide.

**Approach:**
Branch `feature/update-task` (from `develop`, after M4 merged as PR #28). Test-first, one atomic commit per step, each with its own `SUMMARY.md` entry. Standard library only, so `uv.lock` does not change.

1. The model rule: `Task.update(...)` in `src/task_tracker/task.py`. It takes keyword-only `name`, `priority`, `status`, and `due`, each defaulting to a not-given marker (the same idea as `_UNSET`), because `due=None` has to mean "clear it".
   It reads `_now()` once, sets `updated` to the later of that reading and the stored value, only when something changed, sets date completed to it when the status becomes `DONE`, clears date completed when the status leaves `DONE` (Q4), and runs `_normalize` and `_validate` so every rule the constructor has still holds. If a rule fails, the task is left as it was.
   It has no parameter for `id`, `created`, `updated`, `description`, `start`, or `stop`. Commit: `feat(task): add Task.update`.
2. The command: `update ID` with `--name`/`-n`, `--priority`/`-p`, `--status`/`-s`, `--due`/`-D`, and `--clear-due`/`-C`. `--due` and `--clear-due` are mutually exclusive in argparse (exit 2). `ID` is an `int` argument. Red: `update 1 --name x` exits 2 because argparse does not know the command.
   Green: load, find the task, call `Task.update`, save, print `Updated task 1: <name>`, or `No change to task 1: <name>` without saving when nothing changed (added in the PR #29 review). Commit: `feat(cli): add the update command`.
3. The errors: no task with that ID, and `update 1` with no option, both raise `ValueError` and so reach the existing one-line error and exit 1 in `main`. The file is byte-for-byte unchanged in both. Commit: `feat(cli): refuse an update that names no task or no change`.
4. Docs: tick the M5 boxes in the plan and issue #9, record the decisions below in both, add the `update` command and the lost-write note to `README.md`, and update the project state in `CLAUDE.md` (features 3 to 6 exist). Commit: `docs(plan): record the M5 decisions`.
5. Done when the tests pass locally, coverage on changed code is at least 80%, the CI-version linters, the Markdown linters, and codespell are clean locally, and `update` works in a scratch directory. Pushing the code and opening the PR into `develop` wait for the project owner.

**Tests:**
The six Given/When/Then items are in the M5 section of the plan. In addition:

- Build task 1 with `Task.restore` and a full record (created and updated 2026-10-01 09:00), not the constructor, because the constructor stamps `created` with the clock. A DONE task for the reopen case needs a date completed after its `stop`, so all of `created <= start <= stop <= date_completed` hold.
- `updated` moves only when something changed. `update 1 --priority LOW` on a `LOW` task leaves `updated` as it was.
- `--status DONE` on a task that is already `DONE` keeps the original date completed.
- `--status IN_PROGRESS` on a `DONE` task clears date completed, the same as `TO_DO` (Q4).
- `--clear-due` sets `due` to `None`; `--due 2026-12-01` sets it to midnight; both together exit 2.
- A bad option value exits 2 and a rejected change exits 1, each with the file unchanged. A blank `--name` is the model's error, and the file is unchanged.
- `Task.update` called with `id`, `created`, `start`, `stop`, or `description` raises `TypeError`, so a caller cannot change them. A failed update leaves the task as it was, field by field, including `updated`.
- `update 1 -n ... -p HIGH` leaves the same file as the long forms.
- Every record other than task 1 is identical before and after.

**Risks & Trade-offs:**

- **Where the rule lives, decided 2026-11-07.** `Task.update()`. The rule sits beside `_now` and `_validate`, the CLI stays thin, and the model is testable without argparse. Cost: the first method on `Task` that changes a task that already exists, and a not-given marker so that `due=None` can mean "clear".
  Rejected: the command assigning fields itself. It would need `_now` and `_validate`, or a copy of them, and the status and date completed rule would have to move out of the CLI again in M8.
- **Clearing `due`, decided 2026-11-07.** `--clear-due` (`-C`), exclusive with `--due`. Explicit, and argparse rejects a contradictory command. Cost: a second flag with a short form and a `README.md` options row.
  Rejected: `--due none`, a reserved word that `_due` would have to special-case and that makes a bad-date message harder to word.
- **`update 1` with no option, decided 2026-11-07.** An error naming the options, exit 1, file unchanged. It catches a forgotten or mistyped flag (Review Focus 4). Cost: a script that passes only the fields it has needs its own guard.
  Rejected: a silent no-op, which would make a typo that drops every flag look like success.
- **`start` and `stop`, Q3, decided 2026-11-07.** `update` cannot set them. `add` does not, `list` does not show them, and settable timeline fields would pull the four-link ordering rule into the CLI. They stay model-only until a milestone gives them a use.
- **Defaults taken, 2026-11-07, not separately confirmed.** The short form `-C`. A value equal to the current one changes nothing, `updated` included, because `README.md` says `updated` moves each time the task changes. `DONE` to `DONE` keeps its date completed. `description` is not settable, as in `add`.
- **A clock behind the stored time, found in step 1 and changed in the PR #29 review.** Naive local time (D6) can move back between two commands: a time zone change, or a daylight saving fall-back.
  Step 1 refused such an update with `updated must not be before created` or `stop must not be after the date completed`, and `add` followed by a time zone change makes a task that does it, so the earlier claim that no command could make one was wrong.
- **Same-second updates.** `updated` has whole seconds, so two updates in one second leave the same value. Accepted, as for `created`.
- **Clock set back, decided 2026-11-07.** `updated` is the later of the clock and the stored `updated`, and a date completed given by reaching `DONE` is the later of the clock and `stop`. An update never fails because of the clock, and the timeline holds. Cost: a `DONE` task can hold a date completed later than the clock, as `load` already allows.
- **Lost writes.** `update` reads and rewrites the whole file, so a concurrent `add` or `update` can lose a change, as #27 describes for `add`. No lock, as in M2.
- **Scope held back.** No `--description`, `--start`, `--stop`, no change to the layout of `cli.py` (M8), and no `--dir` or `--global` (M7).

## [2026-11-07] Fix: PR #29 review

**Objective:**
Answer the eight inline comments on PR #29 (M5, `update`). Each claim was checked first. Six were reproduced in a scratch directory with the command, and two were confirmed from the source and the tests. Six are fixed (#1, #2, #3, #4, #6, #8). Two are fixed in part and answered with a reason for the rest (#5 and #7), so those two threads stay open for the reviewer.

**Approach:**
One test-first commit per comment on `feature/update-task`, each with its own `SUMMARY.md` entry, in this order:

1. #4: the test that reads the real clock gets `fixed_clock` and asserts `updated`. Red: it fails against the real clock.
2. #1: `Task.update` stamps `updated` as `max(now, the stored updated)`, and a new date completed as `max(now, stop)`. Red: a task created "in the future" (a time zone change) cannot be updated.
3. #2: `Task.update` returns whether it changed anything, and `_update` skips `save` and prints `No change to task N: NAME` when it did not. Red: a hand-formatted file is rewritten.
4. #3: a `_task_id` converter (ASCII digits, at least 1) for the `ID` argument, so every other form exits 2.
5. #6: `help=` on every `update` option, with a test on the `-h` output.
6. #7 (the part agreed): a shared `_PRIORITIES` list and one `--due` definition for `add` and `update`. Behavior is unchanged, so the existing tests are the safety net.
7. #5 (the part agreed): the comment in the `update` date test says what the test pins.
8. #8: `update` joins the corrupt-file cases, and a directory in place of the list is added for `update`.
9. Docs: `README.md` for the no-change output, the clock rule, and the ID rule; this entry; the plan.

**Tests:**

- #1: a task whose `created`, `updated`, `start`, and `stop` are later than the clock can be renamed, keeps its stored `updated`, and can be marked `DONE` with a date completed equal to its `stop`. A clock between `created` and the stored `updated` does not move `updated` backwards. The same through `main`.
  The model test that expected a refusal (`stop must not be after the date completed`) is replaced, because `update` can no longer produce a timeline error. The blank-name test still proves the rollback.
- #2: `update` returns `True` after a change and `False` after none. Through `main`, a file written with `indent=4` stays byte-identical and the output is `No change to task 1: Buy milk`. The old test only used a file `save` had written, so a rewrite gave the same bytes and it passed either way.
- #3: `+1`, `0_1`, an ID with spaces around it, the Arabic-Indic digit `١`, `-1`, `0`, `1.5`, and `one` each exit 2 and leave the file unchanged.
- #6: the `update -h` output describes `--clear-due` and the other options.
- #8: a corrupt file and a directory in place of the list each give exit 1, one error line, and an unchanged path.

**Risks & Trade-offs:**

- **#1: a clock behind the stored time, decided 2026-11-07.** `updated` never moves back, and a new date completed is never before `stop`. Before this, the strict rule made every `update` on such a task fail, naming `updated must not be before created`, and the only way out was to wait for the clock.
  Cost: a task marked `DONE` while the clock is behind its `stop` gets a date completed equal to that `stop`, which can be later than the clock. `load` already accepts such a date, and the "not in the future" rule is for a date a caller gives.
  This also corrects two earlier claims, in the plan for step 1 and in the PR text, that no command can make a task with a future `created`, `start`, or `stop`. `add` followed by a time zone change makes one.
- **#2: skipping the write, decided 2026-11-07.** `README.md` says a value the task already has "changes nothing", so the file is not written either. This also leaves out the lost-write window of #27 for a command that changed nothing. Rejected: only correcting the sentence in `README.md`, which keeps a rewrite and a misleading `Updated task` line.
  The output differs (`No change to task N: NAME`, exit 0) so a script can tell the two apart.
- **#3: what an ID is, decided 2026-11-07.** ASCII digits, at least 1. `+1` is refused too, though it is a whole number, because `int` accepts forms (`0_1`, a space, non-ASCII digits) that the file never holds, and one strict rule is easier to state than a list of the forms that happen to work. The same converter serves `delete` in M6.
- **#5, partly declined, decided 2026-11-07.** `Priority(args.priority)` and `Status(args.status)` in `_changes`, and a `TypedDict` for its result, are not added. `add` passes the checked strings the same way, `_build_parser` says why, and `Task` owns the conversion (a test pins it). `args` attributes are `Any`, so a `TypedDict` would check the keys and little else.
  The comment on the date test is wrong and is fixed.
- **#7, partly declined, decided 2026-11-07.** The test keeps its own copy of the "nothing to update" text on purpose: a test that imports the constant it checks cannot fail when the message is wrong. The message is not built from the parser, which would take more code than the five names it replaces.
  After #1, `_settle_date_completed` (clamps to `stop`) and `_fill_in_defaults` (a new task is held to the clock) no longer apply one rule, so they are not merged.
- **Scope held back.** No `--description`, `--start`, or `--stop`, and no change to the layout of `cli.py` (M8).

## [2026-11-07] Feature: M6 Delete

**Objective:**
Make `uv run task-tracker delete ID` remove a stored task, after a prompt that shows the task's ID and name. Covers issue #10 and the M6 section of `docs/implementation-plan.md`. Feature 7 of `README.md`, project-level list only: `--dir` and `--global` arrive in M7.
This entry records the answers to the "Think about" paragraph (what the prompt prints, what a script gets), so the code steps have nothing left to decide.

**Approach:**
Branch `feature/delete-task` (from `develop`, after M5 merged as PR #29). Test-first, one atomic commit per step, each with its own `SUMMARY.md` entry. Standard library only, so `uv.lock` does not change. No change to `Task` or `storage.py`: a delete is "load, drop one, save".

1. The command, with its prompt: `delete ID`, where `ID` uses the `_task_id` converter from M5. Load the list, find the task with `_find`, ask `Delete task 2: Buy milk? [y/N]` through `input`, drop the task on a yes, save, print `Deleted task 2: Buy milk`. On a no, print `Kept task 2: Buy milk` and do not write the file.
   The prompt comes with the command, never after it, so no commit deletes without asking. Red: `delete 2` exits 2 because argparse does not know the command. Covers plan boxes 1 and 4. Commit: `feat(cli): add the delete command`.
2. The refusals: no task with that ID (the prompt is never shown), and no way to answer (`input` raises). Both reach the existing one-line error and exit 1 in `main`, with the file unchanged. Commit: `feat(cli): refuse a delete that names no task or gets no answer`.
3. Read the list again after the answer. If the task is gone or has changed since it was shown, delete nothing and say so. Red: a patched `input` that rewrites the file while the prompt is open. Commit: `feat(cli): delete only the task that was confirmed`.
4. ID reuse (plan box 3). `add` already numbers by highest + 1, so this test passes at once. Show that it can fail with the gap case: make `add` number by count and watch `delete 2` then `add "New"` go red (a count gives 3, which collides with the stored task 3; highest + 1 gives 4), then restore it.
   `delete 3` then `add "New"` gives 3 under both rules, because two tasks remain and 2 + 1 = 3, so it cannot tell them apart; the test keeps it as plan box 3 and as documentation, and the gap case is the one that pins the rule. Commit: `test(cli): pin that a deleted highest ID is reused`.
5. Docs: tick the M6 boxes in the plan and issue #10, record the decisions below in both, add the `delete` command and its exit codes to `README.md`, and update the project state in `CLAUDE.md` (features 3 to 7 exist). Commit: `docs(plan): record the M6 decisions`.
6. Done when the tests pass locally, coverage on changed code is at least 80%, the CI-version linters, the Markdown linters, JSCPD, and codespell are clean locally, and `delete` works in a scratch directory. Pushing the code and opening the PR into `develop` wait for the project owner.

**Tests:**
The four Given/When/Then items are in the M6 section of the plan. In addition:

- The prompt passed to `input` holds the ID and the name. A name with a control character shows it as an escape, on one line, as in `list`.
- `y`, `Y`, `yes`, and `YES` (also with spaces around the answer) delete. `n`, `no`, the empty answer, `maybe`, and `yy` keep the task. One parametrized test, not two lists.
- A no leaves the file byte-for-byte as it was, proved with a hand-formatted file (`indent=4`) that a rewrite would change. The output is `Kept task 2: Buy milk` and the exit code is 0.
- `delete 99` never calls `input` (the patched `input` fails the test if it is called), exits 1, names 99 on stderr, and leaves the file unchanged.
- A bad ID (`0`, `-1`, `+1`, `1.5`, `one`) exits 2, never calls `input`, and leaves the file unchanged. Share the case list with the `update` test; do not paste a second copy (JSCPD, threshold 0).
- With no way to answer, exit 1, one error line, file unchanged, and no traceback: `input` raising `EOFError`, `KeyboardInterrupt`, or `UnicodeDecodeError` (patched, one parametrized test), a standard input, output or error that is `None` (descriptor closed at start-up), and one real process with standard input at `/dev/null`.
  Closed input (`<&-`), output (`>&-`) and error (`2>&-`) make the real `input` raise `RuntimeError` (`lost sys.stdin`, `lost sys.stdout`, `lost sys.stderr`), not `EOFError`; `_ask` checks for them before it calls `input`. A real process for closed input must start from the venv's Python, because `uv run` hands the child an empty input (checked 2026-11-07, Python 3.14.7).
  A `RuntimeError` from anywhere else is not caught, and a test says so.
- Deleting the only task leaves a file holding `[]`, and `list` then prints `No current tasks in <path>`.
- Tasks 1 and 3 are identical before and after `delete 2`, field by field, as for `update`.
- While the prompt is open another writer adds task 4, and after a yes both survive the delete (task 4 stays, task 2 goes). Another writer that renames task 2, or removes it, makes the delete print an error, exit 1, and leave the other writer's file as it is.
- The success line is printed after the save, through `_show`, as for `update`, so a failed write of the output still means the task is gone.

**Risks & Trade-offs:**

- **What the prompt prints, decided 2026-11-07.** The ID and the name: `Delete task 2: Buy milk? [y/N]`, then a space. The prompt exists to catch a reused ID (D5), and only the name tells the user that ID 3 is no longer the task they meant. The name is printed through `_printable`, because a name can come from a shared file.
  Cost: `input` writes the prompt to standard output itself, so the escaping is applied to the text before it is passed in.
- **Where the prompt goes, decided 2026-11-07.** Standard output, through `input(prompt)`, as issue #10 and the plan's test wording assume. Cost: with standard output redirected to a file (`delete 2 > out.txt`), the prompt is not visible and the command looks like it waits for nothing. Accepted as a corner case.
  Rejected: writing the prompt to standard error and calling a bare `input()`, as `rm -i` does. The prompt stays visible, but the tests would read standard error instead of the `input` argument, and it adds a second way to write text next to `_say`.
- **The default is no, confirmed 2026-11-07.** Enter alone keeps the task, and the capital `N` in `[y/N]` says so. `yes` is accepted next to `y`, in any case. Rejected: a default of yes, where a stray Enter deletes a task, and requiring the whole name typed back, which is heavy for a single-user list.
- **Declining exits 0, confirmed 2026-11-07.** A user who answers no got what they asked for, and `rm -i` does the same. A script with no input to read cannot answer, and that case exits 1 (next point), so exit 0 never hides a failure. Rejected: exit 1 for a no, which makes a normal answer look like a fault.
- **No way to answer, decided 2026-11-07.** `input` raises `EOFError` when standard input is empty or at its end (`< /dev/null`, a closed pipe), `KeyboardInterrupt` for Ctrl-C, and `UnicodeDecodeError` (a `ValueError`) for bytes that are not text. It raises `RuntimeError` when descriptor 0, 1 or 2 was closed at start-up (`<&-`, `>&-`, `2>&-`, as cron can start a command).
  `main` catches only `ValueError` and `OSError`, so the first two would print a traceback and the third a codec message with no word on the task (Review Focus 4).
  `_ask` returns `None` for all of them and `_delete` words the one error line, which says nothing was deleted, exit 1. The closed streams are checked before `input` is called, and `RuntimeError` is not caught, so a bug inside `input` stays visible (PR #30 review).
  Ctrl-C does not exit 130 (the usual code for it): one handler and one exit code is easier to state, and nothing has been changed by then. Cost, raised in the review: a shell loop such as `for id in 1 2 3; do task-tracker delete $id; done` is not stopped by Ctrl-C the way a process killed by SIGINT would be.
  On a terminal, an empty line goes to standard error first, so the error does not run on from the `^C` or `^D` the terminal leaves after the prompt. `main` also flushes standard output on every error return and discards it if that fails, because `input` swallows a failed flush of its prompt and the flush at exit would fail again (exit code 120).
  A script can answer on standard input (`echo y | task-tracker delete 1`), and a test says so. `--yes` stays deferred (Q5): it would save the pipe, not add a capability.
- **Reading again after the answer, confirmed 2026-11-07.** The prompt waits for a person, so a list read before it can be minutes old, and the save would put it back: a task added from another terminal in the meantime is lost (#27, with a window as long as the person takes).
  `delete` reads the list again after the answer and deletes only a task equal to the one that was shown. `Task` is a dataclass, so `==` compares every field.
  Cost: one more `load`, and a refusal when the task changed while the prompt was open. Rejected: reading once (the window above), and a lock across the prompt (a lock held while waiting on a person). The remaining window is the same as for every other command, `load` to `save`, and #27 still covers it.
- **Scope held back.** No `--yes`, no `--force`, and no new option at all. Ctrl-C during other commands keeps Python's default, because only the prompt makes it likely. No change to the layout of `cli.py` (M8).

## [2026-11-07] Fix: PR #30 review

**Objective:**
Answer the eleven inline comments on PR #30 (M6, `delete`). Each factual claim was reproduced first in a scratch directory, with a pty for the two terminal cases. Eight are fixed and resolved (#1, #2, #3, #4, #6, #8, #9, #11), one is fixed in part (#5), and two are answered with a reason and left open for the reviewer (#7, #10).

**Approach:**
One test-first commit per comment or group, each with its own `SUMMARY.md` entry, on `feature/delete-task`:

1. #8: `_ask(prompt)` returns `None` for no answer and `_delete` words the error. The exceptions are a module constant, because ruff 0.16 removes the parentheses from `except (A, B, C):` and the mypy and flake8 that CI runs reject the result. Commit type `refactor`.
2. #5 (two of three points): `UnicodeDecodeError` joins the no-answer cases, and `RuntimeError` is no longer caught: a closed standard input, output or error is checked for before `input` is called.
3. #6: an empty line on standard error first, when standard input is a terminal.
4. #1: `main` flushes standard output on an error return and discards it if that fails.
5. #4 and #3: a real process given `y` on standard input. Commit type `test`.
6. #9: `delete` in the corrupt-file and directory cases, a list that breaks while the prompt is open, and a failing `save`. Commit type `test`.
7. #2, #3, #11: `README.md`, the plan, and this file say what the code does. Issue #10 and the PR description get the same corrections.

**Tests:**

- #5: `UnicodeDecodeError` gives `task 2 was not deleted`. Standard input, output and error each set to `None` give exit 1 without calling `input`. A `RuntimeError("something else broke")` from `input` escapes `main`.
- #6: with a standard input stub whose `isatty` is true, standard error is an empty line and then the one error line, for `EOFError` and `KeyboardInterrupt`.
- #1: a child whose standard output pipe has no reader exits 1 and prints exactly the one error line (it was 120 with a second `Exception ignored` message).
- #4: `y` on standard input deletes task 1, prints the prompt and `Deleted task 1: Buy milk`, exit 0.
- #9: see the `SUMMARY.md` entry for the four deliberate breaks and what each one fails.

**Risks & Trade-offs:**

- **#5, Ctrl-C, not changed.** The review notes that exit 1 does not stop a shell loop the way a process killed by SIGINT would. The project owner chose "one error line, exit 1" on 2026-11-07 over the usual 130. The cost is now written beside the decision, and the thread is left open.
- **#7, the prompt on standard output, not changed.** With `delete 1 > out.txt` the prompt is invisible while the command waits on the keyboard. The project owner chose standard output; standard error would keep the prompt visible, as `rm -i` does, at the price of tests that read standard error and a second way to write text. The thread is left open.
- **#10, commit types, not changed.** `195e5e9` and `6cb7eb7` are `fix(test):`, and `scripts/bump-version.sh` lists any `fix(scope):` under Fixed. The PR also holds `feat` commits, so the version bump does not change, but the changelog would gain two lines about test code that never shipped. Renaming them needs a rebase and a force-push of a branch under review.
  New test-only commits use `test(cli):`.
- **Weak spot in #9.** The directory case passes with the second read broken, because the failing `save` gives the same one line. Only the corrupt case pins the second read.
- **Found on the way.** `ruff format` at 0.16 and CI's mypy and flake8 disagree about `except A, B:`. Nothing in the repository uses that form now.

## [2026-11-08] Feature: M7 Global list

**Objective:**
Let every command choose which list it works on. `--global` (`-g`) selects `~/.task-tracker/tasks.json`, `--dir PATH` (`-d PATH`) selects `PATH/tasks.json`, and with neither flag the list stays `./tasks.json`. The two flags are mutually exclusive. Covers issue #11, feature 2 of `README.md`, and the M7 section of `docs/implementation-plan.md`.
This entry answers the five "Think about" points of that section, and the cases found while checking them, so the code steps have nothing left to decide.

**Approach:**
Branch `feature/global-list` (from `develop`, after M6 merged as PR #30). Test-first, one atomic commit per step, each with its own `SUMMARY.md` entry.
Standard library only, so `uv.lock` does not change. No change to `Task` or `storage.py`: `save` already creates missing directories (M2) and `load` already returns `[]` for a file or directory that does not exist.
The code is in `cli.py`; the tests are a `# --- M7 ---` section of `tests/test_cli.py`, which keeps the shared fixtures (whether to split that module is M8's question).

Each step also breaks its new line on purpose, as listed, and its `SUMMARY.md` entry says which tests go red. A break whose only effect is the step's own Red is not repeated. Disable bytecode caching and clear `__pycache__` for every break, or the run reuses the unbroken code.

1. The home list. Add an autouse fixture `@pytest.fixture(name="home", autouse=True) def _home(tmp_path_factory, monkeypatch) -> Path`. The `name=` form is what `project` uses, and it avoids pylint's `redefined-outer-name`.
   It makes the fake home with `tmp_path_factory.mktemp("home")`, a sibling of the test's `tmp_path` and so outside the cwd, and points `HOME` at it. Autouse, so no test in the module can reach the real home directory.
   Add `--global`/`-g` to the top-level parser (`dest="use_global"`, `store_true`, with `help=`) and `_list_path(args: argparse.Namespace) -> Path`, which returns `Path.home() / ".task-tracker" / "tasks.json"` for `--global` and `Path.cwd() / "tasks.json"` otherwise.
   `main` passes `_list_path(args)` to `args.run` from inside its existing `try`. Move the D2 comment from `_LIST_FILE` to `_list_path`, and fix the first line of the `tests/test_cli.py` docstring, which already leaves out `delete`.
   Red: `--global` exits 2 because argparse does not know it. Breaks: ignore `use_global`; leave `.task-tracker` out of the path. Covers plan boxes 1 to 3 and the help box. Commit: `feat(cli): add --global to use the list in the home directory`.
2. The chosen directory. Add `--dir`/`-d` to the top-level parser (`dest="directory"`, `metavar="PATH"`, `type=_directory`, with `help=`). `_directory(text: str) -> Path` returns `Path(text)`.
   `_list_path` returns `args.directory.absolute() / "tasks.json"` for `--dir`: a relative path is joined to the cwd, and an absolute one is used as it is without reading the cwd (`Path.cwd() / directory` fails for `--dir /abs` when the cwd has been deleted, checked 2026-11-08).
   Red: `--dir X list` exits 2, because argparse takes `X` for the command (`invalid choice`). Breaks: ignore `directory`; drop `.absolute()` (a relative `--dir` then prints a relative path). Covers plan boxes 4 and 6 and the help box. Commit: `feat(cli): add --dir to choose the directory of the list`.
3. The `~`. `_directory` returns `Path(text).expanduser()`. Red: `--dir ~/groceries add "Milk"` stores the task in a directory named `~` in the cwd, so nothing is under the fake home. Dropping `expanduser` is that Red. Commit: `feat(cli): expand ~ in --dir`.
4. A `~` that cannot be expanded. `_directory` catches the `RuntimeError` from `expanduser` and raises `argparse.ArgumentTypeError(f"cannot expand {text!r}")`: a bad option value, so exit 2 like every other. Red: `--dir ~no-such-user-m7/x list` ends `main` in a `RuntimeError` traceback, because argparse does not catch it (checked 2026-11-08). Commit: `feat(cli): refuse a --dir whose ~ cannot be expanded`.
5. An empty `--dir`. `_directory` raises `argparse.ArgumentTypeError("must not be empty")` for `""`. Red: `--dir "" add "Milk"` exits 0 and stores the task in the cwd list. Dropping the check is that Red. Commit: `feat(cli): refuse an empty --dir`.
6. The exclusion. Put both options in one `parser.add_mutually_exclusive_group()`. Red: `-d X -g add "Milk"` exits 0 and `--global` wins. Covers plan box 5. Commit: `feat(cli): refuse --dir together with --global`.
7. The slip. A location option after the command is refused. This passes at once, because the placement is the safety (see Risks). Break: add `--dir` to the `add` subparser and watch the slip case go red, then remove it. Covers plan box 7 and the "after the command" box. Commit: `test(cli): pin that a location option after the command is refused`.
8. No home directory for `--global`. `_list_path` wraps `Path.home()` in `except RuntimeError` and raises `ValueError` with a message that says to use `--dir`, so `main`'s existing handler prints one line and exits 1. Red: the `RuntimeError` escapes `main` as a traceback. Commit: `feat(cli): report a missing home directory in one line`.
9. Docs. Tick the M7 boxes in the plan and issue #11. The issue still holds only the original seven boxes and no decisions, so add the boxes planned on 2026-11-08 and the "Decided" block to it, so the plan and the issue say the same.
   `README.md`: the usage examples, a paragraph for `--global` (`-g`) and `--dir PATH` (`-d`) with the rule that they come before the command,
   the lines for `add`, `list`, `update` and `delete` that say "in the current directory" (they now mean the chosen list),
   and the exit codes (2 gains `--dir` with `--global`, an empty or unexpandable `--dir`, and an option after the command; 1 gains a home directory that cannot be found).
   `CLAUDE.md`: the project state (features 2 to 7 exist, only the install is left). Commit: `docs(plan): record the M7 decisions`.
10. Done when the tests pass locally, coverage on changed code is at least 80%, the CI-version linters, the Markdown linters, JSCPD, and codespell are clean locally, and both options work in a scratch directory with a throwaway `HOME`, never the real one. Pushing the code and opening the PR into `develop` wait for the project owner.

**Tests:**
The seven Given/When/Then items in the M7 section of the plan, and the ones added on 2026-11-08, use the existing `project` fixture (the cwd is `tmp_path`) and the new `home` fixture (a directory outside the cwd). In addition:

- `--global add "Renew passport"` stores task 1 in `home / ".task-tracker" / "tasks.json"`, creates `.task-tracker` (it did not exist), writes no `tasks.json` in the cwd, exits 0, and prints `Added task 1: Renew passport`.
- `list` and `--global list` (also `-g list`, one parametrized test) each show only their own list.
- `--global list` with no file prints `No current tasks in <home>/.task-tracker/tasks.json`, exits 0, and creates nothing: `.task-tracker` still does not exist (Review Focus 3).
- `--dir`, `-d` with an absolute path, and `-d` with a relative one (one parametrized test) store the task in `<dir>/tasks.json`. The empty-list message names the absolute path in all three.
- `--dir` naming a directory that does not exist, with `list`, prints `No current tasks in <dir>/tasks.json`, exits 0, and the directory still does not exist (plan box 6).
- `--dir ~/groceries add "Milk"` stores the task in `home / "groceries" / "tasks.json"`, and the cwd holds nothing named `~`. One case is enough: a shell does not expand `~` in `--dir=~/groceries`, and the program gets the same text either way.
- `--dir ~no-such-user-m7/x list` exits 2, the error names `--dir` and the text, and nothing is written. It needs no patch: the password-file lookup finds no such user.
- `--dir ""` with `add "Milk"` exits 2, the error names `--dir`, and the cwd holds nothing. `Path("")` is `Path(".")`, so without the check an empty shell variable would select the cwd.
- `--dir` naming a regular file, for `list` and for `add`, exits 1 with one error line (`_assert_one_line_error`) and leaves the file as it was (`_snapshot`). Both `load` and `save` raise `OSError` there (checked 2026-11-08), so no new code is expected.
- `--dir` with `--global`, with `add "Milk"`, in the orders `--dir`/`--global`, `-d`/`-g`, and `--global`/`--dir`: exit 2, `not allowed with` on standard error (the rest of the wording changes with the order), and nothing written: no project file, nothing under the fake home, and the directory not created.
- `add Milk -d 2026-11-02`, `add Milk --global`, and `list --dir elsewhere` exit 2 with `unrecognized arguments` and leave both the cwd and the fake home empty.
- The top-level `--help` lists `--global` and `--dir PATH` (one parametrized test, one case added per option; the review of PR #29, point 6, asks for a help test on every option).
- With `os.path.expanduser` patched to return its argument (what its documentation says it does when it cannot expand), `--global add "Milk"` exits 1 with one error line naming the home directory, and the cwd and the fake home stay empty.
- Every existing test passes unchanged: none of them gives a location option. A prototype of the plan made during the audit passed all 384.

**Risks & Trade-offs:**

- **Where the flags live, decided 2026-11-08.** On the top-level parser, before the command: `task-tracker --global add ...`, `task-tracker -d DIR list`.
  Checked on Python 3.14.7: with `--dir` on the top-level parser, `add Milk -d 2026-11-02` exits 2 (`unrecognized arguments: -d 2026-11-02`); on the `add` subparser the same line binds `directory='2026-11-02'` and creates that directory on the first save.
  The argparse documentation also says a parent option and a subparser option with one `dest` share one attribute.
  Cost: `task-tracker add Milk --global` exits 2 instead of working, and `add --help` does not list the two options (the top-level `--help` does). Both fail safe: the refusal prints the top-level usage line, which shows where the options belong, and `README.md` states the order. Rejected: the options on every subparser (the slip above), and a shared parent parser (the same slip).
- **Attribute names, decided 2026-11-08.** `--global` has no valid default `dest`: it would be `global`, a Python keyword, so `args.global` is a syntax error. The names are `use_global` and `directory`, and no subparser may use either, because parent and subparser would share one attribute.
- **Exclusion, decided 2026-11-08.** One `add_mutually_exclusive_group()`. argparse words the error (`argument --global/-g: not allowed with argument --dir/-d`) and exits 2, in either order, so there is no check of our own to maintain.
- **A `--dir` that does not exist, decided 2026-11-08.** `list` reports an empty list and creates nothing (plan box 6). `add` creates it, as the first `--global add` creates `.task-tracker/` (plan box 3): `save` already makes the parents (M2) and no new code is needed.
  Cost: a typo such as `--dir grocereis` creates a stray directory and stores the task in a list the user never meant, and `add` prints only the ID, not the path.
  Rejected: requiring the directory to exist, which needs a second rule next to the global one and an extra command to start a new list.
- **`~` is expanded by the program, decided 2026-11-08, changed from the first draft.** Zsh and Bash expand `~` in `--dir ~/x` but not in `--dir=~/x` (checked 2026-11-08; Zsh with `magic_equal_subst` does expand it, which is harmless), which would create a directory literally named `~`, possibly inside a Git repository.
  The expansion is in the `_directory` converter, not in `_list_path`. `expanduser` raises `RuntimeError` for `~name` when there is no such user, and argparse does not catch that (checked), so the converter turns it into an `ArgumentTypeError`. A bad `--dir` value then exits 2 like every other bad option value, with the text in the message.
  Cost: a real directory whose name starts with `~` must be written `./~name`.
- **An empty `--dir`, decided 2026-11-08.** Refused with exit 2. `Path("")` is `Path(".")`, so `--dir "$PROJECT"` with `PROJECT` unset would quietly use the current directory, which is the wrong list with no sign of it.
- **Path form, decided 2026-11-08, changed after the audit.** `args.directory.absolute() / "tasks.json"`: a relative path is joined to the cwd, an absolute one is kept and the cwd is never read, and the printed path stays absolute, as it is today. `Path.cwd() / directory` gave the same paths but failed for an absolute `--dir` when the cwd had been deleted.
  No `resolve()`: it follows symbolic links and would change the path shown, and `save` already resolves the one it writes. A `..` in the path is kept as typed.
- **No home directory, decided 2026-11-08.** `Path.home()` raises `RuntimeError` when `HOME` is unset and the user has no password-file entry, as in a container started with an arbitrary user ID (reproduced 2026-11-08).
  `main` does not catch `RuntimeError`, on purpose (M6: a bug inside `input` must stay visible), so `_list_path` converts exactly this call for `--global`, and the message says to use `--dir`. The `~` case belongs to the converter (above).
  An empty `HOME` gives `/`, so the list would be `/.task-tracker/tasks.json`; that is accepted, because `HOME=/` is legitimate in containers. A relative `HOME` (`HOME=relative/home`) gives a relative path, so the global list moves with the cwd. That is accepted too: POSIX wants an absolute `HOME`, every tool trusts it, and a guard is a branch and a test for a value the user sets on purpose.
- **HOME in tests, decided 2026-11-08.** `Path.home()` goes through `os.path.expanduser`, which reads `HOME` first on POSIX, so `monkeypatch.setenv("HOME", ...)` isolates a test. On Windows it reads `USERPROFILE`; CI runs on `ubuntu-latest` and the project has no Windows target, so only `HOME` is set.
  The fixture is autouse so a test that forgets it cannot write to the real home. The fake home is outside the cwd, so a mix-up between the two lists cannot hide in a shared directory (plan box 1 also puts them side by side).
- **More exposure to #27.** A global list can be reached from any directory and any terminal, so two `add` commands at once are likelier than with a project list.
  #27 stays open and out of scope. Its fix is not free: `dependencies = []` is a project constraint, and `filelock` is only a development dependency pulled in by other tools (`uv.lock`), so a lock needs either the standard library or a decision to lift that constraint.
- **Audit, 2026-11-08.** A fresh Opus agent running the `spec-gap-auditor` skill read the plan and the code and found no blockers and eleven gaps.
  Changed: the old step 2 is now four steps, so each test goes red for its own reason; the break-the-code step is folded into each step; the docs step names every text that would go stale;
  the fake home is outside the cwd; both options get `help=` and a test; `--dir` expands `~` in the converter and exits 2 on failure; the path uses `absolute()`; the exclusion test uses `add`; the missing-directory case has its own test; the fixture is written the way `project` is.
  Declined: a guard for a relative `HOME` (see above). Issue #11 is updated in the docs step together with the plan, as the M6 entry did in its step 5, not before.
- **Scope held back.** No walk-up to a `.git` directory (D2). No change to what `add` prints, so the typo case above stays visible only through `list`. Whether `list` should always name the file it read (the M3 note under D2) is left to the owner. No `--yes` (Q5). No change to the layout of `cli.py` (M8).

## [2026-11-08] Fix: PR #31 review

**Objective:**
Answer the seven inline comments on PR #31 (M7, global list). Each claim was reproduced first with the installed console script, a throwaway `HOME` and a scratch directory (#1 to #5); #6 and #7 were read against the diff. Six are fixed and resolved (#1, #3, #4, #5, #6, #7), and one is fixed in part and left open for the reviewer (#2).

**Approach:**
One test-first commit per comment or group on `feature/global-list`, each with its own `SUMMARY.md` entry and each broken on purpose before it is trusted:

1. #1, data loss: `--dir missing/../y` made `load` and `save` use two different files. `save` calls `path.resolve()`, which removes `..` without looking at the disk, and `load` opens the path as typed, where `missing/..` fails.
   `load` now resolves the same way, so the pair cannot disagree for any caller. The plan's "a `..` in the path is kept as typed" stays true for what the user sees; it was wrong that nothing else needed to change.
   Tests: a storage test (a list saved through `a/../b` loads back from `a/../b`) and a CLI test (`--dir missing/../y` over an existing list adds to it). Commit type `fix(storage)`.
2. #4, one home lookup: `_expanded(path)` does `expanduser` once and turns the `RuntimeError` into a `ValueError`, so `--global`, `--dir ~/x` and `--dir ~name/x` all exit 1 with one line. `_directory` keeps only the empty check.
   This reverses the 2026-11-08 decision to expand in the converter and exit 2: the reviewer reproduced the same missing home giving exit 2 for `--dir` and exit 1 for `--global`, and a missing home is the environment's fault, not a bad option value.
   Tests: the existing `~name` and missing-home tests change to exit 1, and `--dir ~/x` with no home gets its own. Commit type `fix(cli)`.
3. #2, relative `HOME`: `_expanded` also refuses a `~` that expands to a relative path, because then the "global" list follows the cwd. Not changed: an empty `HOME` or `HOME=/`. Both give `/.task-tracker/tasks.json` from every directory, which is one list, and `HOME=/` is legitimate in containers and for service users. After `expanduser` an empty `HOME` cannot be told from `/`.
   Test: `HOME=relative/home` with `--global` and with `--dir ~/x` exits 1 and creates nothing. Commit type `fix(cli)`.
4. #3, directory mode: `save` creates the directory that holds a new list with `mode=0o700`, as the file already is owner-only. `mkdir` applies the mode to the last directory only ([pathlib]), which is the one that holds the list. Tests: `save` into a missing directory under `umask(0)` gives `0o700`; `--global add` gives `~/.task-tracker` `0o700`. Commit type `fix(storage)`.
5. #5, colour: an autouse fixture sets `PYTHON_COLORS=0`, which beats `NO_COLOR` and `FORCE_COLOR` ([cmdline]). Red: `FORCE_COLOR=1 uv run pytest` fails 8 tests (6 are the existing `update --help` ones). Commit type `test(cli)`.
6. #6, coverage: `update` and `delete` run with `--global` and with `--dir`. These pass at once, so each is broken on purpose (the command ignores the path it is given). Commit type `test(cli)`.
7. #7 and the documents: the `_list_path` docstring and the `CLAUDE.md` sentence say what the code does after steps 2 and 3; `README.md` exit-code lines, the plan's "Decided" block and issue #11 change with them.

**Tests:**

- The new tests are listed per step above; the whole suite must pass with and without `FORCE_COLOR=1`.
- Each step is broken on purpose with bytecode caching off and `__pycache__` cleared, and its `SUMMARY.md` entry says which tests go red.

**Risks & Trade-offs:**

- **#2, `/` and empty `HOME`, not changed.** The reviewer also asked to reject a home of `/`. That is one list from every directory, so "global" still means one file, and `HOME=/` is how some containers and service users are set up. The cost is that `HOME=` (an exported empty variable) writes to `/.task-tracker`, which fails on a read-only root and succeeds as root. The thread stays open.
- **#2, "nothing says which file was used", not changed.** `add` prints only the ID (`README.md` feature 5). Whether commands should name the file is the open question under D2, and it is the owner's call.
- **#1, the shown path.** `list` on an empty `missing/../y` still prints the path as typed. It names the file that is read, which is now the right one.
- **#3 reaches `--dir` too.** A directory that `save` creates for `--dir PATH` is also `0o700`, which is the file's own default. The intermediate directories of a deep new path keep the umask default, because `mkdir` has no mode for them before Python 3.15.
- **Exit code for `~name`.** It was 2 in the first M7 plan and is 1 now. A script that tested for 2 on a bad username sees 1. M7 is unreleased, so nothing depends on it.

## [2026-11-15] Feature: M8 Refactor into layers

**Objective:**
Split the code into `domain`, `infrastructure` and `cli` layers that depend only downward, with no change in behavior. Covers issue #12 and the M8 section of `docs/implementation-plan.md`, and answers its four "Think about" points. The plan's rule is the acceptance test: every test stays green, and tests change only their imports.
The plan was audited with the spec-gap auditor on 2026-11-15 (11 findings: none Material, 2 Should-fix, 6 Minor, 3 Note). All 11 are closed in this entry and in the plan's "Decided (2026-11-15)" block.

**Approach:**
Branch `feature/refactor-layers` (from `develop`, after M7 merged as PR #31). One atomic commit per step, each with its own `SUMMARY.md` entry. Standard library only, so `uv.lock` does not change. The code moves with `git mv`, so history follows the files.
`cli.py` stays one module: the tests patch `task_tracker.cli.load` and `task_tracker.cli.save`, and those targets stay valid only while the commands stay there. Baseline before the first move: 422 tests pass, 98% coverage.
Each break on purpose below runs with `PYTHONDONTWRITEBYTECODE=1` and a cleared `__pycache__`, or the run reuses the unbroken code. A break whose only effect is the step's own Red is not repeated.

0. Paper (this commit). This entry, the M8 checklist and "Decided" block in the plan, issue #12 mirroring the plan. Commit: `docs(plan): plan M8 refactor`.
1. The `domain` package. Red, in this order: add `tests/test_architecture.py` with `test_layers_only_import_downward`, parametrized over the layers.
   It parses every `.py` file under the layer with [ast], visits `ast.Import` and `ast.ImportFrom`, and fails on a relative import (`level > 0`), on `from task_tracker import ...` and on any `task_tracker.<layer>` outside the layer's allowed set. It also fails when the layer has no modules, so an empty layer cannot pass.
   Then change the test imports and the four `_now` patch strings (`test_task.py:34`, `test_cli.py:82`, `:1075`, `:1077`) and watch `ModuleNotFoundError` across the suite.
   Green: `domain/__init__.py` (a docstring only), `git mv` of `priority.py`, `status.py` and `task.py`, and the imports in `task.py`, `storage.py` and `cli.py`. 422 plus the new test pass. Commit: `refactor(domain): move the task model into a domain package`.
2. The domain rules. First add `test_list_without_all_ignores_a_done_task_without_a_date_completed` to `tests/test_cli.py`: the setup of the `--all` test at `test_cli.py:283`, but `main(["list"])` exits 0 and the broken task is not listed. It passes today and goes red if the check that raises is ever called without `--all`.
   Then `domain/task_list.py`: `next_id(tasks: Sequence[Task]) -> int`, `find(tasks: Sequence[Task], task_id: int) -> Task` (raises `ValueError("no task with ID {n}")`), `current_tasks(tasks: Sequence[Task]) -> list[Task]` and `done_tasks(tasks: Sequence[Task]) -> list[Task]` (raises `ValueError` for a `DONE` task with no date completed).
   The two orderings and `_PRIORITY_RANK` move with them as private names, and `cli.py` calls `done_tasks` only under `--all`. The docstrings say "raise", not "refuse the command".
   No other new tests: the 422 are the characterization suite. Breaks: `len(tasks) + 1` for the ID, a reversed priority rank, `find` returning the first task, done tasks sorted by ID, `done_tasks` called without `--all`. Commit: `refactor(domain): move numbering, lookup and ordering out of the CLI`.
3. The `infrastructure` package. Extend the architecture test with `infrastructure` (it may import `domain` and itself): red, because the layer has no modules.
   Then `infrastructure/__init__.py` (a docstring only), `git mv storage.py`, and the imports in `test_storage.py`, `test_cli.py` and `cli.py` (`from task_tracker.storage import load, save`). Commit: `refactor(infrastructure): move storage into an infrastructure package`.
4. The location. `infrastructure/location.py` with `list_path(*, use_global: bool, directory: Path | None) -> Path`, holding `_LIST_FILE`, `_GLOBAL_DIR` and `_expanded`. `main` calls it with `args.use_global` and `args.directory` inside its existing `try`, so the one-line error and exit 1 stay. The `_expanded` messages move byte for byte, and the `_directory` docstring is updated.
   Breaks: the relative-`HOME` check, and the `RuntimeError` branch. Both fail M7 tests. Commit: `refactor(infrastructure): move list file selection out of the CLI`.
5. The CI gate. Add `--cov=task_tracker --cov-fail-under=80` to the pytest step of `.github/workflows/tests.yml`, and show that `--cov-fail-under=99` fails locally. Commit: `ci(tests): fail under 80 percent coverage`.
6. The documents. `CLAUDE.md` in three places: the "Project state" paragraph, the tests.yml bullet under "Lint and CI conventions", and the coverage line under "Testing". Finish with a `grep` of `CLAUDE.md` for `cli.py`, `storage.py` and `task.py`. Tick the plan's M8 boxes and mirror them in issue #12. Commit: `docs: record the M8 layers`.
7. Verify. Lint with the recursive file set (`git ls-files '*.py'`, passed as a Bash array): pylint 4.0.6 twice (with `--with-editable .` and without, because CI gives it file paths and no editable install), isort 8.0.1, black 26.5.1, flake8 7.3.0, mypy 2.1.0 with no extra packages, and ruff 0.15.17 with `--config .github/linters/.ruff.toml`.
   Then pyright, JSCPD, codespell over `git ls-files`, and the Markdown linters over every changed `*.md`. Run `uv build`, check that the wheel holds both packages, and run `task-tracker list` from the installed wheel in a directory outside the project. Rebuild the `--help` baseline from a `git worktree` of `develop` and diff it against the branch.
   Confirm `task_list.py` and `location.py` show 100% under `--cov-report=term-missing`. If Docker is available, also run super-linter through `act` (the command is in `CLAUDE.md`). File the two follow-up issues. Pushing the branch and opening the PR into `develop` wait for the project owner.

**Tests:**

- `test_layers_only_import_downward[domain]` and `[infrastructure]` (new): the layers import only downward, with no relative import and no bare-package import, and no layer is empty.
- Two parametrized tests of the rule itself, added in step 1 (12 cases): one set of imports the check must flag, one it must accept. The rule lives in one small function, so a break of it fails a test of its own and not only the test that walks the files.
- `test_list_without_all_ignores_a_done_task_without_a_date_completed` (new): plain `list` exits 0 and does not show the broken task.
- Every existing test passes with only its imports and the four `_now` strings changed (the plan's second box). Coverage stays at 98% or better, and the total gate is 80% (95% since the review of PR #34, which also counts the child processes).
- The `--help` output of the program and of the four commands equals `develop`'s, captured with `NO_COLOR=1` and `COLUMNS=80`. The installed wheel runs `task-tracker list` from outside the project.

**Risks & Trade-offs:**

- **A missing `__init__.py` is not a CI failure (corrected 2026-11-15).** Without it `infrastructure` is an implicit namespace package ([namespace packages]). The audit inferred that CI's pylint and mypy would then resolve the module name wrongly, and the plan first said so as fact.
  Tested in step 3 with the file removed: mypy 2.1.0 and pylint 4.0.6 (plain and editable) are clean on all 13 files, so the claim is withdrawn. Both packages still get an `__init__.py` in the step that creates them, so each layer is a regular package.
  What CI really does is pass all 10 files to pylint in one call by absolute path (Lint log of run 42552303918), which is why the file set matters (the next bullet).
- **The usual lint recipe skips the moved modules.** `src/task_tracker/*.py` matches only `__init__.py` and `cli.py` after step 1. Step 7 names the recursive file set, and the memory recipe is updated afterwards.
- **The four `_now` strings are import paths.** `monkeypatch.setattr("task_tracker.task._now", ...)` imports its dotted path, so a missed one fails loudly with `ModuleNotFoundError` and never silently. The rule "tests change only their imports" is read to include them, and the plan says so.
- **Packaging.** `uv_build` includes every subpackage under the module root and leaves out only `__pycache__`, `*.pyc` and `*.pyo` ([uv build backend]), so no configuration is expected. The wheel check in step 7 proves it, and M9 would otherwise be the first to find out.
- **CLI wording in `location.py`.** The `_expanded` message said "use --dir with a full path", and it moved unchanged because M8 changes no output. The review of PR #34 (2026-11-15) split it: `HomeDirectoryError` carries the reason, and `main` adds the hint. The output is the same.
- **No direct unit tests for the four domain functions.** They are tested through the CLI, and the breaks in step 2 show the CLI tests pin them. Direct tests come when `tests/test_cli.py` is split, and that split is a follow-up issue because it breaks "only imports change".
- **A total coverage gate is not "80% on changed code".** The two new modules are checked at 100% by hand in step 7, and diff-cover is not worth a new dependency. The claim that follows was wrong, and the review of PR #34 corrected it (2026-11-15): "a per-file gate would be wrong, because pytest-cov does not measure child processes".
  That was a missing setting, `patch = ["subprocess"]` ([pytest-cov changelog]), and it is set now. The total is 100% and the gate is 95%. A per-file gate is still not built, because coverage.py's `fail_under` is a total.
- **#27's lock.** The load, change, save sequence stays in the commands on purpose. The lock then goes around each command or into an `infrastructure` context manager, and that choice is #27's.
- **Scope held back.** No application layer, no `Store` protocol, no split of `cli.py` or `tests/test_cli.py`, and no `ARCHITECTURE.md` (the global rules ask for one, so step 7 files an issue for it).

## [2026-11-15] Fix: PR #34 review

**Objective:**
Answer the seven inline comments on PR #34 (M8, the layers). Each claim was checked first. Three were reproduced by running the code: the coverage numbers (`cli.py` 94% to 100% and the total 97.7% to 100%, with the same 437 tests), `list_path` ignoring `directory` when `use_global` is true, and the `--dir ~nosuchuser/x` message. The other four were confirmed against the source and the other test files.
All seven are fixed. One part of #1 is declined: a per-file coverage gate, because coverage.py's `fail_under` is a total ([coverage fail_under]).

**Approach:**
One test-first commit per comment on `feature/refactor-layers`, each with its own `SUMMARY.md` entry, in this order. The plan is committed first.

1. #1 (coverage): `[tool.coverage.run] patch = ["subprocess"]` in `pyproject.toml`, and the gate in `tests.yml` goes from 80 to 95. The owner picked 95 at the checkpoint, from 95, 100 and 80.
   The statements that gave the wrong reason are corrected in `CLAUDE.md` and in the plan. Red: a `--cov-fail-under=100` run fails without the patch (97.71%) and passes with it. Commit: `ci(tests): count child processes and fail under 95 percent`.
2. #7 (direct tests): `tests/test_task_list.py` for `next_id`, `find`, the current order, the done order and the `done_tasks` error. These pin code that already exists, so they pass at once, and each is proven by a break on purpose. No existing test changes, so the M8 rule holds. Commit: `test(domain): test the task list rules directly`.
3. #2: the `next_id` docstring says that deleting the highest ID frees it. The two cases are pinned by step 2. Commit: `docs(domain): say that deleting the highest ID frees it`.
4. #3: `list_path` raises `ValueError` when `use_global` and `directory` are both given. Red first, in a new `tests/test_location.py`, which also covers the other `list_path` branches. The text names neither flag. Commit: `refactor(infrastructure): refuse a global list together with a directory`.
5. #4: `HomeDirectoryError(ValueError)` in `location.py` carries the bare reason, and `main` adds "use --dir with a full path". First a test that pins the whole message through `main` (it passes now), then the change. Commit: `refactor(infrastructure): keep the CLI hint out of location`.
6. #5: `tests/test_architecture.py` gets a deny-list of imports that must not appear in a layer, and a check for `print`, `open` and `input` calls in `domain`. Red: new flag cases fail first. Commit: `test(architecture): keep I/O out of the domain layer`.
7. #6: the reason line above the pylint suppression in `tests/test_architecture.py`. Commit: `test(architecture): give the reason for the pylint suppression`.
8. Docs and the remote: issue #12 and issue #32 follow the plan, the PR text is corrected where it is now false, and each thread gets a reply (resolved only where a fix was pushed).

**Tests:**

- #1: the gate run in step 1, both ways. The CI run on the branch is the proof that the patch works there, because the local run is not the CI environment.
- #7 and #2: `next_id([])` is 1, a gap below the highest ID is not reused, the highest ID is. `find` on a missing ID raises with the text the CLI prints. The current order is due date, then priority, then ID, with no due date last. The done order is date completed, then ID, and a done task with no date completed raises.
- #3: `list_path(use_global=True, directory=Path("/x"))` raises, and each of the three valid forms still returns what it did.
- #4: `main(["--dir", "~nosuchuser_zz/x", "list"])` prints exactly `task-tracker: error: cannot expand '~nosuchuser_zz/x': no home directory found; use --dir with a full path` and exits 1, before and after. The same for the relative `HOME` case.
- #5: `import json`, `from pathlib import Path`, `import sys` and a `print` call in `domain` are flagged, and `import argparse` in `infrastructure`. `from collections.abc import Sequence` and `from pathlib import Path` in `infrastructure` are accepted.

**Risks & Trade-offs:**

- **#1: how strict the gate is.** 95 catches a new untested module of more than about 22 statements. 100 would catch every line, but one unreachable line on another platform would block a merge until a `pragma: no cover` is added. The `subprocess` patch sets `parallel = true` ([coverage patch]), so data files are combined. That is checked locally and not in CI until the branch runs.
  Rejected: a per-file gate, which would need a script that reads a JSON report.
- **#3: `ValueError`, not a changed signature.** One value for the choice (`directory` plus a separate `global_list()`) would make the invalid state unrepresentable, but it changes `main` and the call in every test double. argparse already refuses both options with exit 2, so the new error is reachable only from another caller, and `main` would print it as a one-line error.
- **#4: one more name in the `infrastructure` interface.** The cost is a small exception class and an `isinstance` in `main`. The gain is that `infrastructure` no longer knows a flag name, which is the point of the layers. The output stays byte for byte, so M8's rule holds. The plan's "known leak" for this is removed.
- **#5: the deny-list is a tripwire and not a proof.** It misses `socket`, `subprocess`, `logging` and an alias such as `p = print`. An allow-list for `domain` would be stricter but would fail on every new stdlib import, so it is not built.
- **#7: still only part of #32.** `tests/test_cli.py` is not split, and the direct tests are for the new functions only.

## [2026-12-08] Fix: Concurrency lock (#27)

**Objective:**
Stop concurrent `add`, `update` and `delete` commands from losing changes: each write command holds an exclusive lock on the list file from its load to its save. Covers issue #27 and its three acceptance criteria, and retires the "Known limit" notes in the M3, M5, M6 and M7 decided blocks and the `README.md` limit line.

**Approach:**
Branch `bugfix/concurrent-write-lock` (from `develop`, after M8 merged as PR #34). Test-first, one atomic commit per step, each with its own `SUMMARY.md` entry. Standard library only, so `dependencies = []` does not change. The new module is `src/task_tracker/infrastructure/locking.py`, with tests in a new `tests/test_locking.py` and in `tests/test_cli.py`.

Decided (owner, 2026-12-08):

- Mechanism: a blocking exclusive lock on a hidden sibling lockfile, `.tasks.json.lock`, next to the resolved list file. POSIX takes `fcntl.flock(LOCK_EX)`; Windows takes `msvcrt.locking(LK_NBLCK)` in a retry loop that waits about 50 ms between attempts and does not cap. `msvcrt.locking(LK_LOCK)` alone was rejected: it gives up after 10 attempts of 1 s (CPython docs, checked with
  Context7), which would fail a burst of 20 adds on Windows.
- Scope: `add`, `update` and `delete`. `delete` locks only the re-read-to-save after the prompt; M6 already rejected holding a lock across the prompt, which waits on a person. `list` stays lock-free: `os.replace` is atomic, so a reader always sees a complete file.
- Platforms: Linux and macOS on flock, Windows on the msvcrt loop (owner: the tool should handle Windows, macOS and Linux). The Windows path cannot run in CI (ubuntu-latest only); the owner accepted shipping it with its logic pinned by fake-msvcrt injection tests.
- Shape: `locked(path)`, a context manager in `infrastructure`, the choice the M8 decided block left to #27. It resolves the path as `load` and `save` do, creates a missing parent directory with mode 0o700, opens the lockfile `O_RDWR | O_CREAT` with mode 0o600, and closes the descriptor on release. The lockfile is never deleted: unlinking it could let two processes lock different
  inodes of one name.

Steps:

0. Paper (this commit): this entry, the M10 section with its acceptance boxes and Decided block in the plan, the milestone range in `CLAUDE.md`, and issue #27 mirrored after the commit. Commit: `docs(plan): plan the concurrency lock for #27`.
1. `locked(path)`, red first in `tests/test_locking.py`: the lockfile is the hidden sibling of the resolved target, a missing parent is created with mode 0o700, a second holder in another process waits until the first exits, and the lock is released when the block ends and when the body raises. Green: `locking.py`. Commit: `feat(infrastructure): lock the list file across a read and a write`.
2. AC#1: 20 `add` child processes started at once in an empty directory, every one exit 0, and the file holds 20 tasks with the IDs 1 to 20. Red against today's code; the reproduction of 2026-12-08 lost 7 of 20 in one run. Green: `_add` runs inside `locked(path)`. Commit: `fix(cli): hold the lock across add`.
3. AC#2 pin: a child that takes the lock and is SIGKILLed does not block the next `add`; the run carries a timeout, so a wait forever fails the test. It passes at once after step 2 and pins the kernel release. Commit: `test(cli): pin that a dead lock holder cannot block the next add`.
4. `update` under the lock, red first: two concurrent `update` commands on different tasks, and both changes are stored. Commit: `fix(cli): hold the lock across update`.
5. `delete` under the lock around its re-read-to-save only, red first: a task added while the prompt is open survives a "y" answer. Commit: `fix(cli): hold the lock across delete's save`.
6. The Windows retry logic pinned with a fake `msvcrt` monkeypatched into `sys.modules` beside the platform flag: it waits and retries while the byte is locked, takes the lock when it is free, and unlocks on release. Commit: `test(infrastructure): pin the Windows lock with a fake msvcrt`.
7. Docs: the `README.md` limit line becomes the lock description (platforms, the lockfile that stays, the `.gitignore` note, the hung-holder wait), the M10 boxes are ticked, the `CLAUDE.md` project state follows, and the `pyproject.toml` classifiers gain Windows and Linux. Commit: `docs(readme): describe the list lock and its platforms`.
8. Verification and the remote: pytest at the coverage gate, ruff, pyright, the CI-version pylint, isort, black, flake8 and mypy, ruff 0.15.17 with `.github/linters/.ruff.toml`, and pre-commit; then push, the PR into `develop`, and the ticked boxes on issue #27.

**Tests:**

- Step 1: the lockfile's name, place and mode; the directory creation; cross-process serialization (a child holds, a second `locked` waits, the child exits, the second proceeds); release after the block and after a raising body.
- Step 2 (AC#1): 20 concurrent adds, each exit 0, 20 tasks, the IDs exactly 1 to 20. The existing single-process tests are the regression net.
- Step 3 (AC#2): holder SIGKILLed while holding, then the next add finishes inside the timeout.
- Step 4: two concurrent updates on different tasks, both stored; before the fix one is lost.
- Step 5: an add during an open delete prompt, then "y": the deleted task is gone and the added one is stored.
- Step 6: the fake `msvcrt` raises `OSError` twice and then succeeds, the loop slept between the attempts, and `LK_UNLCK` runs on release.
- Coverage stays at or above the 95 gate; the total is 100% today. Windows-only lines that cannot run on CI carry `pragma: no cover` or are covered by the injection.

**Risks & Trade-offs:**

- **A failed write leaves the lockfile behind.** `locked` creates `.tasks.json.lock` before the command can fail (a blank name, a missing task), and `add ""` on a missing `--dir` now creates the directory before the name is refused; before the fix, those runs created nothing. Every "creates nothing" assertion is checked in steps 2 and 4, and `README.md` says so. Rejected: validating the
  name before the lock, which would copy `Task`'s rules into `cli.py`.
- **A hung holder blocks writers forever.** A process that is alive but stuck holds the lock on every platform, as `flock(2)` does. AC#2 covers the dead holder, which the kernel releases. A timeout was rejected: it would turn a slow neighbour into an error, and the wait is bounded by the shortest command the tool has.
- **The Windows path cannot run in CI.** ubuntu-latest only. The injection tests pin our retry and unlock logic, not the real CRT, and the release of a lock when a Windows process dies is assumed from handle semantics, not measured. The owner accepted this on 2026-12-08. Rejected: refusing writes on Windows, which would make the tool write-useless there.
- **The lockfile is permanent noise.** One hidden `.tasks.json.lock` per list, never removed; the `README.md` `.gitignore` note grows to cover it. Rejected: deleting it on release (the inode race above) and putting it in the system temp directory (it must sit beside the list, and `--dir` lists live where the user puts them).
- **`--dir` on a regular file now fails at the lock's `mkdir`** with `FileExistsError` instead of later in `save`; still one `OSError` line and exit 1. The M7 test for that case is checked in step 2.
- **`delete` still reads once before the prompt, unlocked.** That is M6's design: the lock closes the load-to-save window, and the prompt window stays as M6 documented it.
- **The 20-process tests take seconds.** Each child pays a Python start-up; the critical sections are milliseconds. `_run_in_a_new_process` writes one shared `errors.txt`, so step 2 uses a variant that gives every child its own stderr target.

## [2026-12-10] Feature: Split tests/test_cli.py

**Objective:**
Split `tests/test_cli.py` (2,357 lines, 226 of the suite's 501 tests) per issue #32. A pure move: no new assertions, no dropped tests, no change under `src/`. The shared fixtures, clock constants, and helpers live once in `tests/conftest.py`; every command and concern gets its own module.

**Approach:**
Branch `feature/split-test-cli-32` (from `develop`). One atomic commit per module, each with its own `SUMMARY.md` entry. The plan is `docs/superpowers/plans/2026-12-10-split-test-cli.md`; its move procedure and per-task boundaries are normative.

1. Paper (this commit): this entry and the plan document. Commit: `docs(plan): plan the split of tests/test_cli.py`.
2. `tests/conftest.py`: the fixtures (`project`, `home` autouse, `_plain_help` autouse, `fixed_clock`), the twelve clock constants, the helpers (`_stored`, `_done`, `_listed_names`, `_assert_one_line_error`, `_answer_with`, `_run_in_a_new_process`) and `BAD_ID_CASES`; `test_location.py` loses its local `home` fixture. Commit: `test(cli): move the shared fixtures and helpers into conftest.py`.
3. Each section moves to its own module, in order: `test_cli_add.py`, `test_cli_list.py`, `test_cli_errors.py`, `test_cli_output.py`, `test_cli_printable.py`, `test_cli_update.py`, `test_cli_delete.py`, `test_cli_location.py`, `test_cli_concurrency.py`. One commit each: `test(cli): move the <x> tests into <module>.py`.
4. Remove the emptied `tests/test_cli.py` (its `# pylint: disable=too-many-lines` goes with it) and run the full gate: 501 tests, 100% coverage, the CI-version linters, JSCPD at threshold 0, codespell, pre-commit; tick issue #32's boxes. Commit: `test(cli): remove test_cli.py after the split`. Push and the PR into `develop` wait for the project owner.

**Tests:**

- No new tests. The gate is unchanged and runs after every commit: `uv run pytest --cov=task_tracker --cov-report=term -q` gives 501 passed and `TOTAL ... 100%`.
- The six `task_tracker.cli.load` / `save` / `locked` patch sites move verbatim (two in the list module, one in delete, three in concurrency); those modules passing is the proof the targets still resolve.
- JSCPD at threshold 0 reports 0 clones; `# pylint: disable=too-many-lines` is gone with the module.

**Risks & Trade-offs:**

- **The autouse `home` fixture now reaches modules that never had it.** `test_storage.py`, `test_locking.py`, `test_task.py`, `test_task_list.py`, `test_priority.py` and `test_architecture.py` get a fake `HOME`. None of them reads `HOME`; the full suite after every commit is the proof.
- **`from conftest import ...` is new to this lint stack.** pytest's prepend import mode puts `tests/` on `sys.path`, and ruff, mypy and pyright resolve the same-directory module. CI isort marks only `task_tracker` as first-party, so it may want `conftest` added to `known_first_party` in `.github/linters/.isort.cfg`; the fallback is one word in that file, recorded in the plan's Review Focus 2.
- **`_snapshot` stays delete-private** although issue #32 lists it among the shared helpers: it is used only inside the delete section. The criterion is that shared helpers live once in conftest; a single-module helper stays with its module. Recorded as a decision, not an oversight.
- **JSCPD at threshold 0 flags any pasted helper.** The plan's shared-vs-private table is the decision list; the final gate re-runs JSCPD over the split.

## [2026-12-10] Fix: PR #38 review

**Objective:**
Make the split test tree importable under any pytest import mode. The review reproduced that the eight command test modules importing shared values with `from conftest import ...` work only under the default `prepend` mode: under `--import-mode=importlib` all eight fail with `ModuleNotFoundError: No module named 'conftest'`, only 313 of 501 tests collect, and the base branch collects 501
under the same flag.

**Approach:**
The reviewer's helper-module option. The clock constants, `BAD_ID_CASES`, `_ERRORS_FILE`, and the six helper functions move from `tests/conftest.py` to a new `tests/helpers.py`; `conftest.py` keeps only the four fixtures, which pytest discovers and injects by name, so no module imports `conftest` any more. `[tool.pytest.ini_options]` gains `pythonpath = ["tests"]` in `pyproject.toml`: it
puts `tests/` on `sys.path` for the session in every import mode, which is what the pytest docs' importlib section says a test-tree utility module needs. `conftest.py`'s `fixed_clock` imports `CLOCK` from `helpers`; the eight modules' import lines change from `conftest` to `helpers` and nothing else about them changes. Commit: `fix(tests): make the shared test utilities import-mode
independent`.

**Tests:**

- No new tests; the suite is the gate. 501 collected and 501 passed under the default mode and `--import-mode=prepend`, `--import-mode=append`, and `--import-mode=importlib`; coverage stays at 100%.
- CI-version linters (ruff 0.15.17, isort 8.0.1, black 26.5.1, flake8 7.3.0, mypy 2.1.0, pylint 4.0.6 CI-style at 10.00/10), pyright, pre-commit, JSCPD at threshold 0 (0 clones), and codespell are clean over the recursive file set.

**Risks & Trade-offs:**

- **`pythonpath` is session-global.** It puts `tests/` on `sys.path` for the run, so a module named `helpers` elsewhere would be shadowed by it; no such module exists here, and only test code imports from `tests/`.
- **Fixtures stay in `conftest.py`; utilities move.** The pytest docs draw exactly this line: fixtures "are discovered automatically by pytest", while utility modules "imported by other tests directly" are the ones importlib cannot see. The split keeps future fixtures working without touching `sys.path`.
- **Helper bodies are unchanged.** Only the module each value lives in changes, so the duplicate-code picture is unchanged: JSCPD reports 0 clones and pylint CI-style reports 10.00/10.

## [2026-12-12] Feature: ARCHITECTURE.md (#33)

**Objective:**
Add `ARCHITECTURE.md` per issue #33: the three layers and what belongs in each, the rule that they depend only downward, why `cli.py` stays one module, why there is no `Store` protocol, the known leaks, and links to decisions D1 to D6 and the M8 "Decided" block — links, not copies. `CLAUDE.md` and `README.md` each link to it, and `CLAUDE.md` no longer repeats the layer description.

**Approach:**
Branch `feature/add-architecture-md-33` (from `develop`). The plan is `docs/superpowers/plans/2026-12-12-architecture-md.md`; its pinned content and gates are
normative. One atomic commit per step, each with its own `SUMMARY.md` entry: paper, the file, the links, then verification and the remote. The issue's fourth
known leak (one piece of CLI wording in `location.py`) was removed in the review of PR #34, so the file records the three leaks that remain and the PR text
carries the correction. No pull request template exists, so the fourth acceptance criterion's template clause is vacuous; the same-pull-request rule goes into
`CLAUDE.md` instead.

**Tests:**
No new tests; the change is documentation, and the suite is the unchanged baseline (501 passed, 100% coverage) after every commit. The gates: the plan's Markdown gate (markdownlint 0.49.0, textlint 15.7.1 terminology, prettier 3.8.4, codespell 2.4.2, from the super-linter v8.7.0 image), `uv run pre-commit run --all-files`, and `uv run pytest --cov=task_tracker --cov-report=term -q`.

**Risks & Trade-offs:**

- **The issue's leak list is partly stale.** The fourth leak, one piece of CLI wording in `location.py`, was removed in the review of PR #34 (2026-11-15); the M8 "Decided" block records it. The file describes the current state, and the PR text carries the correction.
- **`CLAUDE.md` loses its module-placement detail** (the `list_path` and `_expanded` sentence and the layer bullets). It moves to `ARCHITECTURE.md`, the one description, and the same-pull-request rule keeps it current.
- **`AGENTS.md` still summarizes the architecture rules.** The issue scopes the de-duplication to `CLAUDE.md` and `README.md`, so `AGENTS.md` keeps its summary; a follow-up can point it at `ARCHITECTURE.md` if the owner wants one less copy.
- **The gate runs the linters from the CI image, not through `act`.** `act` is not installed here; the documented `act` command pulls the same `super-linter/super-linter:v8.7.0` image, and `docker run` gives the same linters at the same versions.

## [2026-12-12] Feature: M9 versioned changelog visibility

**Objective:**
Make the automatically generated, versioned `CHANGELOG.md` discoverable and verifiable for the `v0.2.0` release without creating a second release-notes source.

**Approach:**
Keep the changelog generator and release workflow unchanged. Add `[Changelog](CHANGELOG.md)` after the `README.md` badge block, and add the same two unchecked acceptance criteria to M9 in `docs/implementation-plan.md` and GitHub issue #13.
The first checks the generated `0.2.0` heading, actual release date, and applicable Added, Fixed, and Changed sections since `v0.1.0`; the second opens `README.md` on `main` and `develop` after release and merge-back to confirm that the link resolves to the generated root changelog.

**Tests:**

- Run the README-link and two M9-criteria grep checks before editing and confirm each fails for the missing text, then rerun them and confirm exactly one match and the required placement for each criterion.
- Run `./scripts/test_bump_version.sh` to verify the existing generator's Added, Fixed, Changed, and chore-only behavior.
- Run `uv run pytest` and `uv run pre-commit run --all-files`; run the full `act` build job when available or Step 10's portable direct Super Linter Docker fallback otherwise, with `COMMON_GIT_DIR` derived through `git rev-parse --git-common-dir` and `pwd -P`. Repeat the documentation checks if a formatting hook changes Markdown.

**Risks & Trade-offs:**

- The `README.md` link may have no target on the release branch. The post-merge release workflow creates `CHANGELOG.md` on `main`, and the merge back to `develop` makes it available there; do not create a placeholder or hand-edit generated entries. The final M9 criterion opens `README.md` on both branches after those steps and confirms that the link resolves.
- Generated entry wording depends on Conventional Commit messages. Keeping the existing generator preserves one source of truth and avoids a separate manual release-notes step.

[ast]: https://docs.python.org/3/library/ast.html
[namespace packages]: https://docs.python.org/3/reference/import.html#namespace-packages
[uv build backend]: https://docs.astral.sh/uv/concepts/build-backend/
[pytest-cov changelog]: https://pytest-cov.readthedocs.io/en/latest/changelog.html
[pathlib]: https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir
[cmdline]: https://docs.python.org/3/using/cmdline.html#controlling-color
[coverage fail_under]: https://coverage.readthedocs.io/en/latest/config.html#report-fail-under
[coverage patch]: https://coverage.readthedocs.io/en/latest/config.html#run-patch
