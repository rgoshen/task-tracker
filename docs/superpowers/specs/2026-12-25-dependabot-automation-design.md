# Dependabot automation design

## Intent

Dependency updates should flow on their own: Dependabot opens them, minor and patch ones merge into `develop`, `main` catches up, and a release goes out when what users download changes.
Major updates always require human review and merging.

## Goals

- Minor and patch `uv` updates merge into `develop` without a click, only when every check passed.
- `main` follows automatically when `develop` differs from it by dependency updates alone.
- A change to a shipped dependency (`pyinstaller`, `pyinstaller-hooks-contrib`) publishes a patch release, end-to-end.

## Non-goals

- Auto-merging major updates or GitHub Actions updates.
- A GitHub App, a personal access token, or a new secret.
- Changing branch rulesets or repository settings.

## Anti-goals

- Unreleased feature work reaching `main` or a release because a dependency moved.
- A missing check counting as a passing one.
- A job that holds a write token running code from a dependency (no `uv sync` there).

## Constraints

- A push, merge or pull request made with `GITHUB_TOKEN` starts no other workflow (`workflow_dispatch` excepted), so one run does merge, verification, promotion and release.
- Scheduled workflows run from the default branch (`main`), and Dependabot reads `dependabot.yml` there. Nothing takes effect until both files reach `main` through a normal release.
- `main` and `develop` require the `Branch Naming` check on any commit pushed to them.
- `GITHUB_TOKEN` cannot change files under `.github/workflows/`.
- Security updates always target `main`, and `cooldown` does not apply to them.
- All current dependencies are development or build tools; `dependencies` is empty.

## Approaches

| Approach                                    | Trade-off                                                                                  | Verdict    |
| ------------------------------------------- | ------------------------------------------------------------------------------------------ | ---------- |
| One scheduled job                           | No secret or ruleset change; up to a day's delay; the job judges what is green             | **Chosen** |
| GitHub native auto-merge plus a promote job | GitHub enforces the gate; needs new settings and required checks that may block bot pushes | Rejected   |
| GitHub App token and event chain            | Immediate; a long-lived key with write access to `main`                                    | Rejected   |

## Decisions

### `.github/dependabot.yml`

- `uv` ecosystem, weekly, `target-branch: develop`.
- Two groups, both `minor` and `patch` only: `shipped` (`pyinstaller`, `pyinstaller-hooks-contrib`) and `tooling` (everything else). Majors arrive as separate pull requests.
- `cooldown: default-days: 7` on both ecosystems: no new patch, minor, or major version is proposed until it is 7 days old, so a bad or compromised version has a week to be noticed. GitHub does not apply this to security updates.
- `github-actions` ecosystem, weekly, `target-branch: develop`, left for manual merge.
- Commit prefix `chore(deps)`.

### `.github/workflows/dependabot-sweep.yml`

Daily schedule plus `workflow_dispatch` with a `dry_run` input. It shares the `cut-release` concurrency group.
Each run works from the repository's current state, so a failed run is retried by the next one.

1. **Retarget** open Dependabot security pull requests from `main` to `develop` when they are minor or patch. This includes shipped dependencies, which then release in the same run.
2. **Merge** each eligible pull request into `develop`, one at a time, rechecking mergeability between them. Eligible means all of:
   - authored by `dependabot[bot]`, from this repository, every commit by Dependabot;
   - only `pyproject.toml` and `uv.lock` changed;
   - every package whose version differs in `uv.lock`, direct or indirect, is a minor or patch step, worked out from the old and new versions (for `0.x`, a minor step counts as major; a version that cannot be parsed, or an added or removed package, is held). The commit metadata is not used: past security updates carry no `update-type`;
   - the expected checks (tests on four platforms, lint, packaging, `Branch Naming`) are present and successful.

   A `shipped` update gets the merge subject `fix(deps): ...`, so `bump-version.sh` counts it as a patch with no change to the script.

3. **Decide** whether to promote: every non-merge commit in `main..develop` is Dependabot's and passes the same minor-or-patch rule as step 2, and the difference touches only `pyproject.toml` and `uv.lock`. A hand-merged major therefore waits for the next manual release. Otherwise stop; the updates ride along with the next manual release.
4. **Verify** the exact `develop` SHA by calling `tests.yml` and `package.yml` as reusable workflows. Both gain `workflow_call` with a `ref` input, because a called workflow otherwise checks out the caller's ref. Their concurrency groups must also differ when called, or one cancels the other (the trap `release.yml` documents).
   This is the real gate: the merged combination was never tested as pull requests.
5. **Release or promote.**
   - A shipped dependency in `uv.lock` differs from the last tag and `develop` holds a `fix(deps):` commit for it (without one, the run holds and says so): run `bump-version.sh` on `release/X.Y.Z`, open the pull request to `main`, dispatch `branch-naming.yml` on it, merge, tag the merge commit, and call `release.yml`.
     The tag and release happen in this run because the merge starts no `version-bump.yml`.
   - Otherwise: dispatch `branch-naming.yml` on `develop` (the sweep's merge commits have no checks), merge `develop` into `main` by pull request, then fast-forward `develop` to `main`.

The job writes a run summary saying why each pull request was merged or held.

The eligibility and promotion rules live in `scripts/dependabot_rules.py`, so they can be tested without GitHub. Python rather than Bash, because the rules read TOML.

### Bot pushes under the branch rules

**Blocked (2026-12-25, review):** the fix described here does not work. GitHub's "Troubleshooting required status checks" page says checks from a `workflow_dispatch` run do not satisfy a required check in a ruleset.
That covers the formula push, the sweep's pull requests into `main`, and the existing dispatch in `cut-release.yml`. A replacement needs the maintainer's decision; nothing here may ship before it.

`release.yml` pushes its formula commit straight to `main` and `develop`, and that commit has no checks.
The rulesets were last updated after the v0.7.0 push, so this path has not run under them and is expected to be rejected.
Fix: a small shared script pushes the commit to a temporary `bugfix/bot-*` branch, dispatches `branch-naming.yml`, waits for success, pushes the same SHA to the protected branch, and deletes the temporary branch.
The sweep's own pushes use it too. Every job that runs it, and every workflow that calls such a job, grants `actions: write`. This ships first, as its own pull request.

## Testing

- pytest tests, written first: major held, `0.x` minor held, indirect major held, unparsable version held, missing check held, pending check held, human commit on the branch held, extra file held, feature commit on `develop` blocks promotion, shipped change releases, tooling change only promotes.
- A `dry_run` dispatch lists every decision and writes nothing.
- The push script is checked against a local bare repository; its behavior under the real rulesets is confirmed by the first live run.

## Risks

- A bad PyInstaller release passes tests and publishes with no human check. The waiting period and the package install checks reduce this; they do not remove it. Security updates skip the waiting period and still release the same day, chosen so users get fixes without waiting.
- A hand-merged major or GitHub Actions update on `develop` pauses automatic promotion until the next manual release, by design.
- Whether Dependabot keeps a retargeted security pull request open is unverified. If it does not, those stay manual.
- Scheduled workflows in an inactive public repository are disabled by GitHub after a period without activity.

## Left to the builder

Script structure, how check results are read, summary format, and exact schedule times.
