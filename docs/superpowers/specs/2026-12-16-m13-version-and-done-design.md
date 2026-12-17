# M13 Version Reporting and Done Shortcut Design

**Status:** Approved by the project owner on 2026-12-16

**Revised 2026-12-16:** Gaps G1–G2 closed; added explicit version-check interfaces and a task-oriented user guide.

## Intent

Make the installed tool easier to identify and the most common task transition easier to perform. `task-tracker --version` must report the released version in every supported execution environment, and `task-tracker done ID` must behave exactly like `update ID --status DONE`.

Issue: [#59](https://github.com/rgoshen/task-tracker/issues/59).

## Goals

- Accept `--version`, `-V`, and `-v` without a command; print exactly `task-tracker <version>` and exit 0.
- Derive the displayed version from the installed distribution metadata produced from `pyproject.toml`, including in PyInstaller executables.
- Make release smoke tests compare the executable's reported version with the version from the release tag.
- Make the generated Homebrew formula test the exact reported version.
- Accept one ID with `done`, using the existing update path, lock, timestamp rules, output, and no-op behavior.
- Update `README.md`, `docs/implementation-plan.md`, and the command reference together.
- Add `docs/user-guide.md`, linked from `README.md`, so a user can learn the tool through task-oriented examples rather than the technical specification. [G2]

## Non-goals

- Completing several IDs in one `done` invocation.
- Adding a verbose option, changing any other option, or changing the version in `pyproject.toml` by hand.
- Changing task storage, domain rules, update semantics, or the release versioning process.
- Editing the generated `Formula/task-tracker.rb` by hand; the release automation regenerates it from `scripts/render_formula.py`.

## Anti-goals

- Maintaining a second hardcoded version string.
- Implementing separate completion, locking, or no-op logic for `done`.
- Treating a version substring or any successful `--version` invocation as proof that the version matches the release.
- Leaving partial batch updates or per-ID batch errors unspecified; batch completion is excluded instead.

## Constraints

- All commands remain in `src/task_tracker/cli.py`; runtime dependencies remain empty.
- The top-level parser currently requires a subcommand. The version option must complete through argparse before that requirement is enforced.
- A checkout run uses the installed project metadata supplied by `uv`; a frozen run needs that metadata explicitly bundled.
- `done` must preserve `_task_id` validation, the chosen-list options, one-line errors, the `locked(path)` load-to-save window, and `Task.update(status=DONE)` behavior.
- Repeating `done` on a `DONE` task must not rewrite the file and must print `No change to task ID: NAME`.
- Work test-first, keep total coverage at least 95%, and preserve the generated-formula ownership boundary.

## Approaches

### Installed distribution metadata — selected

Read `importlib.metadata.version("task-tracker")` and configure the top-level parser with argparse's version action. Add `--copy-metadata task-tracker` to the PyInstaller build.

- **Pros:** `pyproject.toml` remains the only source of truth; checkout, wheel, and frozen builds use the same metadata mechanism; no generated source module is needed.
- **Cons:** frozen builds fail version lookup unless packaging includes the metadata, so a real executable smoke test is required.

### Build-time generated version module — rejected

Generate a Python module containing the build version and import it from the CLI.

- **Pros:** version lookup does not depend on distribution metadata.
- **Cons:** adds generation logic and another representation of the version that can disagree with `pyproject.toml`; it solves a problem the selected packaging option already solves.

### Read `pyproject.toml` at runtime — rejected

- **Pros:** direct access to the declared version in a checkout.
- **Cons:** the file is not present beside an installed or frozen executable; adding it as data would create environment-specific path handling without improving the single-source guarantee.

### Separate `done` command implementation — rejected

- **Pros:** a small wrapper could appear self-contained.
- **Cons:** duplicates or indirectly reproduces update behavior that the issue explicitly requires to remain identical, including lock scope and no-write no-ops.

## Selected Design

### Version reporting

- Add a top-level argparse version action for `--version`, `-V`, and `-v`, with output `%(prog)s <distribution-version>`.
- Keep the option independent of list selection and subcommands; no task file or lockfile is read or created.
- Obtain the distribution version with `importlib.metadata.version("task-tracker")` and bundle that distribution's metadata in `scripts/build-artifact.sh`.
- Change the smoke-test interface to `scripts/smoke-test.sh COMMAND EXPECTED_VERSION`. It first runs `COMMAND --version` and requires the complete, newline-trimmed output to equal `task-tracker EXPECTED_VERSION`; a mismatch prints one diagnostic naming expected and actual output and exits 1. Missing arguments retain usage-error exit 2. [G1]
- Pass the expected version through every smoke-test caller: `verify-package.sh OS DIST EXPECTED_VERSION` and
  `verify-formula.sh FORMULA EXPECTED_VERSION` forward it, while `package.yml` and `release.yml` supply
  `uv version --short` or the release gate's tag-derived version as appropriate. The contributor-install smoke sequence
  uses the same script instead of maintaining a second command sequence. Thus bare executables, native packages,
  contributor installs, and local formula installs all check exact versions. [G1]
- Update the formula template to compare newline-trimmed `task-tracker --version` output exactly with `task-tracker #{version}`. Keep formula generation in `scripts/render_formula.py`; the release-time `brew test` then checks the published formula.

### Done shortcut

- Register `done` with one `id` parsed by `_task_id` and help text describing completion.
- Give its namespace the neutral update fields plus `status=Status.DONE.value`, matching the string produced by `update --status DONE`, and set its handler to `_update`. It therefore executes precisely the existing `_changes`, `locked`, `load`, `find`, `Task.update`, conditional `save`, and output path.
- Preserve `update` unchanged. `done 1` is equivalent to `update 1 --status DONE`; a second `done 1` is a no-op with no save.
- Reject multiple IDs through argparse rather than adding batch semantics.

## Test Strategy

Work failing-first for each slice:

- Parameterize all three version flags: exact stdout, exit 0, no command, no task or lockfile, and equality with the version declared in `pyproject.toml`.
- Prove the frozen build includes metadata by building a real executable and running the extended smoke test with its expected version; include a mismatch case that fails.
- Check workflow wiring from the tag-derived gate output to the smoke test and check the rendered formula's exact version assertion.
- For `done`, prove completion and timestamps, exact output, already-done no-op with byte-for-byte file preservation or a forbidden `save`, missing and invalid ID behavior, chosen-list behavior, and the same lock/load/save event sequence as `update`.
- Extend shared smoke coverage to use `done` without removing coverage of the underlying `update` path.
- Check the user guide's links and examples against the command behavior, then have a fresh reader inspect it for unanswered getting-started questions, ambiguity, and contradiction with `README.md`.
- Run the full test suite with coverage, pyright, ruff, pre-commit, the CI-versioned lint checks, and the native packaged smoke test.

## Documentation

Add version and `done` examples and rules to `README.md`, including the options table, command reference, command count, and exit behavior. Link the new guide prominently from the user-facing installation and usage material.

Create `docs/user-guide.md` for people using the installed tool, not developing it. Keep it task-oriented and concise:
installation and version checks; a first project list; adding and listing tasks; completing work with `done` and the
equivalent `update --status DONE`; updating and deleting; project, global, and `--dir` lists; date and priority
examples; reading errors and exit codes; and links back to installation, uninstall, and the full command reference.
Do not duplicate the technical specification or release-maintainer procedures. [G2]

Add M13 acceptance boxes and these decisions to `docs/implementation-plan.md`, and bring `CLAUDE.md`'s project-state summary up to date without changing its architecture rules. Record the implementation work in `TODO.md` and each commit in `SUMMARY.md`; keep issue #59 synchronized with any decision changes.

## Revision Changelog

| Gap | Summary                                                                                                    | Where closed                        |
| --- | ---------------------------------------------------------------------------------------------------------- | ----------------------------------- |
| G1  | Exact smoke-test, package-verification, formula-verification, and workflow interfaces were underspecified. | Selected Design → Version reporting |
| G2  | The required separate user-learning document had no path, audience, scope, or reader check.                | Goals, Test Strategy, Documentation |
