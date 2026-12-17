# M13 Version Reporting and Done Shortcut Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add exact installed-version reporting and a one-ID `done` shortcut, verify both through the distribution pipeline, and teach users how to use them.

**Architecture:** Read the version from installed distribution metadata and explicitly include that metadata in the
PyInstaller build. Register `done` as another argparse entry into the existing `_update` handler so completion,
locking, timestamps, output, and no-op behavior cannot diverge. Keep verification in the existing
smoke/package/formula scripts and user documentation in `README.md` plus a task-oriented guide.

**Tech Stack:** Python 3.14 standard library (argparse, importlib.metadata, tomllib in tests), pytest/pytest-cov, Bash, PyInstaller 6.22.3+, GitHub Actions, Homebrew formula DSL, uv, ruff, pyright, Markdown.

**Spec:** `docs/superpowers/specs/2026-12-16-m13-version-and-done-design.md` and GitHub issue #59.

## Global Constraints

- Work on `feature/m13-version-and-done` from current `develop`; no direct commits to `main` or `develop` and no co-author or AI-generation tags.
- Add the M13 `TODO.md` entry before product code. Prepend `SUMMARY.md` before every commit and keep each commit atomic and test-passing.
- `--version`, `-V`, and `-v` print exactly `task-tracker <version>` and exit 0 without a command or filesystem changes.
- `pyproject.toml` remains the only version source. Never hand-edit its version, `uv.lock`, `CHANGELOG.md`, or the generated `Formula/task-tracker.rb`.
- Runtime dependencies remain `[]`; all commands remain in `src/task_tracker/cli.py` and the architecture boundaries stay unchanged.
- `done` accepts exactly one existing-style task ID and routes through `_update`; it has no separate completion or locking implementation and no batch semantics.
- `done 1` equals `update 1 --status DONE`, including exact output, errors, timestamps, lock scope, and no save when already `DONE`.
- Smoke verification uses exact version equality, not a substring or exit-status-only check. Every caller of a changed script interface moves to that interface in the same commit.
- Work failing-first: observe each new test fail for the expected reason before implementation. Keep total coverage at least 95%.
- Update `README.md`, `docs/user-guide.md`, `docs/implementation-plan.md`, and issue #59 together; the guide is for users, not release maintainers.

## Review Focus

1. **Version without a command:** the required subparser must not turn `--version`, `-V`, or `-v` into exit 2, and no task or lockfile may appear. Task 1 pins all three flags and filesystem behavior.
2. **Frozen metadata:** a checkout test can pass while PyInstaller raises `PackageNotFoundError`. Task 2 builds and runs the real executable before and after the packaging change.
3. **Wrong version reported:** a successful or substring-matching version command can still ship a mismatch. Tasks 3 and 4 pin exact smoke-test and Homebrew comparisons plus a failing mismatch case.
4. **Shortcut divergence:** missing namespace fields, an already-done rewrite, or a bypassed lock would make `done` disagree with `update`. Task 5 pins parser defaults, direct handler identity, no-op bytes, and lock events.
5. **Unreadable user guidance:** technically correct options are still hard to adopt if users cannot find a getting-started path. Task 6 checks links/examples and uses a fresh reader to find ambiguity and contradictions.

---

### Task 1: Report the Installed Version in a Checkout

**Files:**

- Modify: `src/task_tracker/cli.py:3-17,368-393`
- Create: `tests/test_cli_version.py`
- Modify: `TODO.md`
- Modify: `SUMMARY.md`
- Include the approved spec and this plan in the first commit.

**Interfaces:**

- Consumes: `main(argv: list[str] | None = None) -> int`, `importlib.metadata.version(distribution_name: str) -> str`.
- Produces: top-level argparse `version` action for `--version`, `-V`, and `-v`; Tasks 2–4 rely on its exact `task-tracker <version>` output.

- [ ] **Step 1: Prepare the branch and feature record**

