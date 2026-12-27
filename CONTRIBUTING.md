# Contributing

Thanks for helping improve `task-tracker`! This guide covers how to set up a development checkout, the
workflow a change follows, and the checks every pull request must pass. People using the tool want the
[user guide](docs/user-guide.md); the full command reference and product spec live in [README.md](README.md).

## Ways to contribute

- Report a bug or describe an idea in a [GitHub issue](https://github.com/rgoshen/task-tracker/issues).
  Include what you ran, what happened, and what you expected.
- Browse the open issues and the milestone record in
  [docs/implementation-plan.md](docs/implementation-plan.md). Comment on an issue before starting work so
  effort is not duplicated.
- Keep pull requests small and focused: one change per pull request, each commit passing the tests.

## Development setup

You need [Git](https://git-scm.com) and [uv](https://docs.astral.sh/uv/). Python comes from `uv`, which
provisions the version pinned in `.python-version` on its own:

```bash
git clone https://github.com/rgoshen/task-tracker.git
cd task-tracker
uv sync # creates .venv and installs the project plus the dev tools
uv run task-tracker --help
```

## Run the tests and the linters

Every pull request runs the same gates in CI, so run them locally first:

```bash
uv run pytest --cov=task_tracker --cov-fail-under=95 # the total is 100% now
uv run ruff check .
uv run ruff format . --check
uv run pyright
uv run pre-commit run --all-files
```

CI adds more: Super-Linter runs pylint, isort, black, flake8, and mypy on the Python files, each at its own
pinned version, plus markdownlint, Prettier, textlint, and codespell on the Markdown. A file that passes
ruff can still fail those, so check the versions in the CI log when one does. Markdown lines may run to 400
characters. The textlint terminology rules want filenames written in full, such as `README.md` with its
extension, and `trade-offs` hyphenated.

## Write the test first

The project works test-first: write the failing test, watch it fail for the expected reason, then write the
code that passes it. Tests live in `tests/`, named after what they cover, and shared fixtures and helpers
live in `tests/helpers.py`. A `pytest` run that collects zero tests exits with code 5 and fails CI.

## Respect the layer rules

`src/task_tracker/` has three layers that depend only downward: `domain/` (pure models and rules, no I/O),
`infrastructure/` (storage), and `cli.py` (every command). [ARCHITECTURE.md](ARCHITECTURE.md) explains what
belongs where, and `tests/test_architecture.py` fails the build when a layer reaches up or does another
layer's work. Keep `main()`'s contract: it returns the exit code (0 on success, 2 for a bad option value,
1 for anything else) and an error prints one `task-tracker: error:` line, never a traceback.

## Branches and commits

- Work on a `feature/`, `release/`, `hotfix/`, or `bugfix/` branch. Never commit directly to `main` or
  `develop`. The exact shape is `main`, `develop`, `feature/<slug>`, `hotfix/<slug>`, `bugfix/<slug>`,
  `release/<semver>`, or `dependabot/<ecosystem>/...` — the last is the branches Dependabot's own app
  creates, allowed as the tool names them. A slug starts alphanumeric and then uses lowercase letters,
  digits, `.`, `_`, `-`, and `release/` takes exact SemVer without a `v`. The Branch Naming workflow checks
  every branch push and pull request against it. It reports and does not block: the release and dependency
  automation push commits that cannot earn a required check, so fix a red one before you merge.
- Use [Conventional Commits](https://www.conventionalcommits.org/): a type such as `feat`, `fix`, `docs`,
  `test`, `refactor`, or `chore`, with a lowercase scope, as in `feat(cli): add the show command`. The type
  and scope decide the release version, so they are load-bearing, not cosmetic.
- Keep commits atomic: each one builds and passes the tests on its own.
- Do not add co-author or AI-generation trailers to commits, pull requests, or docs.

## Keep the records current

- `TODO.md`: prepend an entry before starting a milestone or a fix, with the objective, approach, tests,
  and risks and trade-offs.
- `SUMMARY.md`: prepend an entry before every commit, describing what changed, why, and how it was
  verified. Stamp it with the commit's time.
- `docs/implementation-plan.md`: when a milestone or a decision changes, update its record, the matching
  GitHub issue, and `README.md` together.
- Never hand-edit the version in `pyproject.toml`, `uv.lock`, or `CHANGELOG.md`: the release automation
  owns them.

## Releases

Maintainers cut a release with the **Cut Release** workflow, which computes the next version from the
Conventional Commits since the last tag and commits it to the release branch: `feat` bumps the minor version,
`fix` bumps the patch version, and a breaking change bumps the major one. Any other commit type, `docs`
included, never bumps the version, so documentation-only changes ride along with the next release without
affecting it. Hotfixes are cut the same way from a `hotfix/*` branch via the workflow's `base_ref` input.
Contributors do not need to run anything release-related.

## Dependency updates

Dependabot proposes a new version only after it is 7 days old, on a weekly schedule, against `develop`.
The **Dependabot Sweep** workflow runs daily:

- It merges minor and patch `uv` updates whose checks all passed. It reads the old and new versions from
  `uv.lock`. A new minor version is minor under `0.x` too, although it may break: the checks hold it if it does.
  `Run locked ruff` is the one that runs the ruff in `uv.lock`; nothing in CI runs the locked `shellcheck-py`.
- A version update also waits until every version it changes, indirect ones included, is 7 days old.
- Major updates always need human review and merging. So does anything the sweep cannot read, and every
  GitHub Actions update.
- It brings `main` up to date only when `develop` differs from it by dependency updates alone. Otherwise the
  updates go out with your next release.
- A change to `pyinstaller` or `pyinstaller-hooks-contrib` publishes a patch release with no further approval,
  unless unreleased features, fixes, or breaking changes are waiting since the last tag. Then you cut it.
- If you merge a major update to either one yourself, give the merge a `fix(deps): ...` subject, or Cut Release
  finds nothing to release.
- It merges and promotes nothing while a release is unfinished, or while a `release/*` or `hotfix/*` pull request
  into `main` is open.
- It does nothing while `main` has commits that `develop` lacks and `develop` cannot fast-forward: merge
  `main` into `develop`.

To hold an update, request changes on its pull request, or close it. Only reviews by owners, members, and
collaborators count.

Security updates skip the 7 days and open against `main`; the sweep moves minor and patch ones to `develop`,
and they release the same day.

To see what it would do, dispatch the workflow with `dry_run`. The run summary says why each pull request was
merged or held. After a failed run, run it again: it starts from the repository as it stands.

A tagged version with no published release is published by the next run. A published release whose Homebrew
formula is still old fails the run: open that release's run and choose **Re-run failed jobs**.

### Withdrawing a release

Mark it before you delete anything, or the next run publishes it again:

```bash
git fetch --tags
git push origin refs/tags/vX.Y.Z:refs/tags/withdrawn/vX.Y.Z
```

Then delete the GitHub Release. Ship a newer version so that Homebrew users move off the withdrawn one.

## Questions

Open an issue, or ask in the pull request. A maintainer will pick it up.
