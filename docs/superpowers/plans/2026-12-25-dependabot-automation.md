# Dependabot Automation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Changed after review (2026-12-25):** Task 1 was dropped, and with it the two-pull-request delivery. Dispatched checks do not satisfy a required check, so the maintainer removes the requirement instead. See the spec's bot push section.

**Goal:** Merge minor and patch dependency updates into `develop` unattended, bring `main` up to date, and release when a shipped dependency changes.

**Architecture:** First make every bot push pass the `Branch Naming` rule. Then add pure decision rules (`scripts/dependabot_rules.py`), a thin `git`/`gh` driver (`scripts/dependabot_sweep.py`), and one daily workflow that merges, verifies, lands, and releases in a single run.

**Tech Stack:** GitHub Actions, Dependabot (`uv`, `github-actions`), Python 3 standard library (`tomllib`), Bash, `gh`, pytest.

**Spec:** `docs/superpowers/specs/2026-12-25-dependabot-automation-design.md`

## Global Constraints

- Delivery is two pull requests into `develop`: Task 1 on `bugfix/checked-bot-push`, Tasks 2 to 6 on `feature/dependabot-automation`, after Task 1 merges.
- Conventional Commits. No co-author or AI-generation lines. Prepend a `SUMMARY.md` entry before every commit.
- Test first: watch each test fail for the expected reason before implementing.
- Python in `scripts/` uses the standard library only and passes ruff, pyright, and the super-linter Python set described in `CLAUDE.md`.
- Third-party actions stay pinned to full commit SHAs with a version comment. Workflows start from `permissions: {}`.
- A job holding a write token never runs `uv sync` or imports a dependency.
- Look up `gh`, Actions, and Dependabot behavior with Context7 before writing it.
- `cooldown: default-days: 7` on both ecosystems. Majors are never merged by automation.
- Shipped dependencies are exactly `pyinstaller` and `pyinstaller-hooks-contrib`.

## Review Focus

1. A change outside `uv.lock`, such as the `uv_build` pin in `[build-system]`: expected to be held (Task 2).
2. A pull request head that moves after its checks were read: the merge is refused (Task 3).
3. A run that dies after merging to `main` but before tagging: the next run tags and releases (Task 3).
4. A `release/X.Y.Z` branch or pull request left by a failed run: reused, not a permanent failure (Task 3).
5. A re-run check with an older failure and a newer success, or a `skipped` expected check: latest result counts, and `skipped` is not success (Task 2).

---

### Task 1: Bot pushes that satisfy the branch rules

**Files:**

- Create: `scripts/push-checked.sh`, `tests/test_push_checked.py`
- Modify: `.github/workflows/release.yml` (`formula` job), `.github/workflows/version-bump.yml` (`release` job), `tests/test_release_workflows.py`, `CLAUDE.md`

**Interfaces:**

- Produces: `./scripts/push-checked.sh <rev> <branch>`, run from a checkout with `GH_TOKEN` set and `actions: write`. It pushes `<rev>` to `bugfix/bot-<GITHUB_RUN_ID>-<short sha>`, runs `gh workflow run branch-naming.yml --ref <temp>`, waits for that run, pushes the same SHA to `<branch>`, and always deletes the temporary branch. Exit 0 only if `<branch>` was updated. Never forces.

- [ ] **Step 1: Write the failing tests** in `tests/test_push_checked.py`, skipped on Windows, using a local bare repository as `origin` and a fake `gh` script first on `PATH` that logs its arguments and whose `run watch` exit code is set by an environment variable:

```python
def test_a_passing_check_moves_the_protected_branch(scratch):
    assert scratch.push("HEAD", "main", check_exit=0).returncode == 0
    assert scratch.remote_sha("main") == scratch.head
    assert scratch.remote_branches() == {"main"}
    assert "workflow run branch-naming.yml" in scratch.gh_log()


def test_a_failing_check_leaves_the_protected_branch_unmoved(scratch):
    assert scratch.push("HEAD", "main", check_exit=1).returncode != 0
    assert scratch.remote_sha("main") == scratch.base
    assert scratch.remote_branches() == {"main"}


def test_a_run_that_never_appears_fails(scratch):
    assert scratch.push("HEAD", "main", run_listed=False).returncode != 0
    assert scratch.remote_sha("main") == scratch.base
```