Create `feature/m13-version-and-done` from `develop`. Add `## [2026-12-16] Feature: M13 version reporting and done shortcut` to `TODO.md` with Objective, Approach, Tests, and Risks & Trade-offs. Include the single-ID decision, exact version verification, README.md updates, and the new `docs/user-guide.md`.

- [ ] **Step 2: Write failing version tests**

In `tests/test_cli_version.py`, read `project.version` from the root `pyproject.toml` with `tomllib` into `DECLARED_VERSION`; do not duplicate the expected version as a literal. Add:

```python
@pytest.mark.parametrize("option", ["--version", "-V", "-v"])
def test_version_option_needs_no_command_and_touches_no_files(
    option: str, project: Path, capsys: pytest.CaptureFixture[str]
):
    with pytest.raises(SystemExit) as exit_info:
        main([option])

    captured = capsys.readouterr()
    assert exit_info.value.code == 0
    assert captured.out == f"task-tracker {DECLARED_VERSION}\n"
    assert captured.err == ""
    assert not project.exists()
    assert not project.with_name(".tasks.json.lock").exists()
```

Add `test_top_level_help_lists_every_version_form`: run `main(["--help"])` with `COLUMNS=200`, assert exit 0, and assert one option row contains `--version`, `-V`, `-v`, and `show the installed version`.

- [ ] **Step 3: Run the tests and verify RED**

Run: `uv run pytest tests/test_cli_version.py -q`.

Expected: each version flag exits 2 because `command` is required, and the help test cannot find the version row. No implementation error such as missing `tomllib` is an acceptable RED.

- [ ] **Step 4: Implement the top-level version option**

In `cli.py`, import `version` from `importlib.metadata` as `distribution_version`. Immediately after constructing the top-level parser, add one argument with option strings `--version`, `-V`, `-v`, `action="version"`, `version=f"%(prog)s {distribution_version('task-tracker')}"`, and help `show the installed version and exit`. Do not change required subparsers or `main()`.

- [ ] **Step 5: Run focused tests and verify GREEN**

Run: `uv run pytest tests/test_cli_version.py tests/test_cli_add.py -q`.

Expected: all pass; the three forms print the declared version with no files, and existing command parsing is unchanged.

- [ ] **Step 6: Record and commit**

Prepend `SUMMARY.md` with the metadata choice, RED/GREEN evidence, and test results. Commit `feat(cli): report the installed version` with `cli.py`, the new tests, `TODO.md`, `SUMMARY.md`, the approved design, and this plan.

### Task 2: Bundle Version Metadata in the Frozen Executable

**Files:**

- Modify: `scripts/build-artifact.sh:53-57`
- Modify: `tests/test_packaging.py`
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: Task 1's exact version output and the existing `build-artifact.sh VERSION OS ARCH` contract.
- Produces: a one-file executable whose `--version` works without installed Python package metadata; Task 3 smoke-tests it.

- [ ] **Step 1: Write the failing packaging regression**

Add `test_pyinstaller_bundles_task_tracker_metadata` to `tests/test_packaging.py`; read `scripts/build-artifact.sh` and assert that its PyInstaller command contains `--copy-metadata task-tracker`.

- [ ] **Step 2: Verify the regression is RED and record the real-artifact baseline**

Run `uv run pytest tests/test_packaging.py::test_pyinstaller_bundles_task_tracker_metadata -q`; expect the missing-flag assertion to fail.

On the current macOS ARM64 host, also exercise the original frozen packaging path:

```bash
version=$(uv version --short)
./scripts/build-artifact.sh "$version" macos arm64
"dist/task-tracker-${version}-macos-arm64" --version
```

Record the result. A failure with `importlib.metadata.PackageNotFoundError` proves the packaging defect. PyInstaller
can also auto-collect metadata for some statically visible lookups; if this baseline already prints the right version,
do not manufacture a failure—the missing-explicit-flag regression above is the RED, and the change removes reliance on
hook inference. On another supported host, substitute its native `macos|linux|windows` and `arm64|x64` pair; never
cross-compile.

