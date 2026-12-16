# M11 Releases-Only Distribution Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship standalone one-file PyInstaller binaries for task-tracker on four native platforms via versioned GitHub Releases, with a release pipeline gated by human approval, four-platform CI, and a hardened PR pipeline — then cut a real release end-to-end.

**Architecture:** `version-bump.yml` (existing) tags `main`; it gains a job that invokes a new `release.yml` as a reusable workflow (`workflow_call`), because GitHub suppresses workflow runs for tag pushes made with `GITHUB_TOKEN`. `release.yml` gates on version consistency, builds/tests/smoke-tests on four native runners, hashes artifacts, and creates a **draft** release the owner
publishes manually. Packaging lives in a thin `scripts/build-artifact.sh` (no committed spec — `.gitignore` ignores `*.spec`) plus a tiny frozen entry script.

**Tech Stack:** PyInstaller (build-only dev group), GitHub Actions, uv, gh CLI (preinstalled on runners), existing pytest/ruff/pyright/shellcheck/shfmt/super-linter.

**Spec:** `docs/superpowers/specs/2026-12-15-m11-releases-only-distribution-design.md` (owner-approved 2026-12-15). Issue #46 was amended to the reduced scope on 2026-12-15 before this plan.

## Global Constraints

- Python floor `>=3.14`; `.python-version` pins 3.14.7. Runtime `dependencies = []` stays empty; PyInstaller is build-only (`[dependency-groups] native`).
- No secrets in the repository; workflows use the built-in `GITHUB_TOKEN` only.
- Workflow conventions (copy from `tests.yml`): leading `---`, `on: # yamllint disable-line rule:truthy`, top-level `permissions: {}`, job-level minimal permissions with comments, `persist-credentials: false` on read-only checkouts, SHA-pinned actions with version comments: `actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803 # v6`,
  `astral-sh/setup-uv@c771a70e6277c0a99b617c7a806ffedaca235ff9 # v9.0.0`. New actions (upload/download-artifact) get SHAs resolved at implementation time with `gh api repos/<org>/<repo>/git/ref/tags/<tag>` and a version comment.
- Shell scripts: tab-indented (shfmt default), `set -euo pipefail`, shellcheck-clean; pre-commit runs both (`uv run pre-commit run --all-files`).
- Super-linter (CI) additionally runs pylint, isort, black, flake8, mypy on all tracked `*.py` — new Python files must survive those defaults (AGENTS.md "Lint gotchas").
- Conventional Commits, lowercase scopes (`[a-z0-9_-]+`). GitFlow: all work on `feature/m11-native-distribution` cut from `origin/develop`; the closing release uses `release/0.3.0` → `main`. No direct commits to `main`/`develop`. No co-author/AI tags.
- Every commit: prepend a `SUMMARY.md` entry (repository format) in the same commit. Never hand-edit the version in `pyproject.toml`/`uv.lock`/`CHANGELOG.md` — except `uv add`/`uv version` managing them legitimately (Task 2 adds a dev group; that is not a version edit).
- Coverage gate stays `--cov-fail-under=95` with `patch = ["subprocess"]`; frozen-binary smoke tests emit no coverage and must not affect it.
- `uv tool install .` contributor path is preserved everywhere.

## Review Focus

Failure modes the spec implies but no single task's happy path exercises:

