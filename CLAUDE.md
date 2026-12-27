# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project state

`task-tracker` is a Python 3.14 CLI for task management, grown in vertical slices, one milestone at a time.
`README.md` is the product spec (task fields, status/priority enums, the ten features); the code implements the task model, storage, and the commands of M1 to M8, plus the concurrency lock of M10, the release distribution of M11 and M12, the version reporting and `done` shortcut of M13, the task descriptions and `show` command of M14, the list filters of M15, and the JSON output of M16.
All ten features exist: 2 (`--global` and `--dir PATH`, the choice of list), 3 (`list`, the current tasks),
4 (`list --all`, short `-a`), 5 (`add`), 6 (`update`), 7 (`delete`), 8 (task descriptions with `add` and `update`, and `show`), 9 (narrow the list with the `list` filters of M15), 10 (read the selected tasks as machine-readable JSON with `list --json` and `show ID --json`), and 1 (install: the native installers and
Homebrew of M11 and M12).
M13 adds `--version`/`-V`/`-v`, reported from the installed distribution metadata and bundled into the frozen builds,
and `done ID`, a parser-only shortcut whose handler is `_update` with `status=Status.DONE.value`, so it equals
`update ID --status DONE` in output, timestamps, locking, and no-ops.
M14 adds `--description`/`-m` to `add` and `update`, the long-only `--clear-description` on `update` (exclusive with either description spelling), and the read-only `show ID`, which prints every field and takes no lock. `list` keeps its six columns; a record with no `description` key loads as empty.
M15 adds the four `list` filters — `--priority`/`-p`, `--status`/`-s`, `--due-before`/`-D`, and `--search`/`-S` — combined with AND and applied before the unchanged current/done split;
`--status DONE` implies `--all`, a repeated filter exits 2, and a filtered empty list prints `No matching tasks in <path>`, or `No matching current tasks in <path>` when the matches are all done tasks, with exit 0. `list` stays six columns, read-only, and lock-free.
M16 adds `--json` to `list` and `show`: the same selection as one UTF-8 JSON document — an array of records, or a single record — plus a newline on standard output, with the table's ordering and the M15 filters applied first, the terminal-unsafe characters escaped as JSON `\uNNNN`, and the records from `storage.task_record` (the renamed `_to_record`) that `save` also writes.
The two list options belong to the top-level parser and go before the command (`task-tracker --global add ...`): a subcommand that also took `-d` would turn the slip `add Milk -d 2026-11-02` (for `-D`) into a directory.
The code is three layers under `src/task_tracker/` (`domain`, `infrastructure`, `cli`) that depend only downward. [ARCHITECTURE.md](ARCHITECTURE.md) says what belongs in each, why `cli.py` stays one module, and the known leaks; `tests/test_architecture.py` fails when a layer reaches up or does another layer's work. A layer change updates `ARCHITECTURE.md` in the same pull request.

`main` returns the exit code and the console script passes it to `sys.exit`: 0 on success, 2 for a bad option value (argparse), 1 for anything else that goes wrong, with one `task-tracker: error:` line and no traceback.

Labels are reconciled (Q1): users type and see the enum names (`TO_DO`, `IN_PROGRESS`, `DONE`; `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`), and `Priority.MED` was renamed `MEDIUM` to match `README.md` (M1).

Work is tracked in `docs/implementation-plan.md` (milestones M0 to M16, decisions D1 to D6, spec questions Q1 to Q6) and mirrored by GitHub issues, one per milestone: M10 mirrors issue #27, M11 #46, M12 #53, M13 #59, M14 #60, M15 #61, and M16 #62. When a decision or milestone changes, update the plan, the matching issue, and `README.md` together.

## Commands

Package management is `uv`; the Python version is pinned in `.python-version` (3.14.7). `uv sync` and `uv run` include the `dev` dependency group by default.

