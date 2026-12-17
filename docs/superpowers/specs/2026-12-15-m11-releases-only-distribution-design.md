# M11 (reduced scope): Native distribution via GitHub Releases

**Date:** 2026-12-15
**Status:** Approved in conversation with the project owner (scope reduced 2026-12-15)
**Amended:** 2026-12-16 — the draft release and its human approval gate, described below, are withdrawn by the owner: the workflow publishes the release, and merging the release pull request is the approval.
**Superseded in part:** 2026-12-16 — the owner now requires native installers and Homebrew (M12 in `docs/implementation-plan.md`).
**Issue:** rgoshen/task-tracker#46 — must be amended to match this reduced scope when implemented.

## Intent and why

Issue #46 asked for four public distribution paths: PyPI, Homebrew, a Windows
package channel, and standalone binaries. The project owner reduced the scope on
2026-12-15: **ship standalone binaries on versioned GitHub Releases only.**
PyPI publishing, a Homebrew tap, and WinGet are deferred — they can each be
added later without touching the release artifacts. This keeps M11 to the
lowest-machinery path that still delivers "install without Python," which is
the right size for a solo-maintained project.

## Goals

- A versioned GitHub Release for each release carries one standalone
  one-file executable per approved platform, with SHA-256 checksums.
- The release pipeline is the only normal producer of public artifacts:
  triggered by the existing tag path, gated by a human approval step, and it
  verifies version consistency across `pyproject.toml`, `CHANGELOG.md`, and
  the Git tag.
- CI runs the full test suite on every approved native platform, and the PR
  pipeline validates package metadata and the contributor `uv tool install .`
  path without publishing anything.
- `README.md` distinguishes contributor installation from the standalone download
  path, with uninstall instructions and the documented signing trade-offs.
- `docs/implementation-plan.md` gains an M11 section, and issue #46 is amended
  to the reduced scope, as part of this work.
- **M11 ends by cutting a real release end-to-end** (owner decision,
  2026-12-15): a `release/*` → `main` merge produces the tag, the pipeline
  builds and drafts, and the owner publishes it. There are qualifying
  `feat`/`fix` commits since `v0.2.0`, so `bump-version.sh` yields a genuine
  bump (likely `v0.3.0`). This is the only way the acceptance criteria are
  observable; no gate-bypass test path is added, because the consistency gate
  is the safety being verified.

## Non-goals (deferred, deliberately)

- PyPI publication; `uv tool install task-tracker` / `uvx task-tracker`.
- Homebrew tap and formula.
- WinGet (or Scoop) manifest.
- Code signing and macOS notarization (see Decision 6).
- Backfilling artifacts for the existing `v0.2.0` tag. Artifacts start with
  the next versioned release.
- Windows ARM64 and macOS Intel targets (Decision 3).

## Constraints

- Python floor stays `>=3.14`; `.python-version` pins 3.14.7 for builds.
- Runtime dependencies stay empty. PyInstaller is a **build-only** dependency
  and must not enter `dependencies` or the installed package.
- No secrets in the repository; signing credentials do not exist yet because
  signing is deferred. The release workflow uses the built-in `GITHUB_TOKEN`.
  `version-bump.yml` is edited as part of this work (it gains a step invoking
  the release workflow); its tagging behavior is unchanged.
- `uv tool install .` remains the contributor path and is not replaced.
- Existing CI conventions hold: top-level `permissions: {}`, job-level minimal
  permissions, SHA-pinned actions with version comments, super-linter
  (yamllint, shellcheck) cleanliness for new workflow YAML and scripts.
- GitFlow: work lands via `feature/` branches and PRs into `develop`; the
  release path is the existing `release/*`/`hotfix/*` → `main` merge that
  `version-bump.yml` already tags.

## Decisions (owner-approved 2026-12-15)

1. **Packaging tool: PyInstaller.** Supports Python 3.14 (6.15+); the
   stdlib-only project avoids its usual hook-maintenance weakness. Briefcase
   rejected (GUI/mobile-oriented, heavyweight for a CLI); Nuitka rejected
   (slow builds, marginal gain for a tiny CLI).
2. **Artifact shape: one-file executable** (`--onefile`). One binary per
   platform keeps download, checksum, and install UX simple. Accepted trade-off:
   ~100–300 ms self-extraction startup and a higher chance of antivirus
   false positives, both documented in `README.md`.
3. **Architecture matrix: four native runners.**
   `windows-latest` (Windows x64), `macos-latest` (macOS ARM64),
   `ubuntu-latest` (Linux x64), `ubuntu-24.04-arm` (Linux ARM64). PyInstaller
   cannot cross-compile, so each target builds and tests on its native runner.
   Linux binaries carry the build runner's glibc floor; `README.md` states the
   expectation instead of promising every distro.
4. **Windows channel: deferred.** Direct GitHub Release download is the only
   Windows path for now. (WinGet was chosen as primary in discussion, then
   dropped with the scope reduction; the decision is recorded here so it is
   not relitigated.)
5. **Homebrew: deferred.** No tap repository. (The prebuilt-artifact formula shape
   was chosen in discussion, then dropped with the scope reduction.)
6. **Signing/notarization: deferred.** macOS Gatekeeper and Windows SmartScreen
   will warn on first run. `README.md` documents the workarounds (right-click →
   Open / `xattr -d com.apple.quarantine` on macOS; "More info → Run anyway"
   on Windows) and relies on SHA-256 checksums for integrity. Signing can be
   added later as a pipeline change without altering any user-facing path.

## Design

### Packaging configuration (in-repo, PR-reviewed)