1. **The release run never fires.** `version-bump.yml` pushes the tag with `GITHUB_TOKEN`, and GitHub suppresses runs for token-made events — a `push: tags` trigger would be dead on arrival. Pinned by Task 8 (a real merge must produce a release run) with Task 3's dispatch run proving `release.yml` works standalone.
2. **The consistency gate passes on a mismatch.** A gate that reads the wrong file or compares loosely would publish mislabeled artifacts. Pinned by Task 3's negative dispatch (`tag=v9.9.9` must fail the gate).
3. **The frozen binary swallows exit codes.** `main()` returns 0/1/2; the console-script wrapper does `sys.exit`. A frozen entry that calls `main()` without propagating breaks the error contract. Pinned by Task 2's smoke step (`add -p URGENT` exits 2 from the binary) and re-pinned in Task 3's release smoke.
4. **First real `msvcrt` run on Windows fails.** M10 pinned the locking path with a fake `msvcrt`; `windows-latest` is its first real execution. Per the owner's stop-and-ask policy, a product-behavior failure halts the work — it is never silently fixed by changing `locking.py` or silently excised by shrinking the matrix. Pinned by Task 5's observe-and-report step.
5. **Checksum tooling differs per platform.** macOS lacks `sha256sum`; Windows git-bash has it. A hash step that assumes one tool breaks the matrix. Pinned by Task 2 (runs on macOS) and Task 3 (runs on all four), and checksum files must verify with the platform's own `-c` flag.
6. **Shallow checkout hides the tag.** `fetch-depth: 1` omits tags, so `gh release create` and the gate's tag existence check fail confusingly. Pinned by Task 3's `fetch-depth: 0` + `git rev-parse` gate check.

---

### Task 1: Scope record (plan section + `TODO.md` entry)

Issue #46 itself was already amended 2026-12-15 (owner instruction, done before this plan). This task records the milestone in the repository's own documents.

**Files:**

- Modify: `docs/implementation-plan.md` (append an `### M11. Releases-only distribution` section after M10, before the link definitions)
- Modify: `TODO.md` (prepend the milestone entry, existing format)

**Interfaces:**

- Consumes: the approved design doc; issue #46's amended body.
- Produces: the M11 section that Tasks 2–8 check off; the `TODO.md` entry future sessions read.

- [ ] **Step 1: Append the M11 section to `docs/implementation-plan.md`**

Follow the M9/M10 format: branch name, checkbox list mirroring the issue's reduced acceptance criteria (scope record, packaging setup, release.yml, version-bump hookup, tests.yml matrix, package.yml, `README.md`, real release), a **Decided (2026-12-15):** block copying the six owner decisions and the stop-and-ask policy verbatim from the design doc, and a pointer to
`docs/superpowers/specs/2026-12-15-m11-releases-only-distribution-design.md` as the decision record. Note the deferred paths (PyPI, Homebrew, WinGet, signing, v0.2.0 backfill, Windows ARM64/macOS Intel) in the section so they are not relitigated.

- [ ] **Step 2: Prepend the `TODO.md` entry**

Use the existing entry format (`## [2026-12-15] Feature: M11 releases-only distribution` with Objective/Approach/Tests/Risks & Trade-offs). Objective: standalone binaries on GitHub Releases, reduced scope. Approach: the eight tasks of this plan on `feature/m11-native-distribution`. Tests: four-platform CI, dispatch + negative-gate verification, real `v0.3.0` release end-to-end. Risks:
GITHUB_TOKEN trigger suppression (solved by `workflow_call`), first real Windows `msvcrt` run (stop-and-ask), unsigned artifacts (documented trade-off).

- [ ] **Step 3: Verify**

Run: `uv run pre-commit run --all-files`
Expected: all hooks pass (trailing-whitespace, end-of-file-fixer, check-yaml included).

- [ ] **Step 4: Commit** — stage `docs/implementation-plan.md TODO.md` plus `SUMMARY.md`, prepend the entry, and commit: `git commit -m "docs(plan): record M11 releases-only scope and decisions"`.

### Task 2: Packaging setup (PyInstaller build script + frozen entry)

**Files:**

- Modify: `pyproject.toml`, `uv.lock` (add `[dependency-groups] native = ["pyinstaller>=6.22,<7"]` — current stable major at implementation time; `uv add --group native pyinstaller` manages both files)
- Create: `packaging/frozen_main.py`
- Create: `scripts/build-artifact.sh`
- Test: none (infrastructure); verification is the real build + smoke below. Super-linter's Python linters must accept `packaging/frozen_main.py`.

**Interfaces:**