```bash
uv sync                               # create .venv, install project + dev tools
uv run task-tracker list              # run the CLI (entry point: task_tracker:main; a command is required)
uv run ruff check .                   # lint (add --fix to autofix)
uv run ruff format .                  # format
uv run pyright                        # type check
uv run pre-commit run --all-files     # every hook: ruff, shellcheck, shfmt, whitespace/yaml
uv run pytest                         # Python tests (see Testing)
./scripts/test_bump_version.sh        # regression suite for bump-version.sh (see below)
uv build                              # wheel + sdist into dist/
```

Pyright runs on defaults, and ruff on its defaults plus `DTZ` (`[tool.ruff.lint]` in `pyproject.toml` and `.github/linters/.ruff.toml`), so a ruff release cannot drop those rules. `DTZ005` flags `datetime.now()`. D6 chose naive local time, so suppress it per line with a comment saying why, not project-wide.

Run the full lint workflow locally with [act](https://github.com/nektos/act) (from `README.md`):

```bash
act push -j build --container-architecture linux/amd64 --env RUN_LOCAL=true --env DEFAULT_BRANCH=main
```

## Testing

Python tests use pytest with pytest-cov (D4) and live in `tests/`. Run them with `uv run pytest`; add `--cov=task_tracker --cov-report=term-missing` to see the missed lines.
CI runs with `--cov=task_tracker --cov-fail-under=95`, so a total below 95% fails the job (the total is 100% now).
`[tool.coverage.run] patch = ["subprocess"]` in `pyproject.toml` is what counts the child processes that run the terminal failure branches of `cli.py`: pytest-cov 7 no longer does it, and without the patch the total drops to 97.7%.
The gate is on the total because coverage.py has no per-file threshold. Work test-first: watch each test fail for the expected reason before writing the code that passes it.

The bump script has its own tests, `scripts/test_bump_version.sh`, a dependency-free Bash self-check. It builds throwaway Git repos in `mktemp` dirs, seeds them with Conventional Commits, runs `bump-version.sh`, and asserts the bump level and `CHANGELOG.md` contents. It needs `uv` on `PATH`. There is no single-test flag; to run one case, comment out the other calls at the bottom of the file.

## Release automation (spans three files)

Versioning is driven entirely by Conventional Commit messages, so commit message format is load-bearing here, not cosmetic.

- `scripts/bump-version.sh` scans commits since the last Git tag (no tags exist yet, so the whole history). `type!:` or a `BREAKING CHANGE:` footer gives major, `feat` gives minor, `fix` gives patch.
  Any other type (`chore`, `docs`, ...) is ignored, and with nothing to bump the script exits silently with no output. Otherwise it runs `uv version --bump`, prepends a grouped Added/Fixed/Changed entry to `CHANGELOG.md` (created on first bump), and prints the new version.
- The scope pattern is `[a-z0-9_-]+`, so `feat(API):` or `fix(task.sort):` will not be recognized as a feat/fix. It also looks inside squash-merge bullet lines (`* feat: ...`), so one squashed commit can contribute several entries.
- `.github/workflows/cut-release.yml` (maintainer dispatch; `base_ref` input, `develop` or `hotfix/*`, validated before anything lands) requires the base to contain `main` and stops when the current version is untagged (a bump already waiting).
  It runs the script and commits its edits — `pyproject.toml`, `uv.lock`, and `CHANGELOG.md` — to the release branch as `chore(release): vX.Y.Z` under `github-actions[bot]`.
  It updates an existing open pull request instead of failing on a duplicate, and warns on hotfix cuts when a `release/*` pull request is open.
  The commit is the release's real diff; merging is the approval.
- `.github/workflows/version-bump.yml` runs only when a PR is merged into `main` from a `release/*` or `hotfix/*` branch.
  It checks out the PR's merge commit SHA (not `main` as it stands — a re-run would otherwise tag a later commit) and reads the version with `uv version --short`: the cut already committed it, and re-running the script would double-bump because the feat/fix commits are still in main's history.
  Before tagging it scans: an existing tag with unreleased feat/fix/breaking commits since it fails with the recovery (cut a new `hotfix/<slug>` from `main`); an existing tag with nothing since it skips cleanly (docs/ci-only merges); and a clean version gets a post-cut-bump scan, so review fixes pushed after the cut fail loudly instead of shipping unrecorded.
  A clean version is tagged and `release.yml` invoked. Don't hand-edit the version or `CHANGELOG.md`; the workflows own the cut-time commit and the tag.
- `release.yml` publishes the installers, then commits `Formula/task-tracker.rb` (written by `scripts/render_formula.py`) to `main` as `chore(brew):` and fast-forwards `develop`. Don't hand-edit the formula.
- No ruleset may require a status check on `main` or `develop`: workflows push commits there that have none, and a `workflow_dispatch` run does not satisfy one (GitHub documents this).
- `.github/workflows/dependabot-sweep.yml` (daily) merges minor and patch `uv` updates into `develop`, promotes `main` when `develop` differs by dependency updates alone, and releases when a shipped dependency changed; it tags and calls `release.yml` itself. The rules are in `scripts/dependabot_rules.py`.
  It holds while a release is unfinished or a release pull request is open, and a `withdrawn/vX.Y.Z` tag stops it publishing that version again. A renamed CI job must be renamed in `EXPECTED_CHECKS` too.
- `scripts/test_bump_version.sh` is the regression suite for the script. Update it whenever the bump rules change.

## Lint and CI conventions

- `.github/workflows/super-linter.yml` (super-linter v9.0.0) runs on every push and PR and excludes `.serena/` and `.claude/`. Third-party actions are pinned to full commit SHAs with a version comment. Keep that when bumping them.
- `.github/workflows/tests.yml` runs `uv sync --locked` and `uv run pytest --cov=task_tracker --cov-fail-under=95` on every push and PR with read-only permissions. A `pytest` run that collects no tests exits with code 5 and fails the job.
  Its `Run locked ruff` job runs `ruff check` and `ruff format --check` at the `uv.lock` version, which the sweep requires because a `0.x` minor merges unattended.
- Super-linter runs markdownlint (lines up to 400 characters) and textlint's terminology rule on every Markdown file, and pre-commit does not. Check Markdown locally before pushing, or the PR fails on wording such as `README` without its `.md` or the unhyphenated `Tradeoffs`.
- Super-linter also runs pylint, isort, black, flake8, and mypy on Python files, each with its own pinned version and defaults, separately from ruff and pyright. They first mattered with the `Task` model: `ruff check` passed while pylint scored 8.67 and isort failed. Run them locally at the versions in the CI log before pushing Python.
  Give them the recursive file set (`git ls-files -co --exclude-standard '*.py'`), not `src/task_tracker/*.py`, which skips `domain/` and `infrastructure/`. CI passes every file to pylint in one call by absolute path with no editable install, and its config disables `import-error`.
- `.github/linters/.isort.cfg` marks `task_tracker` as first-party, because isort does not see the `src` layout and would otherwise reject the usual empty line before project imports. Pylint suppressions are inline with the reason beside them, like the ruff `DTZ005` one; do not loosen the rules project-wide.
- `.github/linters/.ruff.toml` sets `line-length = 88`. The super-linter template says 120, which disagrees with local ruff and with the `black` check, so a call between 89 and 120 characters failed one formatter or the other.
  CI runs its own ruff (0.16.8), not the lockfile's, so check with `uvx ruff==0.16.8 format --config .github/linters/.ruff.toml --check`. That config sets `target-version`, because Ruff does not read `requires-python` when a config is passed with `--config`; keep it in step with `.python-version`.
- `jscpd` scans the whole checkout and ignores super-linter's path filter, so `.github/linters/.jscpd.json` excludes `.claude/`, `SUMMARY.md`, and `TODO.md` itself.
- The four local reusable workflow calls carry `# zizmor: ignore[self-repository]`: `actionlint` rejects the `$/` syntax `zizmor` asks for. A new call needs the same comment until `actionlint` accepts it.
- Pre-commit runs `ruff-check --fix`, `ruff-format` (also on Markdown), `shellcheck`, and `shfmt`. Shell scripts are tab-indented because that is shfmt's default.
- `# ponytail:` comments mark deliberate shortcuts and name their ceiling and upgrade path (see `bump-version.sh`). Read the note before "fixing" one.