- [ ] **Step 3: Add explicit metadata collection**

Add `--copy-metadata task-tracker` to the existing multiline PyInstaller invocation in `scripts/build-artifact.sh`. Keep the artifact name, checksum, one-file mode, and frozen entry unchanged.

- [ ] **Step 4: Verify the focused test and real executable are GREEN**

Re-run the focused pytest test, rebuild with the Step 2 commands, and run:

```bash
test "$("dist/task-tracker-${version}-macos-arm64" --version)" = "task-tracker $version"
```

Expected: both pass with exact output. Run `uv run pytest tests/test_cli_version.py tests/test_packaging.py -q` to check for regressions.

- [ ] **Step 5: Record and commit**

Prepend `SUMMARY.md`, including the regression RED/GREEN and real frozen before/after evidence. Commit `feat(packaging): bundle version metadata` with the build script, packaging tests, and `SUMMARY.md`.

### Task 3: Require Exact Versions Throughout Smoke Verification

**Files:**

- Modify: `scripts/smoke-test.sh`
- Modify: `scripts/verify-package.sh`
- Modify: `scripts/verify-formula.sh`
- Modify: `.github/workflows/release.yml:131-160`
- Modify: `.github/workflows/package.yml:33-83,112-142`
- Create: `tests/test_smoke_test.py`
- Modify: `tests/test_release_workflows.py`
- Modify: `SUMMARY.md`

**Interfaces:**

- Produces: `smoke-test.sh COMMAND EXPECTED_VERSION`, `verify-package.sh OS DIST EXPECTED_VERSION`, and `verify-formula.sh FORMULA EXPECTED_VERSION`.
- Consumes: the release gate's `needs.gate.outputs.version` and checkout `uv version --short`; Task 5 extends the same smoke script with `done`.

- [ ] **Step 1: Write failing smoke and workflow tests**

In `tests/test_smoke_test.py`, create an executable fake CLI that prints `task-tracker 9.9.8` for `--version` and
exits 99 for every other argument. Run the script with expected version `9.9.9`; assert return code 1, one stderr line
containing both `task-tracker 9.9.9` and `task-tracker 9.9.8`, and proof that no later command ran. Add a
missing-second-argument test asserting exit 2 and `usage: smoke-test.sh COMMAND EXPECTED_VERSION`.

In `tests/test_release_workflows.py`, add wiring assertions that:

- the release smoke step receives `VERSION: ${{ needs.gate.outputs.version }}` and calls `smoke-test.sh "$GITHUB_WORKSPACE/$ARTIFACT" "$VERSION"`;
- release and package workflows pass their version to `verify-package.sh`;
- `package.yml` passes `VERSION` to `verify-formula.sh` and uses `smoke-test.sh` with `uv version --short` for the contributor install.

- [ ] **Step 2: Run the new tests and verify RED**

Run: `uv run pytest tests/test_smoke_test.py tests/test_release_workflows.py -q`.

Expected: the current one-argument usage and absent workflow wiring fail the new assertions.

- [ ] **Step 3: Implement exact checking and update every caller atomically**

At the start of `smoke-test.sh`, require two arguments, capture `actual=$("$cli" --version)`, and compare it with `task-tracker $expected_version`. On mismatch, print one `smoke-test: error:` line naming expected and actual complete outputs and exit 1; perform this check before `--help`, `add`, or other mutations. Command substitution supplies the newline-trimmed comparison required by the spec.

Change both verifier usage strings and argument counts, then forward the expected version to `smoke-test.sh`. In
`release.yml`, pass the gate version to the built-artifact smoke test and to `verify-package.sh`. In `package.yml`,
pass the checkout version to package/formula verifiers and replace the separate contributor smoke sequence with the
shared script and exact expected version. Preserve all existing artifact, permissions, and installation behavior.