- Consumes: existing `task_tracker:main` entry point semantics (`main(argv) -> int`; the console script wraps it in `sys.exit`).
- Produces: `scripts/build-artifact.sh VERSION OS ARCH` → builds and prints, as its **last stdout line**, the path of `dist/task-tracker-<VERSION>-<OS>-<ARCH>[.exe]` and writes a sibling `<name>.sha256` file containing `<hash>  <name>` (the standard `sha256sum -c` / `shasum -a 256 -c` format). `OS` ∈ `macos|windows|linux`; `ARCH` ∈ `arm64|x64`. Task 3's release workflow calls it on every runner.

- [ ] **Step 1: Add the build-only dependency group**

Run: `uv add --group native pyinstaller`
Expected: `pyproject.toml` gains `[dependency-groups] native`, `uv.lock` updates, `dependencies = []` unchanged. Verify: `uv run python -c "import task_tracker; print('ok')"`.

- [ ] **Step 2: Create `packaging/frozen_main.py`**

Content: a module docstring, `import sys`, `from task_tracker import main`, and a `__main__` guard calling `sys.exit(main())` — the console script's contract, so exit codes propagate into the frozen binary. 4-space indentation per `ruff format`; keep it lint-clean under black/flake8/pylint/mypy defaults. Written during Task 2 execution and committed at `packaging/frozen_main.py`; read
that file for the exact text.

- [ ] **Step 3: Smoke-build manually to prove the recipe before scripting it**

Run from the repository root:

```bash
uv run --group native pyinstaller --onefile --console --name task-tracker \
    --distpath dist --workpath build --specpath build packaging/frozen_main.py
```

Expected: `dist/task-tracker` exists. Then verify in a scratch directory (`cd "$(mktemp -d)"`):

```bash
B=<repo>/dist/task-tracker
"$B" --help >/dev/null; echo $?          # 0, help lists add/list/update/delete
"$B" add "Buy milk" -p HIGH; echo $?     # 0
"$B" list; echo $?                       # 0, shows Buy milk
"$B" update 1 -n "Buy oat milk"; echo $? # 0
echo y | "$B" delete 1; echo $?          # 0 (delete prompt answered)
"$B" add x -p URGENT 2>/dev/null; echo $? # 2 (argparse bad choice — Review Focus 3)
"$B" list 99 2>/dev/null; echo $?        # 2 (unrecognized)
```

Expected: exit codes exactly 0,0,0,0,0,2,2. If any differs, fix the entry or flags before writing the script.

- [ ] **Step 4: Write `scripts/build-artifact.sh`**

Signature and behavior (tab-indented, `set -euo pipefail`, shellcheck-clean):

- Args: `VERSION OS ARCH` — error out (usage line, exit 2) on wrong count or `OS`/`ARCH` outside the allowed sets.
- `EXT=.exe` when `OS=windows`, else empty; `NAME="task-tracker-${VERSION}-${OS}-${ARCH}${EXT}"`.
- Run the Step 3 pyinstaller command (via `uv run --group native`) from the repository root (`git rev-parse --show-toplevel`, like `bump-version.sh`).
- `mv dist/task-tracker${EXT} "dist/${NAME}"`.
- Hash: use `sha256sum` when available, else `shasum -a 256` (macOS); write `dist/${NAME}.sha256` in `<hash>  ${NAME}` format, generated from inside `dist/` so the `-c` check verifies by bare filename.
- Last stdout line: `dist/${NAME}` (relative to the repository root).

- [ ] **Step 5: Verify the script end-to-end**

Run: `./scripts/build-artifact.sh 0.2.0 macos arm64`
Expected: last line `dist/task-tracker-0.2.0-macos-arm64`; then `cd dist && shasum -a 256 -c task-tracker-0.2.0-macos-arm64.sha256` prints `OK`; the binary passes the Step 3 smoke sequence.

- [ ] **Step 6: Lint and full checks**

