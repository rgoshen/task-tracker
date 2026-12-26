# AGENTS.md

Guidance for AI agents working in this repository. `README.md` is the product spec;
`CLAUDE.md` carries the full detail (commands, testing, release automation, lint/CI conventions) —
read it before non-trivial work. `docs/implementation-plan.md` pins milestones M0–M16 and decisions D1–D6,
mirrored by GitHub issues.

## Commands

Package management is `uv` (Python pinned to 3.14.7 in `.python-version`); `uv run` includes the dev group.

```bash
uv sync                          # setup: .venv + project + dev tools
uv run pytest                    # tests; single test: uv run pytest tests/test_cli_show.py::test_name -k pattern
uv run ruff check . && uv run ruff format .
uv run pyright
uv run pre-commit run --all-files
./scripts/test_bump_version.sh   # regression suite for the version-bump script (Bash, needs uv on PATH)
```

## Architecture rules (enforced by tests/test_architecture.py)

- Three layers under `src/task_tracker/`, depending only downward: `domain/` → `infrastructure/` → `cli.py`.
- `domain/` is pure: no `os`, `sys`, `pathlib`, `json`, `tempfile`, `shutil`, `argparse`, and no `print`/`open`/`input`.
- `infrastructure/` may import `domain` but not `argparse`. No relative imports; no bare `task_tracker` imports.
- All commands intentionally live in `cli.py` — tests patch `task_tracker.cli.load` / `save` / `locked`, so keep that seam.
- `main()` returns the exit code (0 success, 2 bad option value, 1 everything else); errors print one
  `task-tracker: error:` line, never a traceback. Preserve this contract.
- `--global`/`--dir` are top-level options that go _before_ the subcommand; do not move them onto subcommands.

## Testing

- Work test-first: watch each test fail for the expected reason before writing the code that passes it.
- CI gate is total coverage ≥ 95 (currently 100): `--cov=task_tracker --cov-fail-under=95`.
  The `[tool.coverage.run] patch = ["subprocess"]` entry in `pyproject.toml` is load-bearing — it counts the
  child processes that run `cli.py`'s terminal failure branches. Do not remove it.
- A `pytest` run that collects zero tests exits 5 and fails CI.

## Lint gotchas (differ from local defaults)

- Ruff 0.16 defaults include `DTZ005`, which flags `datetime.now()`. The project uses naive local time on
  purpose (decision D6): suppress per line with a comment saying why, never project-wide.
- Super-linter (CI) additionally runs pylint, isort, black, flake8, and mypy with their own pinned versions
  and defaults, separate from ruff/pyright. Python that passes `ruff check` can still fail those — check the
  versions in the CI log and run them locally before pushing (recursive file set:
  `git ls-files -co --exclude-standard '*.py'`).
- `.github/linters/.ruff.toml` sets `line-length = 88`; CI runs ruff 0.15.17 (older than the lockfile), so
  verify with `uvx ruff==0.15.17 format --config .github/linters/.ruff.toml --check`.
- Shell scripts are tab-indented (shfmt default). Third-party GitHub Actions are pinned to full commit SHAs
  with a version comment — keep that when bumping.
- `# ponytail:` comments mark deliberate shortcuts with a stated ceiling; read the note before "fixing" one.

## Commits and releases

- Conventional Commits with lowercase scopes matching `[a-z0-9_-]+` (`feat(api):`, not `feat(API):`).
  Scope and type are load-bearing: `scripts/bump-version.sh` derives the version bump from them.
- Never hand-edit the version in `pyproject.toml`, `uv.lock`, or `CHANGELOG.md` — release automation owns them.
- GitFlow: work on `feature/`, `release/`, `hotfix/`, or `bugfix/` branches; no direct commits to `main`/`develop`.
  The Branch Naming workflow enforces the pattern (`main`, `develop`, `feature/<slug>`, `hotfix/<slug>`,
  `bugfix/<slug>`, `release/<semver>`, plus the `dependabot/<ecosystem>/...` branches Dependabot's own app
  creates) on every branch push and pull request, and it is a required check for pull requests into
  `main` and `develop`.
  No co-author or AI-generation tags in commits, PRs, or docs.
- Before each milestone, add an entry to `TODO.md`; before each commit, prepend an entry to `SUMMARY.md`
  (formats are in the global CLAUDE.md and existing file history).
- When a decision or milestone changes, update `docs/implementation-plan.md`, the matching GitHub issue,
  and `README.md` together.