- [ ] **Step 4: Run focused and native verification**

Run: `uv run pytest tests/test_smoke_test.py tests/test_release_workflows.py -q`.

Then run the Task 2 native artifact through `./scripts/smoke-test.sh "$PWD/dist/task-tracker-${version}-macos-arm64" "$version"` (substituting the native artifact suffix when needed). Expected: all pass, and the automated mismatch case still exits 1 before any task command.

- [ ] **Step 5: Record and commit**

Prepend `SUMMARY.md`. Commit `ci(release): check reported artifact versions` with every script, workflow, and test named above plus `SUMMARY.md`.

### Task 4: Make the Homebrew Formula Test the Exact Version

**Files:**

- Modify: `scripts/render_formula.py:43-50`
- Modify: `tests/test_packaging.py:95-139`
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: the formula's Ruby `version` value and Task 1's version output.
- Produces: a rendered `test do` block asserting exact version equality; release automation continues to own `Formula/task-tracker.rb`.

- [ ] **Step 1: Write the failing formula test**

Render formula version `1.2.3` with the existing `_render` helper. Assert that it contains:

```ruby
assert_equal "task-tracker #{version}", shell_output("#{bin}/task-tracker --version").strip
```

Also assert that the old help-only `assert_match "usage: task-tracker"` assertion is absent. Run the focused test and expect it to fail against the current template.

- [ ] **Step 2: Update only the formula template**

Replace the help-only assertion in `_FORMULA` with the exact Ruby assertion above. Escape Ruby interpolation braces for Python `.format` as the existing `#{bin}` line does; the rendered output must contain literal `#{version}` and `#{bin}`. Do not edit `Formula/task-tracker.rb`.

- [ ] **Step 3: Verify and commit**

Run `uv run pytest tests/test_packaging.py -q`; expect all packaging tests to pass. Prepend `SUMMARY.md` and commit `test(brew): check the reported version` with the renderer, tests, and summary.

### Task 5: Add the One-ID Done Shortcut Through Update

**Files:**

- Modify: `src/task_tracker/cli.py:422-460`
- Create: `tests/test_cli_done.py`
- Modify: `tests/test_cli_location.py:436-481`
- Modify: `tests/test_cli_concurrency.py:146-209`
- Modify: `tests/test_cli_errors.py:19-45,97-110`
- Modify: `tests/test_smoke_test.py`
- Modify: `scripts/smoke-test.sh`
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: `_update(args: argparse.Namespace, path: Path) -> list[str]`, `_task_id(text: str) -> int`, `Status.DONE.value`, and shared test helpers `_stored`, `_done`, `BAD_ID_CASES`, and `CLOCK`.
- Produces: `done ID`, whose parsed namespace has `run is _update`, neutral update fields, and `status == "DONE"`; Task 6 documents this exact alias behavior.

- [ ] **Step 1: Write failing done behavior and wiring tests**

In `tests/test_cli_done.py`, add these failing-first cases:

```python
@pytest.mark.usefixtures("fixed_clock")
def test_done_marks_the_task_done_with_update_output(project, capsys):
    save([_stored(1, "Buy milk")], project)

    exit_code = main(["done", "1"])

    stored = load(project)[0]
    assert exit_code == 0
    assert capsys.readouterr().out == "Updated task 1: Buy milk\n"
    assert stored.status is Status.DONE
    assert stored.updated == stored.date_completed == CLOCK
```