Run: `uv run pre-commit run --all-files` (shellcheck + shfmt cover the new script)
Run: `uv run ruff check . && uv run ruff format --check . && uv run pyright`
Run: `uv run pytest --cov=task_tracker --cov-fail-under=95`
Expected: all pass. Note: super-linter's mypy/pylint/black/flake8/isort run only in CI; if the Lint workflow flags `packaging/frozen_main.py`, fix per its log (AGENTS.md "Lint gotchas") — the stop point is a green Lint run on the pushed branch.

- [ ] **Step 7: Commit** — stage `pyproject.toml uv.lock packaging/frozen_main.py scripts/build-artifact.sh` plus `SUMMARY.md`, prepend the entry, and commit: `git commit -m "feat(packaging): add pyinstaller one-file build script"`.

### Task 3: Release workflow (`release.yml`)

**Files:**

- Create: `.github/workflows/release.yml`

**Interfaces:**

- Consumes: `scripts/build-artifact.sh VERSION OS ARCH` from Task 2; `gh` CLI (preinstalled on runners); `GITHUB_TOKEN`.
- Produces: a reusable workflow invocable as `uses: ./.github/workflows/release.yml` with input `tag` (e.g. `v0.3.0`), and manually dispatchable with the same input. Task 4 wires the call; Task 8 exercises it for real.

- [ ] **Step 1: Write the workflow**

Structure (follow `tests.yml`/`version-bump.yml` conventions from Global Constraints; `concurrency: group: ${{ github.workflow }}-${{ github.ref }}`, `cancel-in-progress: false` — a half-cancelled release build leaves orphan drafts):

- Triggers:
  - `workflow_call:` with `inputs.tag` (required, string, description "Tag to release, e.g. v0.3.0").
  - `workflow_dispatch:` with the same `tag` input (required). Disaster recovery and verification only.
- **Job `gate`** (`ubuntu-latest`, `permissions: contents: read`, `fetch-depth: 0`):
  - `version="${TAG#v}"`; fail unless `version` matches `uv version --short` (after `astral-sh/setup-uv`).
  - Fail unless the first lines of `CHANGELOG.md` contain `## [${version}]`.
  - Fail unless `git rev-parse "v${version}"` resolves (tag exists; Review Focus 6).
  - One `task-tracker: error:`-style line per failure, exit 1 — a green gate means all three agree.
- **Job `build`** — `needs: gate`, matrix:
  ```yaml
  os: [ubuntu-latest, ubuntu-24.04-arm, macos-latest, windows-latest]
  include:
    - os: ubuntu-latest
      platform: linux-x64
    - os: ubuntu-24.04-arm
      platform: linux-arm64
    - os: macos-latest
      platform: macos-arm64
    - os: windows-latest
      platform: windows-x64
  ```
  `fail-fast: false`; `permissions: contents: read`; `defaults.run.shell: bash` (so the Windows job uses Bash too). Steps: checkout (`fetch-depth: 0` — the gate's tag and the changelog must be present), setup-uv, `uv sync --locked`, `uv run pytest --cov=task_tracker --cov-fail-under=95`, assert the runner architecture (`uname -m` is `arm64` on macos/arm runners, `x86_64` on
  ubuntu/windows — fail otherwise, so a floating label drift can never mislabel an artifact), then `platform_os`/`platform_arch` derived from `platform` feed `./scripts/build-artifact.sh "$VERSION" "$OS" "$ARCH"`, then upload `dist/task-tracker-*` (binary + `.sha256`) with SHA-pinned `actions/upload-artifact`, artifact name = `artifact-${{ matrix.platform }}`.