Also in `tests/test_release_workflows.py`: `test_release_pushes_go_through_the_checked_push` asserts `release.yml` contains `./scripts/push-checked.sh` and no `git push origin main` or `git push origin HEAD:develop`.

- [ ] **Step 2: Run** `uv run pytest tests/test_push_checked.py tests/test_release_workflows.py -v`. Expected: FAIL, script missing.
- [ ] **Step 3: Implement the script** (tab-indented, `set -euo pipefail`). Find the run with `gh run list --workflow branch-naming.yml --commit <sha> --event workflow_dispatch --json databaseId`, retrying up to 30 times with `PUSH_CHECKED_DELAY` seconds between (default 2, tests set 0); wait with `gh run watch <id> --exit-status`. Delete the temporary branch from an `EXIT` trap.
- [ ] **Step 4: Wire it in.** In the `formula` job, replace both pushes (keep the `develop` warning on failure), set `GH_TOKEN`, and add `actions: write`. Add `actions: write` to the `release` job in `version-bump.yml`, the caller.
- [ ] **Step 5: Run** `uv run pytest && uv run pre-commit run --all-files`. Expected: PASS.
- [ ] **Step 6: Commit** `fix(release): check bot commits before pushing to protected branches`, then open the pull request into `develop` once the user says to push.

### Task 2: Decision rules

**Files:**

- Create: `scripts/dependabot_rules.py`, `tests/test_dependabot_rules.py`

**Interfaces:**