- `test_done_is_the_update_handler_with_only_status_supplied`: parse `["done", "1"]` with `_build_parser`; assert `args.run is _update`, `args.id == 1`, `args.status == "DONE"`, and `name`, `priority`, and `due` are `None`, with `clear_due is False`.
- `test_done_when_already_done_preserves_the_file_byte_for_byte`: seed `_done(1, "Buy milk", OCT_5)`, rewrite the JSON with nonstandard indentation, run `done 1`, assert `No change to task 1: Buy milk\n` and unchanged bytes.
- Parameterize `BAD_ID_CASES`: each bad ID exits 2, names `whole number`, and leaves the file unchanged. Seed two tasks and add `done 1 2`, asserting argparse exit 2 and no update to either task.
- Add missing-ID and no-file cases matching `update`: exit 1, one `no task with ID 1` error, and no `tasks.json` save. Do not assert absence of the persistent lockfile; M10 intentionally leaves it.
- Add a help case asserting `done --help` exits 0 and explains `ID of the task to mark done`.

Extend `test_cli_location.py` so `done 1` changes only the `chosen` list to `DONE` and leaves the project task untouched. Extend the corrupt-file and directory-at-list-path parameter lists in `test_cli_errors.py` with `done 1`.

In `tests/test_cli_concurrency.py`, parameterize a recording-lock test over `update 1 --status DONE` and `done 1`;
patch the existing `task_tracker.cli.load`, `save`, and `locked` seam and assert both produce `lock, load, save,
unlock` in that order for a task that changes. In `tests/test_smoke_test.py`, add a script-contract test requiring a
second task `Finish report`, a `done 2` invocation, its exact `Updated task 2: Finish report` output check, a
`list --all` check for `DONE`, and retention of the existing `update` command.

- [ ] **Step 2: Run done tests and verify RED**

Run: `uv run pytest tests/test_cli_done.py tests/test_cli_location.py tests/test_cli_errors.py tests/test_cli_concurrency.py tests/test_smoke_test.py -q`.

Expected: argparse rejects `done` as an invalid command and the smoke contract lacks `done`; the `update` locking control case passes, and no new test fails for an unrelated reason.

- [ ] **Step 3: Register done directly with `_update`**

In `_build_parser`, add a `done` subparser with help `mark a task as done` and one positional `id` using `_task_id` and help `ID of the task to mark done`. Use `done.set_defaults(...)` to set `run=_update`, `name=None`, `priority=None`, `status=Status.DONE.value`, `due=None`, and `clear_due=False`. Do not add a `_done` production handler or alter `_update` and `_changes`.

- [ ] **Step 4: Run the focused tests and verify GREEN**

Repeat Step 2. Expected: all new behavior, chosen-list, and error-contract tests pass through the same update code.

- [ ] **Step 5: Add packaged command coverage and verify locking**

In `scripts/smoke-test.sh`, add the second task and `done` checks specified by the now-red script-contract test. Keep the existing rename through `update` and the bad-priority check. Rebuild the native artifact from the current source so it contains `done`, then run the native smoke command from Task 3.

Run `uv run pytest tests/test_cli_concurrency.py tests/test_smoke_test.py -q` alongside the native smoke test. Expected: the `update` and `done` lock event sequences are identical, the script contract passes, and the rebuilt executable exercises both commands successfully.

- [ ] **Step 6: Run the command suites and commit**

Run: `uv run pytest tests/test_cli_done.py tests/test_cli_update.py tests/test_cli_location.py tests/test_cli_concurrency.py tests/test_cli_errors.py tests/test_smoke_test.py -q`.

Expected: all pass. Prepend `SUMMARY.md` with RED/GREEN and native-smoke evidence, then commit `feat(cli): add a done shortcut` with the files in this task and `SUMMARY.md`.

### Task 6: Update the Reference, User Guide, and Milestone Record

**Files:**

- Modify: `README.md`
- Create: `docs/user-guide.md`
- Modify: `docs/implementation-plan.md`
- Modify: `CLAUDE.md:5-17` (project-state summary only)
- Modify: `SUMMARY.md`
- Update: GitHub issue #59 (no generated files)

**Interfaces:**

- Consumes: all behavior and verification interfaces from Tasks 1–5.
- Produces: user-facing documentation for `--version`, `-V`, `-v`, and `done ID`, plus a linked getting-started guide and an M13 decision record.

- [ ] **Step 1: Run failing documentation checks**