- **Job `release`** — `needs: [gate, build]`, `permissions: contents: write`, `ubuntu-latest`:
  - Download all four artifacts into `dist/`.
  - Extract the changelog section for this version (`awk` from `## [${version}]` to the next `## [`) into `notes.md`; fail if empty.
  - `gh release create "v${version}" dist/* --draft --title "v${version}" --notes-file notes.md` (draft = the owner's approval gate; the workflow never publishes).

- [ ] **Step 2: Lint the YAML**

Run: `uv run pre-commit run --all-files` (check-yaml) and, if available locally, `uvx yamllint .github/workflows/release.yml` with the repository's super-linter defaults.
Expected: clean. (Super-linter in CI is the final arbiter.)

- [ ] **Step 3: Verify with a dispatch run (positive)**

Push the branch, then:

```bash
gh workflow run release.yml --ref feature/m11-native-distribution -f tag=v0.2.0
gh run list --workflow release.yml --limit 1
```

Expected: the run goes green; a **draft** release `v0.2.0` exists with exactly 4 binaries + 4 `.sha256` files (`gh release view v0.2.0`). This exercises gate + matrix + smoke + hashing + draft creation. Then delete the test draft: `gh release delete v0.2.0 --cleanup-tag=false` (the tag stays; only the draft goes). If the draft cannot be deleted cleanly, leave it and note it for the owner
— never publish it.

- [ ] **Step 4: Verify the negative gate (Review Focus 2)**

Dispatch the same workflow at the nonexistent tag: run `gh workflow run release.yml --ref feature/m11-native-distribution -f tag=v9.9.9`, then check `gh run list --workflow release.yml --limit 1`.

Expected: the `gate` job fails (no such tag / version mismatch) and **no** build or release job runs. No draft is created.

- [ ] **Step 5: Commit** — stage `.github/workflows/release.yml` plus `SUMMARY.md`, prepend the entry, and commit: `git commit -m "ci(release): add gated release workflow with draft publication"`.

### Task 4: Hook the release workflow into the version bump

**Files:**

- Modify: `.github/workflows/version-bump.yml`

**Interfaces:**

- Consumes: `release.yml`'s `workflow_call` trigger with input `tag` (Task 3); the bump step's existing `steps.bump.outputs.version`.
- Produces: the only normal production path for public artifacts — a `release/*`/`hotfix/*` merge into `main` now ends in a draft release awaiting approval.

- [ ] **Step 1: Add a job output to `bump`**

The `bump` job gains:

```yaml
outputs:
  version: ${{ steps.bump.outputs.version }}
```

- [ ] **Step 2: Add the `release` job**

After `bump`, add a job named `release` ("Build and draft release") that `needs: bump`, runs only `if: needs.bump.result == 'success' && needs.bump.outputs.version != ''`, grants `permissions: contents: write` (the called workflow creates the draft release), and calls `uses: ./.github/workflows/release.yml` with `with: tag: v${{ needs.bump.outputs.version }}`.

No checkout or secrets here; the reusable workflow does everything. A skipped or failed `bump` (no qualifying commits) produces no release job — preserved behavior.

- [ ] **Step 3: Lint and sanity-check**

Run: `uv run pre-commit run --all-files`.
Expected: clean. Full verification of this wiring is Task 8's real merge (a `workflow_call` cannot be dry-run without merging to `main`, and the dispatch path in Task 3 already proved the called workflow itself).

- [ ] **Step 4: Commit** — stage `.github/workflows/version-bump.yml` plus `SUMMARY.md`, prepend the entry, and commit: `git commit -m "ci(release): invoke release workflow from version bump"`.

### Task 5: Four-platform test matrix (`tests.yml`)

**Files:**

- Modify: `.github/workflows/tests.yml`

**Interfaces:**

- Consumes: nothing new.
- Produces: the suite running on every approved platform on push/PR — the commitment behind Decision 3 and the stop-and-ask policy.

- [ ] **Step 1: Extend the matrix**

Replace the single `ubuntu-latest` job with a matrix whose `include` entries pair each runner with its platform label: `ubuntu-latest` → `linux-x64`, `ubuntu-24.04-arm` → `linux-arm64`, `macos-latest` → `macos-arm64`, `windows-latest` → `windows-x64`; set `runs-on: ${{ matrix.os }}`, job name `Run pytest (${{ matrix.platform }})`, and `fail-fast: false` so one platform's failure never
hides another's — required by the stop-and-ask policy (you must see _all_ failures to classify them). Everything else (permissions, pins, `uv sync --locked`, coverage flag) unchanged.

- [ ] **Step 2: Push and observe all four runs**

Push the branch; watch the Tests workflow on `windows-latest`, `ubuntu-24.04-arm`, `macos-latest`, `ubuntu-latest`.

- [ ] **Step 3: Classify any failure (stop-and-ask)**

For each failing platform: if the cause is test infrastructure (paths, shell assumptions, subprocess handling under coverage's `patch = ["subprocess"]`), fix it within this task. If the cause points at **product behavior** — especially `tests/test_locking.py` / `tests/test_cli_concurrency.py` exercising the real `msvcrt` path that M10 "documented as assumed" — **stop**: report the
finding to the owner before changing `src/task_tracker/infrastructure/locking.py` or the matrix. Do not shrink the matrix silently.

- [ ] **Step 4: Commit** — stage `.github/workflows/tests.yml` plus `SUMMARY.md`, prepend the entry, and commit: `git commit -m "ci(tests): run pytest on all supported platforms"`.

### Task 6: PR package validation (`package.yml`)

**Files:**

- Create: `.github/workflows/package.yml`

**Interfaces:**

- Consumes: `uv build`, `uv tool install .`.
- Produces: the PR-pipeline guarantees from the spec — metadata validity and the contributor install path — without publishing anything.

- [ ] **Step 1: Write the workflow**

`package.yml`, triggers `push`/`pull_request` (same concurrency/permissions shape as `tests.yml`), one job `package` on `ubuntu-latest`, `permissions: contents: read`:

- checkout (`persist-credentials: false`), setup-uv (cache), `uv sync --locked`.
- `uv build` → wheel + sdist in `dist/`.
- Metadata validation (inline `uv run python`): from the wheel's `*.dist-info/METADATA` assert `Name: task-tracker`, `Requires-Python: >=3.14`, and **no** `Requires-Dist` line (runtime deps stay empty); fail with a one-line message otherwise.
- Contributor path: `uv tool install . --force`, then in a `mktemp -d` scratch dir run `task-tracker --help` (exit 0), `task-tracker add "Smoke"`, `task-tracker list` (exit 0, prints Smoke); finally `uv tool uninstall task-tracker`.

- [ ] **Step 2: Lint, then push and verify on the branch**

Run: `uv run pre-commit run --all-files`. Push; the Package workflow must go green on the branch.

- [ ] **Step 3: Commit** — stage `.github/workflows/package.yml` plus `SUMMARY.md`, prepend the entry, and commit: `git commit -m "ci(package): validate metadata and contributor install path"`.

### Task 7: `README.md` installation matrix

**Files:**

- Modify: `README.md` (the Installation section around the existing `uv tool install .` / uninstall content, lines ~89–113)

**Interfaces:**

- Consumes: the artifact naming from Task 2 (`task-tracker-<version>-<os>-<arch>[.exe]`), the release location (GitHub Releases).
- Produces: the owner-facing install documentation the acceptance criteria require.

- [ ] **Step 1: Restructure the Installation section into two labeled paths**

1. **Contributors (from a checkout):** keep the existing `uv tool install .` content and `uv tool uninstall task-tracker` + data-retention note verbatim.
2. **Standalone download (no Python needed):** pick the asset for your platform from the [latest GitHub Release](https://github.com/rgoshen/task-tracker/releases/latest) — a small table mapping Windows x64 / macOS Apple Silicon / Linux x64 / Linux ARM64 to asset names; download the binary and its `.sha256`; verify with `sha256sum -c` (Linux/Windows) or `shasum -a 256 -c` (macOS) from the
   download directory; on macOS/Linux `chmod +x` and run. State that other architectures and OSes have no standalone binary yet and the PyPI/Homebrew/WinGet paths are deferred.
3. **Security note (deferred signing):** binaries are unsigned — macOS Gatekeeper shows "cannot be opened" until right-click → Open (or `xattr -d com.apple.quarantine <file>`); Windows SmartScreen shows "unknown publisher" until "More info" → "Run anyway". Checksums verify integrity, not publisher identity.
4. **Known trade-offs:** one-file builds unpack at startup (~100–300 ms); Linux binaries expect a glibc at least as new as the build runner's (Ubuntu 24.04 generation).
5. **Disaster recovery only:** a short note that maintainers can rebuild an artifact locally with `./scripts/build-artifact.sh <version> <os> <arch>` (requires the `native` dev group), and that this is not the normal release path — releases are produced by the release workflow from a tag.

- [ ] **Step 2: Verify**

Read the rendered section end-to-end for correctness (commands copy-pasteable, links resolve). Run: `uv run pre-commit run --all-files` (ruff-format covers Markdown per the pre-commit config).

- [ ] **Step 3: Commit** — stage `README.md` plus `SUMMARY.md`, prepend the entry, and commit: `git commit -m "docs(readme): document standalone release installation"`.

### Task 8: Cut the real release end-to-end (owner-gated)

**Files:**

- Modify: `docs/implementation-plan.md` (check M11 boxes as they complete), `TODO.md`, `SUMMARY.md`
- GitHub: PRs, the `release/0.3.0` branch, the draft release, issue #46

**Interfaces:**

- Consumes: everything from Tasks 1–7 on `feature/m11-native-distribution` merged into `develop`.
- Produces: published `v0.3.0` with four artifacts + checksums; the exercised `workflow_call` path (Review Focus 1); amended issue state.

- [ ] **Step 1: Land the feature branch**

Open a PR `feature/m11-native-distribution` → `develop`; all CI (Tests ×4, Lint, Package) green; owner reviews and merges. Merge `develop` state check: `git log origin/develop` shows the M11 commits.

- [ ] **Step 2: Cut `release/0.3.0`**

From `origin/develop`, create `release/0.3.0`; open a PR into `main`. On merge, `version-bump.yml` must: compute a **minor** bump (qualifying `feat(cli)` commits since `v0.2.0` exist), commit `chore(release): v0.3.0`, tag `v0.3.0`, **and** the new `release` job must fire (Review Focus 1 — if the bump is green but no release run appears, the `workflow_call` wiring is wrong; debug before
proceeding).

- [ ] **Step 3: Verify the draft, then hand publication to the owner**

`gh run list --workflow release.yml` green; `gh release view v0.3.0` shows a draft with 4 binaries + 4 `.sha256` files and changelog-derived notes. Then **stop and ask the owner to publish** — the draft is the approval gate; the agent never clicks Publish.

- [ ] **Step 4: Post-publication verification**

- `gh release view v0.3.0 --json assets` lists all eight files.
- Version consistency: artifact names say `0.3.0`; `pyproject.toml`, tag, and CHANGELOG head all say `0.3.0`.
- On the owner's Mac: download `task-tracker-0.3.0-macos-arm64` + its `.sha256`, run `shasum -a 256 -c`, then the Task 2 Step 3 smoke sequence against the downloaded binary.

- [ ] **Step 5: Sync main back and close the loop**

Merge `main` into `develop` (the bot commits only to `main`). Check the M11 boxes in `docs/implementation-plan.md` that are now true, verify issue #46's checkboxes against what shipped (leave deferred items unchecked under "Deferred"), and comment on issue #46 linking the published release. Final `SUMMARY.md` entries for these doc commits: stage `docs/implementation-plan.md`, `TODO.md`,
and `SUMMARY.md`, and commit `docs(plan): check off M11 milestones after v0.3.0 release`.

---

## Out of scope (deferred by owner decision 2026-12-15 — do not build)

PyPI publication / trusted publishing; Homebrew tap; WinGet/Scoop; signing & notarization; `v0.2.0` artifact backfill; Windows ARM64 / macOS Intel targets.