- Produces (the test module puts `scripts/` on `sys.path`):
  - `level(old: str, new: str) -> str | None`: `"patch"`, `"minor"`, `"major"`, or `None` if unparsable or not newer. For `0.x`, a minor step is `"major"`.
  - `Change(name: str, old: str | None, new: str | None)`, and `changes(old_lock: str, new_lock: str) -> list[Change]`. A package with several versions compares the version sets; unless exactly one becomes one, `old` or `new` is `None`.
  - `is_shipped(found: list[Change]) -> bool`
  - `update_hold(old_lock, new_lock, old_pyproject, new_pyproject: str, files: list[str]) -> str | None`: why this difference needs a human, or `None`. Used for both a pull request and `main..develop`.
  - `PullRequest(author: str, cross_repository: bool, commit_authors: list[str], checks: list[tuple[str, str, str]])` (name, conclusion, completed time), and `pull_request_hold(pr) -> str | None`.
  - `DEPENDABOT = "dependabot[bot]"` (normalize `gh`'s `app/dependabot` to it), `EXPECTED_CHECKS: tuple[str, ...]`: `Run pytest (ubuntu-latest)`, `Run pytest (ubuntu-24.04-arm)`, `Run pytest (macos-latest)`, `Run pytest (windows-latest)`, `Lint`, `Validate package and contributor install`, `Install the packages (linux-x64)`, `Install the packages (linux-arm64)`,
    `Install the packages (macos-arm64)`, `Branch Naming`.

- [ ] **Step 1: Write the failing tests**

```python
@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        ("4.2.1", "4.3.0", "minor"),
        ("4.2.1", "4.2.2", "patch"),
        ("3.32.5", "4.2.1", "major"),
        ("0.16.6", "0.17.0", "major"),
        ("0.16.6", "0.16.7", "patch"),
        ("9.2", "9.3", "minor"),
        ("1.0.0", "1.0.0rc1", None),
        ("4.3.0", "4.2.1", None),
    ],
)
def test_level(old, new, expected): ...
```

Each of these builds small lock and `pyproject.toml` strings and asserts `update_hold(...)` is not `None`, with the named package or file in the message: an indirect major; an added package; a removed package; an unparsable version; a `[build-system]` change; no version change at all; a file other than `pyproject.toml` and `uv.lock`. A minor direct plus patch indirect update returns `None`.

For `pull_request_hold`: another author; a fork; a human commit on the branch; each expected check missing (parametrized); one pending; one `skipped`; an old failure followed by a newer success returns `None`.

`test_is_shipped`: true for `pyinstaller-hooks-contrib`, false for `ruff`. `test_expected_checks_match_the_workflows`: every name in `EXPECTED_CHECKS` is a job name in `.github/workflows/` with its matrix value expanded.

- [ ] **Step 2: Run** `uv run pytest tests/test_dependabot_rules.py -v`. Expected: FAIL, module missing.
- [ ] **Step 3: Implement.** `tomllib` for both files. Accept only dotted integers as versions (missing parts are zero).
- [ ] **Step 4: Run** the same command. Expected: PASS.
- [ ] **Step 5: Commit** `feat(release): decide which dependency updates merge unattended`

### Task 3: The sweep driver

**Files:**

- Create: `scripts/dependabot_sweep.py`, `tests/test_dependabot_sweep.py`

**Interfaces:**

- Consumes: everything in Task 2; `scripts/push-checked.sh`; `scripts/bump-version.sh`.
- Produces: `python3 scripts/dependabot_sweep.py <command> [--dry-run]`, all `git`/`gh` calls going through one `run(args: list[str]) -> str` that tests replace.
  - `merge`: retarget, then merge eligible pull requests one at a time.
  - `plan`: writes `action=none|promote|release|tag`, `sha=<develop or main sha>` to `$GITHUB_OUTPUT`.
  - `land --action <a> --sha <s>`: writes `tag=vX.Y.Z` when a release is due, else nothing.
  - Every command appends its decisions and reasons to `$GITHUB_STEP_SUMMARY`.

- [ ] **Step 1: Write the failing tests** with a recording fake `run`:

| Test                                                           | Asserts                                                       |
| -------------------------------------------------------------- | ------------------------------------------------------------- |
| `test_merge_pins_the_checked_head`                             | merge call contains `--match-head-commit <sha>` and `--merge` |
| `test_a_shipped_update_merges_as_a_fix`                        | `--subject` starts with `fix(deps):`                          |
| `test_a_tooling_update_keeps_the_default_subject`              | no `--subject`                                                |
| `test_a_refused_merge_is_reported_and_the_rest_continue`       | second pull request still merged                              |
| `test_a_security_update_against_main_is_retargeted`            | `gh pr edit <n> --base develop`; a major one is not           |
| `test_a_feature_commit_on_develop_blocks_promotion`            | `action=none`                                                 |
| `test_a_hand_merged_major_blocks_promotion`                    | `action=none`                                                 |
| `test_a_tooling_change_promotes`                               | `action=promote`                                              |
| `test_a_shipped_change_with_a_fix_commit_releases`             | `action=release`                                              |
| `test_a_shipped_change_without_a_fix_commit_holds`             | `action=none`, reason says so                                 |
| `test_an_untagged_release_commit_on_main_is_tagged`            | `action=tag`                                                  |
| `test_land_refuses_when_develop_moved`                         | no writes, non-zero exit                                      |
| `test_land_reuses_an_existing_release_branch_and_pull_request` | no second `git push` of the branch, no `gh pr create`         |
| `test_dry_run_writes_nothing`                                  | no `merge`, `edit`, `push`, `create`, or `tag` call           |

- [ ] **Step 2: Run** `uv run pytest tests/test_dependabot_sweep.py -v`. Expected: FAIL.
- [ ] **Step 3: Implement.** Rules for `plan`, in order: `main` has a `chore(release): vX.Y.Z` commit whose tag is missing → `tag`; `develop` adds nothing to `main` → `none`; a non-merge commit in `origin/main..origin/develop` not authored by `DEPENDABOT`, or `update_hold` on the overall difference → `none`;
      a shipped version differs from the last tag's `uv.lock` → `release` (or hold without a `fix(deps):` commit); else `promote`.
      `promote`: `gh workflow run branch-naming.yml --ref develop`, wait, open or reuse the `develop` to `main` pull request, merge with `--match-head-commit`, then `push-checked.sh origin/main develop`.
      `release`: create or reuse `release/X.Y.Z` with `bump-version.sh` and `chore(release): vX.Y.Z` as `github-actions[bot]`, then the same pull request steps, then tag the merge commit and write `tag`. `release.yml` brings `develop` up to date.
      `tag`: tag `sha` and write `tag`.
- [ ] **Step 4: Run** the tests. Expected: PASS.
- [ ] **Step 5: Commit** `feat(release): drive dependency updates from merge to tag`

### Task 4: Call tests and packaging on a chosen commit

**Files:**

- Modify: `.github/workflows/tests.yml`, `.github/workflows/package.yml`, `tests/test_release_workflows.py`

**Interfaces:**

- Produces: both accept `workflow_call` with `inputs.ref` (string, optional).

- [ ] **Step 1: Write the failing test** `test_tests_and_packaging_can_verify_a_given_commit`: each file contains `workflow_call:`, every `actions/checkout` step has `ref: ${{ inputs.ref }}`, and the groups are `tests-${{ inputs.ref || github.ref }}` and `package-${{ inputs.ref || github.ref }}`.
- [ ] **Step 2: Run** `uv run pytest tests/test_release_workflows.py -v`. Expected: FAIL.
- [ ] **Step 3: Make the changes**, keeping `push` and `pull_request`.
- [ ] **Step 4: Run** the tests. Expected: PASS, including the existing no-`github.workflow` group test.
- [ ] **Step 5: Commit** `ci(release): make tests and packaging callable for a commit`

### Task 5: The sweep workflow

**Files:**

- Create: `.github/workflows/dependabot-sweep.yml`
- Modify: `tests/test_release_workflows.py`

**Interfaces:**

- Consumes: Task 3 commands and outputs, Task 4 `ref` inputs, `release.yml` input `tag`.

- [ ] **Step 1: Write the failing tests** asserting: `schedule` cron `17 9 * * *`; `workflow_dispatch` boolean `dry_run`; concurrency group `cut-release` with `cancel-in-progress: false`; the `land` job `needs` both verify jobs; `release.yml` is called with `tag`; the file contains no `uv sync`.
- [ ] **Step 2: Run** them. Expected: FAIL, file missing.
- [ ] **Step 3: Write the jobs.**

| Job                | Does                                          | Permissions                                     | Runs when                                       |
| ------------------ | --------------------------------------------- | ----------------------------------------------- | ----------------------------------------------- |
| `merge`            | `merge`, then `plan`; outputs `action`, `sha` | `contents: write`, `pull-requests: write`       | always                                          |
| `tests`, `package` | call Task 4 workflows with `ref: sha`         | `contents: read`                                | `action` is `promote` or `release`, not dry run |
| `land`             | `land`; output `tag`                          | `contents`, `pull-requests`, `actions`: `write` | both passed, or `action` is `tag`; not dry run  |
| `release`          | call `release.yml`                            | `contents: write`, `actions: write`             | `tag` not empty                                 |

`land` needs `if: ${{ !cancelled() && ... }}`, because the verify jobs are skipped for `tag`. Checkouts use `main` with `fetch-depth: 0`; write jobs install `uv` with the pinned `setup-uv`.

- [ ] **Step 4: Run** `uv run pytest && uv run pre-commit run --all-files`, then `act push -j build --container-architecture linux/amd64 --env RUN_LOCAL=true --env DEFAULT_BRANCH=main`. Expected: PASS.
- [ ] **Step 5: Commit** `feat(release): sweep dependabot updates daily`

### Task 6: Turn Dependabot on and document it

**Files:**

- Create: `.github/dependabot.yml`
- Modify: `tests/test_release_workflows.py`, `README.md`, `CONTRIBUTING.md`, `CLAUDE.md`, `docs/implementation-plan.md` (milestone M17), `TODO.md`

- [ ] **Step 1: Write the failing test** `test_dependabot_waits_a_week_and_targets_develop`: two `package-ecosystem` entries (`uv`, `github-actions`), each with `target-branch: develop`, `interval: weekly`, and `default-days: 7`; groups `shipped` and `tooling` with `update-types` `minor` and `patch` only.
- [ ] **Step 2: Run** it. Expected: FAIL.
- [ ] **Step 3: Write the file** per the spec: prefix `chore(deps)`; `shipped` patterns are the two shipped packages; `tooling` is `"*"` with those excluded.
- [ ] **Step 4: Document** what merges alone, what waits for a human, that majors always need review, the security-update exception to the 7 days, the dry-run dispatch, and recovery (re-run the sweep). Ask the user before creating the M17 GitHub issue.
- [ ] **Step 5: Run** the full checks, plus markdownlint and textlint on changed Markdown. Expected: PASS.
- [ ] **Step 6: Commit** `ci(deps): enable dependabot with a seven day wait`, then push and open the pull request once the user says to.

## After merge (needs the user)

Nothing is active until these files reach `main` through a normal release. Then dispatch the sweep with `dry_run` on and read the summary before the first scheduled run. The first live run is what confirms the push path under the real rulesets and whether a retargeted security pull request stays open.