Run:

```bash
grep -nF 'docs/user-guide.md' README.md
grep -nF 'task-tracker done 1' README.md
grep -nF -- '--version' README.md
test -f docs/user-guide.md
grep -nF '### M13.' docs/implementation-plan.md
```

Expected before edits: every command exits 1. These checks fail for missing documentation, not implementation behavior.

- [ ] **Step 2: Write the README.md, guide, and milestone updates**

In `README.md`:

- Link `[User guide](docs/user-guide.md)` from the user-facing usage section.
- Add `--version` examples and the exact `task-tracker <version>` output; document all three forms without assigning `-v` to verbose.
- Add `task-tracker done 1` to quick-start and command-reference examples. Explain exact success/no-op output, completion timestamp behavior, ID and error equivalence with `update`, and the shared write lock.
- Update command counts, command summaries, exit-code lists, concurrency wording, and the options table (`--version`; short forms `-V`, `-v`). Keep existing case-insensitive `update` examples where they teach that behavior.

Create `docs/user-guide.md` with these sections: Welcome and installation; Check the installed version; Create a first
task list; Add and list tasks; Finish tasks with `done`; Change or reopen tasks; Delete safely; Choose project, global,
or named-directory lists; Dates, priorities, and statuses; Common errors and exit codes; Uninstall and retained data;
Next step/link to the full README.md command reference. Use installed `task-tracker` commands, future due dates,
quoted multiword names, and no maintainer/release instructions. State that `done 1` is the short form of
`update 1 --status DONE` and that repeating it makes no change.

Add `### M13. Version reporting and done shortcut (#59)` to `docs/implementation-plan.md`, linking the approved design
and this plan. Check off the implemented acceptance boxes and record the metadata/`--copy-metadata` choice, required
expected-version smoke interfaces, exact formula assertion, one-ID `_update` parser defaults, and user-guide decision.
Update `CLAUDE.md`'s project-state summary so it no longer says installation is unbuilt and includes M13; do not
change architecture guidance.

- [ ] **Step 3: Verify links and fresh-reader usability**

Re-run Step 1; expect every check to succeed. Check all relative Markdown links from `README.md` and `docs/user-guide.md`.

Give a fresh reader/subagent only `docs/user-guide.md` and the relevant README.md command reference. Ask it to answer:
How do I check my version? How do I create and complete a first task? How do I reopen one? Which list am I changing?
What happens if I repeat `done`? Where do I find installation, uninstall, and exact option rules? Also ask for
ambiguity, unsupported assumptions, and contradictions. Resolve any finding in the documentation before continuing.

- [ ] **Step 4: Run full verification**

Run:

```bash
uv run pytest --cov=task_tracker --cov-fail-under=95
uv run ruff check .
uv run ruff format . --check
uv run pyright
uv run pre-commit run --all-files
uvx ruff==0.15.17 format --config .github/linters/.ruff.toml --check
```

Expected: every command passes with total coverage at least 95%. Run the remaining super-linter Python and Markdown
checks at the versions pinned in CI, using `git ls-files -co --exclude-standard '*.py'` for Python. Rebuild and run
the native artifact smoke test with the exact checkout version as in Task 3. Let the package workflow perform real
privileged package/Homebrew installation; do not run those machine-changing verifiers silently on a developer machine.

- [ ] **Step 5: Synchronize the issue, record, and commit**

Update issue #59 to record the approved single-ID decision and the new `docs/user-guide.md` requirement, link the design and plan, and mark only acceptance criteria actually met by the verification above. Leave the issue open until the implementation PR is merged.

Prepend `SUMMARY.md` with documentation and verification results. Commit `docs(cli): document version and done commands` with `README.md`, `docs/user-guide.md`, `docs/implementation-plan.md`, `CLAUDE.md`, and `SUMMARY.md`. Open the M13 PR into `develop` only after all local checks and the fresh-reader review pass.