- A PyInstaller spec file (or thin build script wrapping one) lives in the
  repository and is reviewed like any other build configuration. It names the
  entry point (`task_tracker:main` console script semantics: the frozen program
  calls `main()` and propagates its return code as the exit code), sets the
  output name template, and enables one-file mode.
- PyInstaller goes in a dedicated dev dependency group (e.g.
  `[dependency-groups] native` or the existing `dev` group — builder's call),
  never in `dependencies`. `uv.lock` records it.
- Artifact naming (builder may refine, but must be stable and documented):
  `task-tracker-<version>-<os>-<arch>` with `.exe` on Windows, e.g.
  `task-tracker-0.3.0-macos-arm64`, `task-tracker-0.3.0-windows-x64.exe`,
  `task-tracker-0.3.0-linux-x64`, `task-tracker-0.3.0-linux-arm64`.

### Release pipeline (`.github/workflows/release.yml`, new)

- **Trigger:** `workflow_call` — `version-bump.yml` invokes this workflow as a
  reusable workflow immediately after it pushes the `v*` tag. A tag-push
  trigger alone cannot work: GitHub suppresses workflow runs for events
  produced by the built-in `GITHUB_TOKEN` (anti-recursion), and the bump job
  pushes the tag with that token. The reusable-workflow call is not suppressed,
  needs no PAT or extra secret, and keeps the single versioning path.
  `release.yml` also carries a `workflow_dispatch` trigger with a tag input
  for manual and disaster-recovery runs (re-running a dispatch is easy;
  re-triggering a tag push is not). Builder's call whether the dispatch path
  re-runs the consistency gate (it should — the gate is the safety, not
  friction).
- **Version consistency gate:** before building, fail if the tag version does
  not equal `pyproject.toml` version and does not appear as the leading entry
  in `CHANGELOG.md`.
- **Build matrix:** the four runners from Decision 3, each running
  `uv sync --locked`, the full test suite, then the PyInstaller build and a
  packaged-CLI smoke test: `--help`, `add`, `list`, `update`, `delete` in a
  scratch directory (matching the issue's acceptance criteria).
- **Checksums:** a SHA-256 file per artifact (or one combined
  `SHA256SUMS`), uploaded with the artifacts.
- **Draft release:** the workflow creates a **draft** GitHub Release with all
  artifacts and checksums using `GITHUB_TOKEN` (`contents: write`).
- **Human approval gate:** publication is the maintainer clicking "Publish
  release" in the GitHub UI. The draft state is the approval gate; the
  workflow never publishes automatically. (If a machine-checked gate is later
  wanted, a protected environment can be added then; the draft suffices now.)
- Build-only dependencies and any future signing credentials stay confined to
  this workflow; contributor and PR workflows never build release artifacts.
- Manual local builds are documented **only** as disaster recovery, in the
  workflow comments and `README.md`, not as the normal path.

### CI changes

- `tests.yml`: extend the pytest job to the four-platform matrix so every
  approved platform runs the suite on push and PR. (Smoke-testing packaged
  binaries stays release-only; PRs get a lightweight dry-run at most.)
- **Cross-platform failure policy** (owner decision, 2026-12-15): the full
  four-platform matrix is a commitment, not a target. Test-infrastructure
  failures on Windows or Linux ARM are fixed within M11. If a failure points
  at real product behavior differing from an accepted assumption — notably the
  Windows `msvcrt` locking path, which M10 pinned with injection tests and
  "documented as assumed" — work stops and the finding goes to the owner
  before any change to `locking.py` behavior or to the matrix. No silent
  shrink, no silent product change.
- PR pipeline additions (in `tests.yml` or a small new workflow):
  - package metadata validation: `uv build` produces a wheel and sdist cleanly;
  - contributor path smoke test: `uv tool install .` in a temp venv-less
    environment, then run `task-tracker --help`.
- Coverage conventions unchanged (`--cov-fail-under=95`,
  `patch = ["subprocess"]`). Note for the builder: frozen binaries run as
  subprocesses that emit no coverage data; keep coverage measurement on the
  source-level test runs, not the smoke tests.

### Documentation

- `README.md`: an installation section with exactly two public paths —
  contributor (`git clone` + `uv tool install .`) and standalone download
  (pick the asset for your platform from the latest GitHub Release; verify
  SHA-256; make executable on POSIX). Uninstall instructions for each path
  (`uv tool uninstall task-tracker`; delete the binary). Document the deferred
  signing trade-offs and workarounds, the glibc expectation for Linux, and the
  startup-time trade-off of one-file builds.
- `docs/implementation-plan.md`: add an M11 section recording the six
  decisions and the scope reduction, in the same decided-by format as D1–D6.
- Issue #46: amend body (or a comment plus checklist edits) so its acceptance
  criteria match the reduced scope; mark deferred criteria as deferred with a
  pointer to this design doc.
- `TODO.md` entry for the milestone and `SUMMARY.md` entries per commit, per
  repository convention.

## Left to the builder

- Exact spec-file vs build-script shape, and where the build command is wired.
- Workflow YAML details: job naming, action pinning versions, concurrency,
  permissions granularity, artifact upload mechanics.
- Whether the consistency gate lives inline in the workflow or in a small
  script under `scripts/` (a script is testable with the existing
  `test_bump_version.sh` pattern; inline is fewer moving parts).
- How the smoke test drives the frozen binary (shell one-liner vs script).
- The exact dependency-group placement for PyInstaller.

## External prerequisites

None for this scope. (When PyPI is un-deferred later, trusted publishing must
be configured on pypi.org for this repository — an owner step, recorded here
so it is not forgotten.)
