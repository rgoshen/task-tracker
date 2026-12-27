# Task Tracker Implementation Plan

> **You implement this plan.** It pins what to build, the tests that prove each piece, and the decisions behind them (all made on 2026-10-23). It holds no implementation code: every test is a Given/When/Then with exact values for you to turn into a pytest test. Check boxes off as you go.

**Goal:** Ship the seven `README.md` features as an installable `task-tracker` CLI.

**Architecture:** Grow it in vertical slices. `add` and `list` work end-to-end first (M3), then one command per milestone. Splitting into domain, storage, and CLI layers waits until M8, when working code shows where the seams are.

**Tech stack:** Python 3.14 standard library at runtime ([argparse], [dataclasses], [enum], [datetime], [JSON], [pathlib], [os.replace]). Dev: pytest, pytest-cov, ruff, pyright, uv.

**Spec:** `README.md`, sections Requirements and Features.

## Global Constraints

- Python: `.python-version` pins 3.14.7 for development; the floor is `>=3.14` in both `README.md` and `pyproject.toml` (decided 2026-10-23: a patch-level floor would block installs on older 3.14 releases for no code reason).
- Runtime dependencies stay empty (`dependencies = []`).
- `Status`: `TO_DO`, `IN_PROGRESS`, `DONE`. `Priority` by rank, highest first: `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`.
- Defaults (`README.md`, after Q1 to Q3): status `TO_DO`, priority `LOW`, description `""`, due `None`, date completed `None` (a `DONE` task defaults to the current time); created and updated are stamped by the model and cannot be given; start defaults to created and stop to the current time, or to start if that is later. All datetimes are naive local time (D6).
- Timeline: `created <= start <= stop <= date completed`, with equality allowed at every link.
- "Current" tasks are `TO_DO` plus `IN_PROGRESS`.
- The project-level list in the current directory is the default; `--dir PATH` selects another directory and `--global` selects the home list. The two flags are mutually exclusive.
- Every option has a long and a short form: `--dir`/`-d`, `--global`/`-g`, `--priority`/`-p`, `--due`/`-D`, `--status`/`-s`, `--name`/`-n`,
  `--description`/`-m` (M14), `--all`/`-a`, `--due-before`/`-D` and `--search`/`-S` on `list` (M15).
  The one exception is `--clear-description`, which is long-only (M14). `-d` and `-D` differ by one Shift, so a slip must fail safe (M7);
  on `list`, `-s` and `-S` differ by one Shift too, and both only narrow a read (M15). A letter claimed twice in one parser raises `ArgumentError` when the parser is built.
- Commits use Conventional Commits with lowercase scopes. `scripts/bump-version.sh` only recognizes scopes matching `[a-z0-9_-]+`, so `feat(CLI):` produces no version bump.
- From your global CLAUDE.md: tests first, at least 80% coverage on changed code, GitFlow branches, a `TODO.md` entry before each milestone, a `SUMMARY.md` entry before each commit.

## Decisions (all made on 2026-10-23)

### D1. Storage format

- **JSON** ([JSON]). Pro: integers and `null` survive as-is; one call each way. Con: the whole file is rewritten on every change; dates and enums still need converting.
- **CSV** ([csv]). Pro: opens in a spreadsheet; the flat task fields fit. Con: every value loads back as a string, so IDs, `None`, dates, and enums all need converting.
- **SQLite** ([SQLite3]). Pro: built-in atomic writes and auto-increment IDs. Con: not human-readable; priority rank needs a SQL `CASE`; the most to learn up front.

**Decision (2026-10-23): JSON**, the fewest conversions for a flat list. The examples below assume JSON.

### D2. Where the lists live

- **Current directory only** (project list at `./tasks.json`). Pro: simple, no searching. Con: running from a subdirectory starts a second list.
- **Walk up to the nearest `.git`**. Pro: one list per repository from anywhere inside it. Con: more code, and you need an answer for "not in a repository".

The global list lives under the home directory, for example `~/.task-tracker/tasks.json`.

**Decision (2026-10-23): the current directory by default, or the directory named by `--dir PATH` (`-d`).** Walking up to `.git` was rejected: it assumes a code project, and a task list can live anywhere. Running from a subdirectory still starts a second list, so M3 considers having `list` name the file it read. `--dir` and `--global` are mutually exclusive.

### D3. CLI shape

- **argparse subcommands with flags** (`task-tracker add "Buy milk" --priority HIGH`). Pro: each action gets its own options and `--help`; [argparse] supports it directly. Con: reads less like the `README.md` "using a flag" wording.
- **Flags only** (`task-tracker --add "Buy milk"`). Pro: literal match to `README.md`. Con: options that apply to one action only, plus mutual-exclusion rules to maintain.
- **click or typer**. Pro: less boilerplate. Con: adds the first runtime dependency.

**Decision (2026-10-23): argparse subcommands.** The milestones below assume them. `README.md` features 3 to 7 name the commands (`list`, `list --all`, `add`, `update`, `delete`); `--global` stays a flag. Every option has a long and a short form (see Global Constraints).

### D4. Test runner

- **pytest + pytest-cov**. Pro: [tmp_path], [monkeypatch], and [capsys] cover exactly what this CLI needs (temp files, cwd and `HOME`, printed output); [pytest-cov] gates coverage with one flag. Con: two dev dependencies.
- **unittest + coverage**. Pro: stdlib runner. Con: more boilerplate; temp dirs, cwd, and env patching by hand.

**Decision (2026-10-23): pytest + pytest-cov.**

### D5. Task IDs

- **Highest existing ID + 1**. Pro: short and typeable (`update 3`). Con: deleting the highest task frees its ID for reuse.
- **Counter stored in the file**. Pro: IDs never reused. Con: the file becomes a wrapper object instead of a bare list.
- **UUID**. Pro: globally unique. Con: painful to type.

**Decision (2026-10-23): highest + 1, with a confirmation prompt on delete (Q5).** Deleting the highest task frees its ID, so a stale `delete 3` could hit a different task; the prompt shows the task name to catch that. M6 pins both behaviors.

**Decision (2026-10-31, from the spec-gap audit): a task's `id` is a required `int`.** `README.md` marks the ID required, so a `Task` never exists without one. The `add` command computes highest + 1 from the other tasks and passes it in; a task never assigns its own ID. Rejected: an optional `id` set when the task is added, which leaves a `None` state that every save would have to guard against.

### D6. Dates and times

- **Naive local time, stored as ISO 8601 strings** ([datetime] `isoformat` / `fromisoformat`). Pro: readable, matches what the user types. Con: ambiguous across DST changes and travel.
- **Timezone-aware UTC**. Pro: unambiguous everywhere. Con: every display needs a conversion to local time.

**Decision (2026-10-23): naive local** for a single-user local CLI. A bare `--due 2026-11-02` parses to midnight with `datetime.fromisoformat`.

**Amended 2026-10-31 (project owner): one form for every datetime, however it is passed in.** `Task` turns an ISO 8601 string, a `date`, or a `datetime` into a naive local `datetime` with whole seconds, so `isoformat()` always reads `YYYY-MM-DDTHH:MM:SS`. M2 saves and M3 prints with that same call.
Whole seconds because `created` carries microseconds while a typed date does not, and a save at second precision would otherwise lose them in the M2 round trip.

## Spec questions (answered in `README.md`)

- Q1. **Decided:** users type and see the enum names (`TO_DO`, `IN_PROGRESS`, `DONE`; `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`). `Priority.MED` is renamed `MEDIUM` so the word matches `README.md`. Do it before any task file exists: the stored value is the enum value.
- Q2. **Decided:** `due` is optional and defaults to `None`. Tasks without a due date sort after tasks with one, then by priority. (Defaulting to now made every new task overdue and ranked undated tasks ahead of future deadlines.)
- Q3. **Decided:** `start` and `stop` are plain datetime fields that default to the current time, with no tracking logic. Decided in M3 (2026-11-01): `add` does not set them and `list` does not show them. Decided in M5 (2026-11-07): `update` does not set them either.
- Q4. **Decided:** yes. Moving a task out of `DONE` sets date completed to `None`, so `status != DONE` always means date completed is `None`. **Amended 2026-10-31 (project owner):** the converse holds too. A `DONE` task always has a date completed, defaulting to the moment it was marked done, and a date passed in cannot be in the future.
- Q5. **Decided:** yes. `delete` shows the task's name and asks before deleting (see D5). A `--yes` flag for scripts is deferred.
- Q6. **Decided:** a date and time. `due`, `created`, `updated`, and `date completed` are all datetimes; a bare date such as `2026-11-02` parses to midnight.

## Review Focus

The five failure modes most likely to bite a user, each pinned by a test in the milestone named.

1. **Priority order.** `StrEnum` members are `str` and sort alphabetically (`CRITICAL < HIGH < LOW < MEDIUM`), so sorting on the raw value misplaces `MEDIUM` and `LOW` in either direction. Expect rank order. Pinned in M3.
2. **Interrupted save.** Opening the task file for writing truncates it; a crash mid-write loses every task. Expect the old file intact. Pinned in M2.
3. **First run.** No list file and no `~/.task-tracker/` yet. Expect an empty list, and the first save creates what's missing. Pinned in M2 and M7.
4. **Bad input.** Unknown ID, invalid priority or status, malformed date, empty name, corrupt file. Expect a one-line error, a nonzero exit, the file unchanged, and no traceback. Pinned in M3, M5, M6.
5. **Silent round-trip loss.** `Priority.HIGH == "HIGH"` is `True`, so `==` assertions pass even when loading returns plain strings. Expect real enum members and `None` back. Pinned in M2.

## How to work each milestone

1. Branch from `develop`: `feature/<milestone>`.
2. Add the milestone's `TODO.md` entry.
3. Red: write the listed tests; `uv run pytest` fails for the reason you expect.
4. Green: the least code that passes.
5. Refactor while green: `uv run ruff check . && uv run ruff format . && uv run pyright`.
6. Prepend `SUMMARY.md`, commit (for example `feat(cli): add list command`), open a PR into `develop`.

Coverage: `uv run pytest --cov=task_tracker --cov-report=term-missing --cov-fail-under=80`.

## Milestones

### M0. Groundwork (no code)

- [x] Create `develop` from `main` and push it. The version-bump workflow only runs when `release/*` or `hotfix/*` merges into `main`, so features land in `develop` first.
- [x] Tag `v0.1.0` on `main` and push the tag. With no tags, the first release scans all history and `7c90c7f fix: pin to specific shaw to fix linting error` lands in the first CHANGELOG.
- [x] Decide D1 to D6, answer Q1 to Q6, and update `README.md`, including the Python floor. Decided on 2026-10-23: D1 to D6, Q1 to Q6, and the Python floor.

**Done when:** `develop` and `v0.1.0` exist on origin and `README.md` reflects the answers.

### M1. Task model

Branch `feature/task-model`. Covers `README.md` "Task object".

- [x] `uv add --dev pytest pytest-cov` ([uv dependencies]). First, so every later step can start with a failing test.
- [x] Rename `Priority.MED` to `Priority.MEDIUM` in `src/task_tracker/priority.py` (Q1). Red first: a test that parses each name `README.md` promises (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) with `Priority(name)`; it fails only for `MEDIUM`. A test that `MED` no longer exists would fail only on a redesign, never on a bug. The stored value is the enum value, so do this before any task file exists.
- [x] Given ID 1 and the name "Buy milk", when a task is created, then status is `Status.TO_DO`, priority is `Priority.LOW`, description is `""`, due is `None`, and date completed is `None`.
- [x] Given the time captured just before and just after creating a task, with the process time zone set to a non-UTC zone such as `Asia/Kolkata`, then its created timestamp falls between the two. Repeat for `updated`, `start`, and `stop`; `due` is excluded because it defaults to `None` (Q2). A UTC default passes on a UTC machine such as the CI runner; the non-UTC zone pins "local" (D6).
- [x] Given a task is created, then every datetime field that is not `None` is naive (`tzinfo is None`) (D6). `due` and date completed default to `None`, which has no `tzinfo`.
- [x] Given the name `""` or `"   "`, when a task is created, then `ValueError` is raised.
- [x] Given a name that is not a string, such as the `null` a hand-edited `tasks.json` can hold, then `ValueError` is raised, not `AttributeError`. Given `"  Buy milk  "`, then the stored name is `"Buy milk"`.
- [x] Given `status="DONE"` and `priority="HIGH"` as plain strings, then the stored values are `Status.DONE` and `Priority.HIGH`, checked with `is`. Given an unknown label, then `ValueError` is raised. Equality alone would pass for plain strings, because the enums are `StrEnum`s.
- [x] Given a timezone-aware value for any datetime field, then `ValueError` is raised, because sorting an aware and a naive task raises `TypeError` (D6).
- [x] Given a status other than `DONE` and a date completed, then `ValueError` is raised (Q4).
- [x] Given `Task(status=DONE)` with no date completed, then it equals `created` and so do `start` and `stop`. Given one in the future as an object or as text, then `ValueError` is raised. Given the clock's own reading with microseconds added, then it is accepted: microseconds are dropped before the comparison.
- [x] Given the same day as `"2026-11-02"`, `"2026-11-02T00:00:00"`, `"2026-11-02 00:00:00"`, a `date`, or a `datetime` with microseconds, then `due` equals midnight and `isoformat()` reads `2026-11-02T00:00:00`. Default timestamps have no microseconds.
- [x] Given an invalid string, a string with a UTC offset, or a value of another type for a datetime field, then `ValueError` is raised and names the field.
- [x] Given positional arguments after `id` and `name`, then `TypeError` is raised, so swapped `datetime` arguments cannot type-check and run. `Task(1, "Buy milk")` still works.
- [x] Given a clock that hands out a new second on every reading (the tests replace the model's `_now`), when a task is created, then `created`, `updated`, `start`, and `stop` all equal the first reading and the next reading is unused. Whole-second timestamps make two real clock reads agree almost always, so only a controlled clock can tell one reading from two.
- [x] Given `created=` or `updated=` as an argument, then `TypeError` is raised: the model stamps both, so a caller cannot pass a false history (owner decision, 2026-10-31). Given `stop=` explicitly, then it is kept and the others still share one reading.
- [x] Given the timeline `created <= start <= stop <= date completed`, then every broken link raises `ValueError` with its own message: a `start` before `created`; a `stop` before `start` (which includes before `created`); a `start` after the date completed; a `stop` after it; and a date completed before `created`. Every link accepts equality.
- [x] Given a later `start`, including a future one, then it is kept, and the default `stop` is that `start`, not "now", which would be earlier.
- [x] Given a new task, then it can only be done at the moment it is created: `created` is always now, so a past date completed is a broken link. A past completion belongs to a task that already existed, and is tested through `Task.restore()` in M2 and `update` in M5. An open task's `stop` has no upper limit.
- [x] Add a CI workflow that runs `uv run pytest` on push and pull request, once the tests above exist: pytest exits with code 5 when it collects no tests ([pytest exit codes]), so an earlier workflow fails its first run.
      Follow `super-linter.yml`, not `version-bump.yml`: top-level `permissions: {}`, job-level `contents: read` only (the bump job needs `contents: write`), `persist-credentials: false`, and SHA-pinned `actions/checkout` and `astral-sh/setup-uv`.
- [x] Add a Tests badge for that workflow to `README.md`, next to the Lint badge, so "passing" means the tests passed.

**Think about:**

- In a dataclass, when does `created: datetime = datetime.now()` run? What does `default_factory` change? ([dataclasses])
- Why does `Task` read the clock once in `__post_init__` and not give each timestamp its own `default_factory`? Decided 2026-10-31 in review of PR #23: separate reads differed on about a quarter of new tasks, so a private sentinel default is replaced by one shared reading, and the fields stay typed `datetime` without `None` checks.
- Where does the name check live so every path that builds a task hits it? In `__post_init__`, which also strips the name and requires a string. Assigning `task.name = ""` later skips it, so M5's `update` must re-validate, for example by building a new task with `dataclasses.replace` or through a validating setter.
- The ID is a required `int` (D5, decided 2026-10-31), so every M1 test passes one in. The next ID is computed by `add` in M3, never by the task.

**Done when:** the tests pass locally and in CI.

### M2. Save and load

Branch `feature/task-storage`.

Produces, for later milestones: load (path to list of tasks, empty when the file is missing) and save (list of tasks to path, atomic, creating parent directories).

- [x] Add `Task.restore(...)`. The constructor no longer accepts `created` or `updated` (M1, owner decision 2026-10-31), so the loader rebuilds a task through `restore`, which takes them and still enforces the other rules. Given a saved task, when loaded, then `created` and `updated` equal the stored values, not the load time.
- [x] Given a stored timeline out of order, then a clear error is raised. Given a task created on 2026-10-10 and completed on 2026-10-15, then it loads with both dates kept: this is where a past date completed is tested.
- [x] Given no file at `tmp_path / "tasks.json"`, when loading, then the result is `[]` and no file is created.
- [x] Given task 1 "Buy milk" (`HIGH`, due 2026-11-01 09:00) and task 2 "File taxes" (`DONE`, no due date, completed 2026-10-15 17:30), when saved then loaded, then both equal the originals, `loaded[0].priority is Priority.HIGH`, `loaded[1].status is Status.DONE`, `loaded[0]`'s date completed `is None`, and `loaded[1].due is None`.
- [x] Given an existing file and a save that fails partway (make serialization raise with `monkeypatch`), then the file's previous contents are unchanged.
- [x] Given a file containing `not json`, when loading, then a clear error is raised and the file is unchanged.
- [x] Given `tmp_path / "nested" / "dir" / "tasks.json"` whose directories don't exist, when saving, then the directories are created.
- [x] Given a stored record that cannot be real, then a `ValueError` names the file and the record's position, such as `tasks.json: record 2: name must not be blank`, and the file is unchanged.
      That covers: a record that is not an object, a missing or an unknown field, an `id` that is not an `int` (text, `true`), a `description` that is not text, a value `Task.restore` refuses, `updated` before `created`, a null `created`, `updated`, `start`, or `stop`, an `id` below 1, a `DONE` task without a date completed, and two records with the same `id`.
      Unknown fields are rejected, not ignored, because `save` rewrites the whole file and would delete them.
- [x] Given an empty file, binary content, or JSON that is not a list, then a `ValueError` names the file. Given a directory where the file should be, then the `OSError` is not reported as a corrupt file. Given no file, or a directory that does not exist, then `load` returns `[]` and creates nothing.
- [x] Given a save that fails partway, then a first-time save leaves no file, a failed `os.replace` leaves the old file and no temporary file, and the temporary file is created in the same directory as the target.
      The failure must come after bytes are written (audit finding G2): the test makes `json.dump` write `[{` into the open file and then raise, and was seen failing against a plain overwrite first.

- [x] Given tasks that `load` would reject (a duplicate `id`, or a name blanked after construction), then `save` raises a `ValueError` naming the file and the record before it creates a directory or a temporary file, and the previous file is unchanged.
- [x] Given stamps or a date completed later than the clock (daylight saving ends, the time zone changes), then `Task.restore` accepts them: only the ordering rules apply to a stored task. The constructor still rejects a future date completed.
- [x] Given a saved file, then non-ASCII text is written as text, every date as `YYYY-MM-DDTHH:MM:SS`, a symbolic link is followed, and an existing file's mode is kept. A new file is readable and writable by its owner only.

**Think about:**

- Write a temp file, then [os.replace] it over the real one. Where must the temp file live? (The docs say the replace may fail across filesystems.)
- What happens to the temp file when the write fails?
- One place that converts a task to and from plain data, or inline in save and load? Either is fine for now; M8 revisits it.

**Decided (2026-11-01):**

- `Task.restore` shares one validation with the constructor: `__post_init__` is split into stamping, `_normalize`, `_fill_in_defaults`, and `_validate`, and `restore` builds the object without `__init__`, then runs `_normalize` and `_validate`.
  It takes the record as keyword arguments and reads the field list from the dataclass (review of PR #25), so a missing or unknown field is a `ValueError` raised by `Task`. Rejected: hidden `_created` and `_updated` init parameters and a second copy of the rules.
- The temporary file lives next to the target, because `os.replace` is atomic only within one filesystem, and a `finally` removes it after a failure. If the target is a symbolic link, the temporary file lives next to the real file.
- The task-to-data conversion is two private functions in `storage.py`, with the field names taken from `dataclasses.fields(Task)`. M8 revisits.
- One error type: every corrupt-file failure is a `ValueError` (`JSONDecodeError` and `UnicodeDecodeError` are subclasses), so M3's CLI catches one type. No custom exception class until M3 needs to tell the cases apart.
- Known limit: no `fsync` before the replace (a `ponytail:` comment in `storage.py` names the upgrade).
- Stored dates are not compared with the clock (review of PR #25). Naive local time means a clock set back an hour, a changed time zone, or a fixed clock would make a file that was valid when saved unloadable and lock every command out of all tasks.
  Only the constructor holds a new task to the clock. A hand-edited far-future date on a stored task now loads.
- `save` runs every record through the rules `load` applies, before it creates anything (review of PR #25), so it cannot replace the last good file with one `load` rejects.
- A save killed between creating the temporary file and the replace leaves a hidden `.tasks.json.*.tmp` file. `README.md` documents the `.gitignore` pattern. Rejected: deleting stale temporary files at the start of `save`, which could remove another process's file mid-save.
- An atomic save needs write permission on the directory, where a plain write needs it only on the file. That comes with replacing by rename.
- Audit findings addressed: G2 (a test that passes against a non-atomic save) and G3 (corrupt file handling).

### M3. First slice: add and list

Branch `feature/add-and-list`. Covers features 3 and 5, project-level list only, in `./tasks.json` of the current directory (D2); `--dir` arrives in M7.

Suggested seam: `main(argv: list[str] | None = None) -> int`, so tests call `main(["add", "Buy milk"])` directly, with `monkeypatch.chdir(tmp_path)` and `capsys`.

- [x] Given an empty project directory, when `add "Buy milk"`, then exit code is 0, the project file holds one task with ID 1 named "Buy milk" with no due date, and the output names ID 1.
- [x] Given A (due 2026-11-02, `LOW`), B (due 2026-11-01, `LOW`), C (due 2026-11-01, `CRITICAL`), D (`DONE`), and E (due 2026-11-03, `IN_PROGRESS`), when `list`, then the order is C, B, A, E and D is absent.
- [x] Given four tasks all due 2026-11-01 with priorities `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`, when `list`, then the order is `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`.
- [x] Given a task with no due date (`MEDIUM`) and a task due 2026-11-01 (`LOW`), when `list`, then the dated task comes first (Q2). Given two tasks with no due date, `LOW` added first and `HIGH` second, then `HIGH` comes first.
- [x] Given `add "Pay rent" --priority URGENT`, then argparse exits with code 2 and no file is written.
- [x] Given `add "Pay rent" --due 2026-13-45`, then exit code is 2 with an error line and no traceback.
- [x] Given `add ""`, then the exit code is nonzero, an error line is printed, and no file is written.
- [x] Given a corrupt project file, when `list`, then a one-line error is printed, the exit code is nonzero, and there is no traceback.
- [x] Given `add "Pay rent" -p HIGH -D 2026-11-02`, then the stored task equals the one from `add "Pay rent" --priority HIGH --due 2026-11-02`.
- [x] Given stored IDs 1 and 5, when `add "third"`, then the new task has ID 6: highest + 1, not the count.
- [x] Given two current tasks with the same due date and priority, stored with the higher ID first, when `list`, then the lower ID comes first.
- [x] Given no file, or only `DONE` tasks, when `list`, then it prints `No current tasks in <path>` and exits 0.
- [x] Given a task, when `list`, then its line holds the ID, status, priority, due date (`-` when there is none), and name, in that order.
- [x] Given a corrupt project file, when `add "Buy milk"`, then the exit code is 1, one error line is printed, and the file is unchanged. Given a directory where `tasks.json` should be, when `list`, then the exit code is 1 with one error line.
- [x] Given `add "Pay rent" --due 2026-11-02T10:00:00Z` (a UTC offset), then the exit code is 2 and the error line names `--due` and `YYYY-MM-DDTHH:MM:SS`. Given `add "Pay rent" --priority URGENT` or `-p high`, then the exit code is 2 and the error line lists `CRITICAL`, `HIGH`, `MEDIUM`, and `LOW`. (PR #26 review)
- [x] Given a project file with a record that has a key named `cls`, or a file nested 200,000 deep, when `list` or `add`, then the exit code is 1, one error line is printed, and the file is unchanged. (PR #26 review)
- [x] Given a task whose name holds a newline or an escape character, when `list`, then it is one line with the character shown as `\n` or `\x1b`. Given standard output that cannot encode a character, then it is shown as an escape and the exit code is 0. (PR #26 review)
- [x] Given `add` with a name that UTF-8 cannot hold, then the exit code is 1, the error says the name must be valid UTF-8 text, and no file is written. The same text in a stored record makes `load` report that record. (PR #26 review)
- [x] Given `list` piped to a reader that exits after one line, then standard error stays empty and the exit code is 1. Given a write that fails after `add` has saved, then the error says `cannot write the output` and the task stays saved. (PR #26 review)
- [x] Given a stored record with a key that holds an escape character and a line break, when `list`, then the error is one line with the key shown as escapes. Given a name with a bidirectional control such as U+202E, then it is shown as `\u202e`, and the zero-width joiner and the wide space stay text. (PR #26 review, second round)
- [x] Given standard output that is a read-only descriptor, when `list` or `add`, then the exit code is 1, standard error holds exactly one line, and `add` has saved the task. Given standard output that is closed, then the exit code is 0 and standard error is empty. (PR #26 review, second round)

**Think about:**

- argparse errors raise `SystemExit` with code 2 ([argparse]). How does a pytest test assert that?
- Two tasks with the same due date and priority: which comes first, and does a test pin it?
- What does `list` print when nothing is current? Which fields fit on one line? Does it show `start` and `stop` (Q3), and what does it print for a missing due date? Should the empty-list message name the file it read (D2), so a second list started from a subdirectory explains itself?
- The generated `task-tracker` script calls `main()`. How does the return value become the process exit code? ([entry points])
- Where does "highest ID + 1" get computed?

**Decided (2026-11-01):**

- Exit codes: 2 for a bad option value, which argparse reports itself (an unknown priority, an unparsable `--due`, or a `--due` with a UTC offset); 1 for everything else that goes wrong at runtime (a blank name or one UTF-8 cannot hold, a corrupt or unreadable file, an output that cannot be written). Both print one error line on standard error and never a traceback.
  A reader that closes the pipe early (`list | head -1`) ends the output quietly, also with 1, as Python's `signal` documentation does.
- `main` has one `except (ValueError, OSError)` that prints `task-tracker: error: <message>` and returns 1. M2 already made every corrupt-file failure a `ValueError` naming the file, so there is still no custom exception class.
- `--due` is read by a small converter around `datetime.fromisoformat`. Every bad value, a UTC offset included, gives one message that names the flag and the form `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SS`, and exits 2. Changed in the review of PR #26: an offset first exited 1 from `Task`.
  The converter calls `as_naive_datetime`, the helper in `task.py` that holds the naive-time rule of D6, and only translates its error, so the rule lives in one place.
- The priority rank is the enum's definition order (`CRITICAL` first), not the string value (Review Focus 1). The sort key is `(due or datetime.max, rank, id)`: `datetime.max` stands in for a missing due date, and the ID settles ties so the order does not depend on how the file was written. M4 reuses the key for the first half of `list --all`.
- Q3: `add` does not set `start` or `stop`, and `list` does not show them. `add` does not set `description` either. Each would need a short flag the options table does not assign yet.
- A list line is the ID, status, priority, due date (`-` when there is none), and name, with no header. `list` names the file it read only when nothing is current (D2).
- "Highest ID + 1" is computed in the `add` command, in `cli.py` (D5). The module split waits for M8.
- `main(argv)` lives in `src/task_tracker/cli.py` and `__init__.py` reexports it, so the `task_tracker:main` entry point is unchanged. Its return value becomes the exit code because the generated script wraps the call in `sys.exit` ([entry points]).
- `--priority` takes plain-string `choices`, with no `type=`: argparse converts before it checks `choices`, so a converter made the "invalid choice" message unreachable. `Task` turns the checked string into a `Priority`.
- `Task` refuses a name or description that UTF-8 cannot hold, such as the lone surrogate an undecodable command-line byte becomes, because `save` writes UTF-8. A file that holds one is a corrupt file that names the record.
- The commands return their lines and `main` prints them after the `try`, so a failed write is never reported as bad data, and `add` has already saved.
  Each line is escaped first: control characters, the line and paragraph separators, the bidirectional marks, embeddings, overrides and isolates, and anything the stream cannot encode, are shown as `\n`, `\x1b`, `\u2028`, `\u202e`. The error line on standard error goes through the same function, because an error can repeat text from the file.
  Rejecting them in `Task` was rejected: one such name in a shared file would make the whole list unloadable.
- A failed write discards standard output (points it at devnull) before the program exits, so Python's flush at exit cannot fail again: exit code 1 and one error line, not 120. With standard output closed (`task-tracker list >&-`) there is nowhere to print, and the commands finish with exit code 0.
- Known limit: two `add` commands at the same moment can both read the same list, so the second save replaces the first. A task is lost, and both took the same ID. No lock, as in M2; tracked in #27.

**Done when:** `uv run task-tracker add "Buy milk"` then `uv run task-tracker list` works in a scratch directory.

### M4. List all

Branch `feature/list-all`. Covers feature 4.

- [x] Given A, B, C, E from M3 plus done tasks D (completed 2026-10-10) and F (completed 2026-10-05), when `list --all`, then the order is C, B, A, E, F, D.
- [x] Given the same tasks, when `list -a`, then the output equals `list --all`.
- [x] Given two done tasks with the same date completed, stored with the higher ID first, when `list --all`, then the lower ID comes first.
- [x] Given a done task with an earlier due date than every open task, when `list --all`, then it still comes after all the open tasks.
- [x] Given a file with only done tasks, when `list --all`, then they are listed by date completed; when `list`, then it prints `No current tasks in <path>` and exits 0.
- [x] Given no file, when `list --all`, then it prints `No tasks in <path>` and exits 0; when `list`, then it still prints `No current tasks in <path>`.
- [x] Given a corrupt project file, when `list --all`, then a one-line error is printed, the exit code is 1, and the file is unchanged.

**Think about:** can the first half reuse the M3 ordering instead of repeating it?

**Decided (2026-11-07):**

- The done half sorts by date completed, then ID, the same tie rule as M3. Rejected: the M3 key (due date, priority, ID), because `README.md` feature 4 and issue #8 say completed date, and most done tasks have no due date.
- The list line stays as M3 made it: ID, status, priority, due date, and name. A reader cannot see date completed from the line, which is accepted for now.
- `list --all` over an empty or missing file prints `No tasks in <path>`, because done tasks count under `--all`. Plain `list` keeps `No current tasks in <path>`.

### M5. Update

Branch `feature/update-task`. Covers feature 6.

- [x] Given task 1 "Buy milk" (`LOW`, created and updated 2026-10-01 09:00), when `update 1 --name "Buy oat milk" --priority HIGH`, then the name and priority change, updated is later than 2026-10-01 09:00, created is unchanged, and the other tasks are untouched.
- [x] Given task 1 is `TO_DO`, when `update 1 --status DONE`, then date completed is set to the current time.
- [x] Given task 1 is `DONE`, when `update 1 --status TO_DO`, then date completed is `None` (Q4).
- [x] Given no task 99, when `update 99 --name x`, then the exit code is 1, stderr names 99, and the file is unchanged.
- [x] Given `update 1` with no fields, then the behavior you choose (error or no-op) is pinned.
- [x] Given `update 1 -n "Buy oat milk" -p HIGH`, then the result equals `update 1 --name "Buy oat milk" --priority HIGH`.

**Think about:** who sets updated, the command or the task? What stops `update` from changing the ID or the created date? `due` is nullable (Q2): how does a user clear a due date? Can `update` set `start` and `stop` (Q3)? Pin whichever you choose.

**Decided (2026-11-07):**

- The task sets `updated`, in a `Task.update(...)` method that also sets or clears date completed (Q4) and runs the same checks as the constructor. The command only parses options and saves. Rejected: the command assigning fields itself, which would need the model's clock and checks or a copy of them.
- `Task.update` has no parameter for `id`, `created`, `updated`, `description`, `start`, or `stop`, so a caller cannot change them. `update` has no option for them either.
- `--clear-due` (`-C`) sets `due` to `None`, and argparse refuses it together with `--due`. Rejected: `--due none`, a reserved word that the date reader would have to special-case.
- `update 1` with no option is an error that names the options: exit 1, file unchanged. Rejected: a silent no-op, which hides a typo that drops every flag.
- `update` cannot set `start` and `stop` (Q3 is closed).
- Taken as defaults, not separately confirmed: a value equal to the current one changes nothing, `updated` included; `DONE` to `DONE` keeps the date completed; and `-C` as the short form.

**Amended 2026-11-07 (review of PR #29):**

- The clock never makes an update fail. `updated` is the later of the clock and the stored `updated`, and a date completed given by reaching `DONE` is the later of the clock and `stop`. Naive local time (D6) can move back between two commands, after a time zone change for one, and the first version refused every update on such a task.
- An update that changes nothing does not write the file. It prints `No change to task N: NAME` and exits 0. Rejected: rewriting the file and printing `Updated`, which made "changes nothing" untrue.
- The `ID` is ASCII digits and at least 1. Anything else, `0` and `-1` included, is a bad value (exit 2), not a task that cannot be found (exit 1).

### M6. Delete

Branch `feature/delete-task`. Covers feature 7.

- [x] Given tasks 1, 2, 3, when `delete 2`, then tasks 1 and 3 remain with their IDs unchanged.
- [x] Given no task 99, when `delete 99`, then the exit code is 1, stderr names 99, and the file is unchanged.
- [x] Given tasks 1, 2, 3, when `delete 3` then `add "New"`, then the new task's ID is 3 (D5: highest + 1 reuses the freed ID).
- [x] Given `delete 2` and the answer "n" (patch `input` with `monkeypatch`), then nothing is deleted. Given the answer "y", then task 2 is deleted. In both cases the prompt includes task 2's name (Q5).

**Think about:** the prompt exists to catch a reused ID, so what must it print? A script can answer the prompt on standard input (`echo y | task-tracker delete 1`); a `--yes` flag is deferred until you need one.

**Decided (2026-11-07):**

- The prompt prints the ID and the name: `Delete task 2: Buy milk? [y/N]`, then a space. The name is the check against a reused ID (D5), and it is escaped like every other printed name.
- `delete 99` fails before any prompt: exit 1, stderr names 99, the file is unchanged. `ID` follows the same rule as `update` (ASCII digits, at least 1; anything else exits 2).
- `y` or `yes`, in any case, deletes. Anything else, the empty answer included, keeps the task, and the file is not written. Declining prints `Kept task 2: Buy milk` and exits 0. Success prints `Deleted task 2: Buy milk`.
- When there is no way to answer (standard input empty, at its end, not valid text, or closed; standard output or error closed; Ctrl-C), the command exits 1 with one error line and deletes nothing. A script with input to read can answer, as in `echo y | task-tracker delete 1`; `--yes` stays deferred (Q5), because it would save the pipe and not add a capability.
- After the answer the list is read again, and the task is deleted only if it still equals the one that was shown. Otherwise nothing is deleted and one error line says why. Rejected: reading once before the prompt, which would lose a task that another command stored while the person was typing (#27).
- The prompt goes to standard output, through `input(prompt)`. With standard output redirected to a file it is not visible, which is accepted. Rejected: standard error, which would move the tests off the `input` argument.
- Confirmed by the project owner: the default answer is no, `yes` is accepted next to `y`, declining exits 0, and the second read.
- Box 3 (`delete 3` then `add`) gives ID 3 under "highest + 1" and under a count of the remaining tasks, so it cannot tell them apart. The case that pins D5 is the gap: `delete 2` then `add` gives 4, where a count gives 3 and collides with task 3.
- From the review of PR #30: undecodable input counts as no answer, and `RuntimeError` is not caught (the closed streams are checked first). On a terminal an empty line goes to standard error before the error. An error return flushes standard output and discards it if that fails, so a prompt written to a pipe nobody reads cannot make the exit code 120.
  A `delete` with standard output closed exits 1, because the prompt needs it.

### M7. Global list

Branch `feature/global-list`. Covers feature 2.

Produces: one place that turns the global flag, `--dir`, the cwd, and the home directory into a file path.

- [x] Given `HOME` set to `tmp_path / "home"` and cwd `tmp_path / "project"`, when `--global add "Renew passport"`, then the task is in the global file under `tmp_path / "home"` and no project file exists.
- [x] Given one project task and one global task, then `list` shows only the project task and `--global list` shows only the global one.
- [x] Given no `.task-tracker/` under the fake home, then the first global add creates it.
- [x] Given `--dir tmp_path / "groceries"`, when `add "Milk"`, then the task is in `tmp_path / "groceries" / "tasks.json"` and no `tasks.json` exists in the cwd (D2). `-d` behaves the same.
- [x] Given `--dir` and `--global` together, or `-d` and `-g`, then argparse exits with code 2, an error line is printed, and no file is written.
- [x] Given `--dir` naming a directory that does not exist, when `list`, then the empty-list message is printed and the directory is not created.
- [x] Given `add "Milk" -d 2026-11-02` (a slip for `-D`), then no file or directory named `2026-11-02` is created.
- [x] Given the options after the command, such as `add "Milk" --global` or `list --dir elsewhere`, then argparse exits with code 2 (`unrecognized arguments`) and nothing is created. (added 2026-11-08)
- [x] Given `--dir ~/groceries` with `HOME` at the fake home (a shell does not expand `~` in `--dir=~/groceries`, and the program gets the same text either way), then the list is `home / "groceries" / "tasks.json"` and nothing named `~` is created in the cwd. (added 2026-11-08)
- [x] Given `--dir ~no-such-user/x`, then the exit code is 1, one error line quotes the text, and nothing is written. (added 2026-11-08, changed in the review of PR #31)
- [x] Given `--dir ""`, then the exit code is 2, the error names `--dir`, and nothing is written. (added 2026-11-08)
- [x] Given `--dir` naming a regular file, when `list` or `add`, then the exit code is 1, one error line is printed, and the file is unchanged. (added 2026-11-08)
- [x] Given a home directory that cannot be found, when `--global add "Milk"` or `--dir ~/groceries add "Milk"`, then the exit code is 1, one error line names the home directory, and nothing is written. (added 2026-11-08, the `--dir` case added in the review of PR #31)
- [x] Given `--help`, then `--global` and `--dir PATH` are listed. (added 2026-11-08)
- [x] Given `--dir nonexistent/../y` over an existing list in `y`, when `add` or `list`, then the existing tasks are kept and shown, because `load` and `save` resolve the same path. (added in the review of PR #31)
- [x] Given `HOME=relative/home`, when `--global add "Milk"` or `--dir ~/groceries add "Milk"`, then the exit code is 1, one error line says the home directory is not an absolute path, and nothing is created. `HOME=/` is accepted. (added in the review of PR #31)
- [x] Given a first save, then the directory that holds the list is created with mode `0o700`, and a directory that exists keeps its mode. (added in the review of PR #31)
- [x] Given a chosen list and a project list that both hold a task 1, when `update` or `delete` runs with `--global` or `--dir`, then only the chosen list changes. (added in the review of PR #31)

**Think about:**

- Top-level (`task-tracker --global add`) or per-subcommand (`task-tracker add --global`)? The [argparse] docs warn that a parent option and a subparser option with the same `dest` share one attribute. The same question applies to `--dir`.
- In a test of argparse (Python 3.14.7), `add Milk -d 2026-11-02` was rejected as an unrecognized argument when `--dir` belonged to the top-level parser, but silently set `dir='2026-11-02'` when it belonged to the `add` subcommand. Which placement fails safe?
- How do you make `--dir` and `--global` mutually exclusive in argparse? Check the argparse docs for groups.
- A typo'd `--dir` creates a new directory on the first `add`, because M2 creates missing parents. Is that acceptable, or should `add` require the directory to exist?
- Why does setting `HOME` isolate this test? Follow [Path.home] to [os.path.expanduser].

**Decided (2026-11-08):**

- Both options go on the top-level parser, before the command: `task-tracker --global add "Milk"`, `task-tracker -d DIR list`.
  Checked on Python 3.14.7: `add Milk -d 2026-11-02` exits 2 there and silently binds `directory='2026-11-02'` on the `add` subparser.
  After the command the options are refused (exit 2), which fails safe. The attributes are `use_global` and `directory`: `--global` would default to `global`, a keyword.
- The two options share one `add_mutually_exclusive_group()`, so argparse words the error and exits 2 in either order.
- `list` on a `--dir` that does not exist reports an empty list and creates nothing. `add` creates it, as the first `--global add` creates `.task-tracker/`; `save` already does this (M2). Rejected: requiring the directory to exist.
- `--dir` expands a leading `~` itself, because Zsh and Bash do not expand it in `--dir=~/x`. `_expanded` does it once, for `--dir` and for `--global` (the path `~/.task-tracker/tasks.json`), and turns the `RuntimeError` that `expanduser` raises (no home directory, or `~name` for a user who does not exist) into one error line and exit 1.
  Changed in the review of PR #31: it first expanded in the option's converter and exited 2, so one missing home exited 2 for `--dir` and 1 for `--global`. An empty `--dir` is still refused as a bad option value (exit 2), because `Path("")` is the current directory.
- The path is `args.directory.absolute() / "tasks.json"`: a relative `--dir` is joined to the cwd, an absolute one is kept and the cwd is never read (`Path.cwd() / directory` fails for an absolute `--dir` when the cwd has been deleted), and the printed path stays absolute.
  `load` and `save` both resolve the path (`save` always did), so `missing/../y` is `y` to both; `load` had asked the disk and read an empty list (review of PR #31). `list` still prints the path as typed.
- A home directory that cannot be found is one error line and exit 1, for `--global` and for the `~` of a `--dir`. `main` still does not catch `RuntimeError`.
  A relative `HOME` is refused too ("the home directory is not an absolute path"), because the global list would follow the cwd (review of PR #31; first accepted). `HOME=/`, and an empty `HOME`, which is the same `/` after `expanduser`, are accepted: they name one list from every directory, and `HOME=/` is how some containers and service users are set up.
- `HOME` isolates the tests because `Path.home()` calls `os.path.expanduser`, which reads `HOME` first on POSIX. The fixture is autouse, and the fake home is made with `tmp_path_factory.mktemp("home")`, outside the cwd, so the tests use the existing `project` fixture unchanged. Windows reads `USERPROFILE` and is not covered: CI runs on `ubuntu-latest`.
- Both options have `help=` text and a test that the top-level `--help` lists them (review of PR #29, point 6).
- The directory that holds a new list is created with mode `0o700`, like the file; one that exists keeps its mode (review of PR #31).
- Review of PR #31, 2026-11-08: seven threads. Fixed: a `..` after a missing directory (`load` resolves the path as `save` does), the directory mode, one home lookup with one exit code,
  help tests that ignore colour settings, `update` and `delete` tests on the chosen list, a `CLAUDE.md` sentence, and a relative `HOME` (in part: `/` and an empty `HOME` stay accepted).
- Taken as defaults, not separately confirmed: all of the above. The costs are in the `TODO.md` entries for 2026-11-08 (stray directory on a typo, `add` prints no path, more exposure to #27).

### M8. Refactor

Branch `feature/refactor-layers`. No behavior change: every test stays green, and tests change only their imports.

Produces: three layers that depend only downward. `domain` holds what a task is and how a list of tasks is numbered, found and ordered. `infrastructure` holds the files: the task file and which one to use. `cli` holds argparse, the commands and the terminal.

- [x] Given every module under `src/task_tracker/domain/` and `src/task_tracker/infrastructure/`, when its imports are read with `ast`, then `domain` imports nothing from `task_tracker` outside `domain`, and `infrastructure` imports only `domain` and itself.
      No import is relative, and none names the bare `task_tracker` package, which reexports `cli`. An empty layer fails the test, so it cannot pass by finding no files.
- [x] Given `priority.py`, `status.py` and `task.py` moved into `task_tracker/domain/`, then all 422 tests from M7 pass. The only test edits are imports and the four `task_tracker.task._now` patch strings, which are import paths too.
- [x] Given `domain/task_list.py` with `next_id`, `find`, `current_tasks` and `done_tasks`, then `cli.py` holds none of those rules, and breaking each on purpose (a count for the ID, a reversed priority rank, the first task for any ID, done tasks sorted by ID) fails a test.
- [x] Given a stored `DONE` task with no date completed, when `list` runs without `--all`, then the exit code is 0 and the task is not shown. The check that raises for it runs only under `--all` (new test, passes at once, pins the call).
- [x] Given `storage.py` moved into `task_tracker/infrastructure/`, then `test_storage.py` passes with only its imports changed.
- [x] Given `infrastructure/location.py` with `list_path(*, use_global: bool, directory: Path | None) -> Path`, then `cli.py` holds neither `_list_path`, `_expanded`, `_LIST_FILE` nor `_GLOBAL_DIR`, every M7 test passes, and the error texts are unchanged byte for byte.
- [x] Given `--help` for the program and for `add`, `list`, `update` and `delete`, captured with `NO_COLOR=1` and `COLUMNS=80`, then each output equals the one from `develop`.
- [x] Given `uv build`, then the wheel holds `domain/` and `infrastructure/`, and the installed `task-tracker list` runs from a directory outside the project.
- [x] Given `.github/workflows/tests.yml`, then it runs pytest with `--cov=task_tracker --cov-fail-under=95`, and `pyproject.toml` counts the child processes with `[tool.coverage.run] patch = ["subprocess"]`, so a `--cov-fail-under=100` run passes only with the patch (the review of PR #34 changed this from 80).
- [x] Given `CLAUDE.md`, then its project state names the layers, no line still places `_list_path` or `_expanded` in `cli.py`, and the tests.yml and coverage lines match the workflow.
- [x] Given the work deferred here, then two issues exist: #32 to split `tests/test_cli.py` by layer, and #33 to add `ARCHITECTURE.md`.

**Think about:**

- Which code decides what happens (ordering, defaults, completion rules), which does I/O (files, paths), and which talks to the user (argparse, printing)? Your global CLAUDE.md wants these as domain, infrastructure, and CLI layers.
- Could you swap JSON for SQLite by touching only the storage code? If not, what leaks?
- Does `main()` fit on one screen?
- Should CI enforce `--cov-fail-under=80`?

**Decided (2026-11-15):**

- Three layers, as the plan says, and no application layer. It would hold four thin functions, and each command's load, change, save sequence reads well in `cli.py` for now. #27's lock goes either around each command or in an `infrastructure` context manager, and that is decided in #27.
- `cli.py` stays one module. The tests patch `task_tracker.cli.load` and `task_tracker.cli.save`, so splitting the commands out would change those targets, and the file is still one concern. `tests/test_cli.py` (2092 lines) is not split either, because that needs a `conftest.py` and breaks "only imports change". Both go to a follow-up issue.
- The model moves as it is (`git mv`, so history follows). `domain/__init__.py` and `infrastructure/__init__.py` hold only a docstring and no reexports. Both exist so that each layer is a regular package. Tested in step 3: CI's mypy 2.1.0 and pylint 4.0.6 are clean without `infrastructure/__init__.py` too, so a missing one is not a CI failure (the audit had inferred that it was).
- Which code is which: ordering and numbering (`_PRIORITY_RANK`, `_current_order`, `_done_order`, the filter in `_list`, highest ID plus one, `_find`) move to `domain/task_list.py`. File choice (`_LIST_FILE`, `_GLOBAL_DIR`, `_expanded`, `_list_path`) moves to `infrastructure/location.py`, which takes plain values so that argparse stays in `cli.py`. Everything that parses, prints or exits stays.
- Messages move byte for byte, because M8 changes no output. `location.py` first carried one piece of CLI wording ("use --dir with a full path"), a known leak. The review of PR #34 removed it: `location.py` raises `HomeDirectoryError` with the reason only, and `main` adds the hint, so the output is the same.
  The new `domain` docstrings use no CLI wording.
- Swapping JSON for SQLite would not touch only the storage code. The leaks: `Path` is the store handle in `main`, in every command and in the "No tasks in {path}" message. `main` catches `ValueError` and `OSError`, and `sqlite3.Error` is neither. Every command loads and saves the whole list.
  No `Store` protocol is built: with one adapter it would be a hypothetical seam.
- `main()` fits on one screen (19 lines). The module is the long part (494 lines before the move).
- CI enforces `--cov-fail-under=95` on the total, which is 100% now (revised in the review of PR #34; the first version said 80, when the total was 98%).
  The terminal failure branches of `cli.py` run in child processes. pytest-cov 7.0.0 dropped its own subprocess support, and coverage 7.10 replaced it with `[tool.coverage.run] patch = ["subprocess"]`, which `pyproject.toml` now sets.
  The first version called this a limit and was wrong: it was a missing setting. A per-file gate is still not offered, because coverage.py's `fail_under` is a total.
- The `--help` baseline is rebuilt from a `develop` worktree at the end, in the same fixed environment. Python 3.14 colours help and wraps it by width, so `NO_COLOR=1` and `COLUMNS=80` are set and `FORCE_COLOR` and `PYTHON_COLORS` are unset.
- The decisions for M8 go in this block and not under new D numbers: D1 to D6 stay the M0 set.
- Spec-gap audit, 2026-11-15: 11 findings (none Material, 2 Should-fix, 6 Minor, 3 Note), all closed in this section and in the `TODO.md` entry of the same date. The two rated Should-fix were a missing `infrastructure/__init__.py` and a lint file set that skips every moved module. The first was tested in step 3 and does not fail CI, so it is withdrawn as a Should-fix and the file stays for the layout.
- Taken as defaults, not separately confirmed: all of the above. The costs are in the `TODO.md` entry for 2026-11-15.

### M9. Install and first release

Branch `release/0.2.0` from `develop`. Covers feature 1.

- [ ] Install from the local checkout with `uv tool install` ([uv tools]), then run `task-tracker list` from an unrelated directory.
- [ ] Add a `README.md` Usage section with one example per command.
- [ ] Open a PR from `release/0.2.0` into `main`. On merge, the version-bump workflow should compute a minor bump from the feat commits since `v0.1.0`, commit `chore(release): v0.2.0`, and tag `v0.2.0`.
- [ ] After that merge, confirm that the first version entry in `CHANGELOG.md` matches `## [0.2.0] - YYYY-MM-DD`, using the actual release date, and that its applicable Added, Fixed, and Changed sections list the feature, fix, and breaking-change commits since `v0.1.0`.
- [ ] After that merge, the Latest tag badge in `README.md` shows `v0.2.0`.
- [ ] Merge `main` back into `develop`. The bot commits only to `main`, so otherwise `develop` keeps the old version and has no `CHANGELOG.md`.
- [ ] After the release workflow and the merge back into `develop`, open `README.md` on both `main` and `develop` and confirm that its [Changelog](CHANGELOG.md) link resolves to the generated root `CHANGELOG.md`.

**Think about:** how does `uv tool install` pick up a local project instead of a PyPI package? Where does it put the executable, and is that directory on your `PATH`?

### M10. Concurrency lock (#27)

Branch `bugfix/concurrent-write-lock` (from `develop`). Covers issue #27. The fix lands in `develop` before M9's `release/0.2.0` is cut, so v0.2.0 carries it.

- [x] Given 20 `add` commands started at once in an empty directory, when they have all finished, then the file holds 20 tasks with 20 different IDs. (issue #27)
- [x] Given a process that died while holding the lock, when the next command runs, then it does not wait forever. (issue #27)
- [x] The choice is recorded in this plan with the platforms it supports. (issue #27; the "Decided" block below is that record.)
- [x] Given two `update` commands on different tasks at the same moment, when both have finished, then both changes are stored.
- [x] Given a task added while a `delete` prompt is open, when the answer is "y", then the deleted task is gone and the added task is stored.
- [x] Given `list`, then no lock is taken and no lockfile is created.
- [x] Given a `locked(path)` block that raises, then the lock is released and the next `locked(path)` proceeds.
- [x] Given a missing directory above the list, then the lock creates it with mode `0o700`, like `save`.
- [x] Given the Windows path, its wait-and-retry logic is pinned by a fake `msvcrt` in the tests, because CI cannot run the real one.

**Think about:**

- Where does the lock sit: around each command or in one context manager? The M8 "Decided" block left it here.
- Does `delete` hold the lock across the prompt? M6 rejected it: the prompt waits on a person, and the re-read-to-save is the window that matters.
- What happens to a lock whose holder was SIGKILLed? flock: the kernel releases it. `O_EXCL`: a stale file nobody may remove safely. Compare-before-replace: no file, but the race remains.
- Is the lockfile deleted on release? No: two processes could then hold locks on different inodes of one name.

**Decided (2026-12-08):**

- A blocking exclusive lock on a hidden sibling `.tasks.json.lock`, held from `load` to `save` by `locked(path)`, a context manager in `infrastructure/locking.py` ([fcntl], [msvcrt]). POSIX takes `fcntl.flock(LOCK_EX)`; Windows takes `msvcrt.locking(LK_NBLCK)` retried about every 50 ms with no cap, because `LK_LOCK` gives up after 10 attempts of 1 s. Rejected: `O_EXCL` (a stale lock
  after a crash fails the second acceptance box), compare-before-replace (the check-then-replace race remains, and 20 winners would need retries), and the `filelock` package (runtime dependencies stay empty; it is a dev-only transitive today).
- Scope: `add`, `update` and `delete`. `delete` locks only its re-read-to-save after the prompt, keeping M6's decision not to hold a lock across a person. `list` takes no lock: `os.replace` is atomic, so a reader sees a complete file, and locking readers would tax every read for no gain.
- Platforms: Linux and macOS (flock) and Windows (msvcrt), per the owner on 2026-12-08. The Windows path cannot run in CI (ubuntu-latest only); its logic is pinned by injection tests with a fake `msvcrt`, and the real-CRT behaviour, the release of a lock when a process dies included, is documented as assumed. This bullet is the record the third acceptance box asks for.
- The lockfile is created `O_RDWR | O_CREAT` with mode 0o600 next to the resolved target, so `missing/../y` and `y` share one lock as `load` and `save` resolve, and the directory above it is created with mode 0o700, like `save`. It is never deleted.
- A cost accepted: a write command that fails after the lock (a blank name, a missing task) leaves the lockfile behind, and `add ""` on a missing `--dir` creates the directory before the refusal. Before the fix those runs created nothing. Rejected: validating before the lock, which would copy `Task`'s name rules into `cli.py`.
- A property accepted: a holder that is alive but hung blocks other writers indefinitely on every platform, as `flock(2)` does; a dead holder's lock is released by the kernel on POSIX and with its handles on Windows. No timeout: it would turn a slow neighbour into an error.
- `--dir` naming a regular file now fails at the lock's `mkdir` with `FileExistsError` instead of later in `save`; still one error line and exit 1.

### M11. Releases-only distribution (#46)

Branch `feature/m11-native-distribution` (from `develop`). Covers issue #46, whose scope was reduced on 2026-12-15: standalone binaries on versioned GitHub Releases only. Decision record: `docs/superpowers/specs/2026-12-15-m11-releases-only-distribution-design.md`. Implementation plan: `docs/superpowers/plans/2026-12-15-m11-releases-only-distribution.md`. Issue #46 was amended to the
reduced acceptance criteria on 2026-12-15.

- [ ] The decision record exists and selects the packaging tool, artifact shape, architecture matrix, and all deferrals.
- [ ] Packaging setup: a `native` dev group with PyInstaller (build-only), `packaging/frozen_main.py` as the frozen entry, and `scripts/build-artifact.sh VERSION OS ARCH` producing `dist/task-tracker-<version>-<os>-<arch>[.exe]` plus a sibling `.sha256` file; verified by a real build and smoke test including exit codes.
- [ ] `release.yml`: `workflow_call` + `workflow_dispatch(tag)` triggers; version-consistency gate (tag == `pyproject.toml` == leading `CHANGELOG.md` entry, tag exists); four-runner matrix running the test suite, the packaged-CLI smoke test (`--help`, `add`, `list`, `update`, `delete`), and an architecture assertion; SHA-256 checksums;
      publishes the GitHub Release with no manual step (changed 2026-12-16, see Decided).
- [ ] `version-bump.yml` invokes `release.yml` as a reusable workflow after tagging, because GitHub suppresses workflow runs for tag pushes made with `GITHUB_TOKEN`.
- [ ] `tests.yml` runs the suite on `ubuntu-latest`, `ubuntu-24.04-arm`, `macos-latest`, and `windows-latest` with `fail-fast: false`.
- [ ] `package.yml`: the PR pipeline validates package metadata (`uv build`; name, `Requires-Python >=3.14`, no runtime `Requires-Dist`) and the contributor `uv tool install .` path, without publishing artifacts.
- [ ] `README.md` distinguishes contributor installation from the standalone download path: asset table, checksum verification, uninstall per path, the deferred-signing trade-offs and workarounds, the Linux glibc expectation, and disaster-recovery-only build notes.
- [ ] A real versioned release is cut end-to-end (likely `v0.3.0`): `release/*` → `main` → tag → pipeline → published release → artifacts, checksums, and version consistency verified → `main` merged back into `develop`.

**Deferred (owner decision 2026-12-15 — do not relitigate without the owner):**
PyPI publication and `uv tool install task-tracker` / `uvx task-tracker` (trusted publishing must be configured on pypi.org when un-deferred — an owner step); Homebrew tap and formula; WinGet or Scoop; code signing and macOS notarization; backfilling `v0.2.0` artifacts; Windows ARM64 and macOS Intel targets.

**Decided (2026-12-15):**

- Packaging tool: **PyInstaller** (6.15+ supports Python 3.14; the stdlib-only project avoids its usual hook-maintenance weakness). Briefcase rejected (GUI/mobile-oriented, heavyweight for a CLI); Nuitka rejected (slow builds, marginal gain for a tiny CLI).
- Artifact shape: **one-file executable** per platform. Accepted trade-offs: ~100–300 ms self-extraction startup and a higher chance of antivirus false positives, both documented in `README.md`.
- Architecture matrix: **four native runners** — `windows-latest` (Windows x64), `macos-latest` (macOS ARM64), `ubuntu-latest` (Linux x64), `ubuntu-24.04-arm` (Linux ARM64). PyInstaller cannot cross-compile, so each target builds and tests on its native runner. Linux binaries carry the build runner's glibc floor; `README.md` states the expectation instead of promising every distro.
- Windows channel: **deferred**; direct GitHub Release download is the only Windows path for now. WinGet was chosen as primary in discussion, then dropped with the scope reduction.
- Homebrew: **deferred**; no tap repository. The prebuilt-artifact formula shape was chosen in discussion, then dropped with the scope reduction.
- Signing/notarization: **deferred**. macOS Gatekeeper and Windows SmartScreen will warn on first run; `README.md` documents the workarounds (right-click → Open / `xattr -d com.apple.quarantine` on macOS; "More info" → "Run anyway" on Windows) and relies on SHA-256 checksums for integrity. Signing can be added later as a pipeline change without altering any user-facing path.
- Release trigger: `version-bump.yml` invokes `release.yml` via `workflow_call` after the tag push. A tag-push trigger alone cannot work: GitHub suppresses workflow runs for events produced by the built-in `GITHUB_TOKEN` (anti-recursion). `release.yml` also carries a `workflow_dispatch` trigger with a tag input for manual and disaster-recovery runs; the consistency gate runs on dispatch too.
- **Amended 2026-12-25 (project owner):** where the bump happens moved from merge to cut. The Cut Release workflow now computes the version at dispatch and commits it with the changelog entry to the release branch as `chore(release): vX.Y.Z`;
  `version-bump.yml` on merge reads that version, guards the tag, tags the merge commit, and invokes `release.yml` — it no longer runs the bump script. The `workflow_call` mechanism above is unchanged, and hotfix cuts share the flow via the workflow's `base_ref` input.
  Record: `docs/superpowers/specs/2026-12-25-release-cut-redesign-design.md`.
- Publication (owner, 2026-12-16, replacing the 2026-12-15 draft gate): the workflow publishes the release itself. Merging the release pull request is the approval. The draft gate left `v0.3.0` offering only source archives until someone clicked.
- Cross-platform failure policy (owner, 2026-12-15): the full four-platform matrix is a commitment. Test-infrastructure failures on Windows or Linux ARM are fixed within M11. If a failure points at real product behavior differing from an accepted assumption — notably the Windows `msvcrt` locking path, which M10 pinned with injection tests and "documented as assumed" — work stops and the
  finding goes to the owner before any change to `locking.py` behavior or to the matrix. No silent shrink, no silent product change.
- Milestone closure (owner, 2026-12-15): M11 ends by cutting a real release end-to-end; no gate-bypass test path is added, because the consistency gate is the safety being verified.
- Build mechanism: a thin `scripts/build-artifact.sh` wrapping PyInstaller CLI flags, not a committed spec file (`.gitignore` ignores `*.spec`); `packaging/frozen_main.py` mirrors the console script (`sys.exit(main())`) so exit codes propagate.
- Runtime dependencies stay empty; PyInstaller lives in a build-only dev group. No secrets: the pipeline uses `GITHUB_TOKEN` only.

[argparse]: https://docs.python.org/3/library/argparse.html
[dataclasses]: https://docs.python.org/3/library/dataclasses.html
[enum]: https://docs.python.org/3/howto/enum.html
[datetime]: https://docs.python.org/3/library/datetime.html
[json]: https://docs.python.org/3/library/json.html
[csv]: https://docs.python.org/3/library/csv.html
[sqlite3]: https://docs.python.org/3/library/sqlite3.html
[pathlib]: https://docs.python.org/3/library/pathlib.html
[Path.home]: https://docs.python.org/3/library/pathlib.html#pathlib.Path.home
[os.path.expanduser]: https://docs.python.org/3/library/os.path.html#os.path.expanduser
[os.replace]: https://docs.python.org/3/library/os.html#os.replace
[tmp_path]: https://docs.pytest.org/en/stable/how-to/tmp_path.html
[monkeypatch]: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
[capsys]: https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html
[pytest-cov]: https://pytest-cov.readthedocs.io/en/latest/config.html
[pytest exit codes]: https://docs.pytest.org/en/stable/reference/exit-codes.html
[uv dependencies]: https://docs.astral.sh/uv/concepts/projects/dependencies/
[uv tools]: https://docs.astral.sh/uv/guides/tools/
[entry points]: https://packaging.python.org/en/latest/specifications/entry-points/

### M12. Native installers and Homebrew (#53)

Branch `feature/native-installers` (from `develop`). Replaces M11's "standalone binaries only" scope (owner, 2026-12-16).

- [x] Each release carries a `.pkg` (macOS ARM64), a `.deb` (Linux x64 and ARM64), and the Windows `.exe`, each with a `.sha256` file; bare macOS and Linux executables are no longer published.
- [x] `brew install rgoshen/task-tracker/task-tracker`, after tapping this repository, installs the released version on macOS and Linux.
- [x] Pull requests and releases install each package on its own runner and run the installed command.
- [x] The release commits `Formula/task-tracker.rb` to `main` and fast-forwards `develop`, with no manual step.

**Decided (owner, 2026-12-16):**

- Installers and Homebrew are both required; neither is deferred.
- The installers are unsigned. macOS blocks the `.pkg` until the user allows it.
- This repository is its own tap: the formula needs no second repository and no token.

**Closed (2026-12-16):** met by `v0.4.0`. Not covered: installing through Homebrew on Linux ARM64 (its `.deb` is tested), and a real `brew upgrade`, which needs a second release.

### M13. Version reporting and done shortcut (#59)

Branch `feature/m13-version-and-done` (from `develop`). Approved design: [superpowers/specs/2026-12-16-m13-version-and-done-design.md](superpowers/specs/2026-12-16-m13-version-and-done-design.md); implementation plan: [superpowers/plans/2026-12-16-m13-version-and-done.md](superpowers/plans/2026-12-16-m13-version-and-done.md).

- [x] `--version`, `-V`, and `-v` print exactly `task-tracker <version>` and exit 0 without a command, without reading or creating a task file or a lockfile.
- [x] The version comes from the installed distribution metadata produced from `pyproject.toml`, in a checkout, a wheel, and the PyInstaller executable; `pyproject.toml` stays the only version source.
- [x] Smoke verification compares reported versions exactly: `smoke-test.sh COMMAND EXPECTED_VERSION` fails before any task command on a mismatch, and `verify-package.sh OS DIST EXPECTED_VERSION` and `verify-formula.sh FORMULA EXPECTED_VERSION` forward the expected version from the release gate and the checkout.
- [x] The generated Homebrew formula's `test do` asserts exact version equality.
- [x] `done ID` takes one ID and routes through the existing `_update`: identical output, completion timestamps, chosen-list behavior, errors, no-save no-op, and lock event order with `update ID --status DONE`.
- [x] `README.md`, `docs/implementation-plan.md`, and the new task-oriented `docs/user-guide.md` are updated together.

**Decided (owner, 2026-12-16):**

- The version is read with `importlib.metadata` from the installed distribution; a build-time generated module and a runtime `pyproject.toml` read were rejected (they add a second representation that can disagree with `pyproject.toml`).
- The version lookup runs inside the argparse action, not at parser construction (the plan specified
  `action="version"` with an eagerly computed string): a distribution whose metadata is missing stops only
  `--version`, with one error line and exit 1, and never a command that did not ask for it. The final review
  found the eager form turned a metadata problem into a total outage, against the one-line-error contract.
- The frozen build bundles the metadata with PyInstaller's `--copy-metadata task-tracker` instead of relying on hook inference; a real executable proved the failure without it.
- A successful or substring-matching `--version` is not proof: every smoke caller passes the expected version, and the contributor-install sequence uses the shared script instead of a second command sequence.
- `done` is parser-only: one positional `id` through `_task_id`, and `set_defaults(run=_update, name=None, priority=None, status=Status.DONE.value, due=None, clear_due=False)`. No separate completion, locking, or no-op logic; one ID per invocation, batch completion excluded.
- A separate user guide exists because technically correct options are hard to adopt when there is no getting-started path (spec gap G2); it is for users of the installed tool, not release maintainers.

**Closed (2026-12-17):** met by `v0.5.0`. The first release run stopped before publishing on all four
platforms — the workflow's interface probe was not pipefail-safe (GitHub runs `shell: bash` steps with
`-eo pipefail`) — fixed in #65 and re-dispatched against the same tag; the exact-version checks, the
regenerated formula, and the Homebrew installs verified the release. Not covered in a live run: the old-tag
branch of the probe (exercised by simulation; it acts only when rebuilding a pre-`v0.5.0` tag). Issue #59
closed at the merge of #63.

### M14. Task descriptions and a show command (#60)

Branch `feature/m14-task-descriptions-show` (from `develop`). Implementation plan: [superpowers/plans/2026-12-24-m14-descriptions-and-show.md](superpowers/plans/2026-12-24-m14-descriptions-and-show.md). The M5 note that `update` has no option for the description is superseded by this milestone; the M5 entry above keeps its original wording.

- [x] `add NAME --description TEXT` (`-m`) stores the description. Descriptions may be empty or multiline and keep their text exactly, surrounding whitespace included.
- [x] `update ID --description TEXT` (`-m`) changes it, and `update ID --clear-description` removes it. The two cannot be combined, as `--due` and `--clear-due` cannot.
- [x] `show ID` prints `ID`, `Name`, `Description`, `Created`, `Updated`, `Due`, `Completed`, `Status`, `Priority`, `Start`, and `Stop`, one `Label: value` line each, escaped for the terminal like other output (a literal `|` prints as `|`, unlike the table's `\x7c`). An absent Due or Completed prints `-`. A missing task prints `task-tracker: error: No task with ID n` and exits 1.
- [x] Giving a task the description it already has, including clearing an empty one, prints `No change to task ID: NAME`, writes nothing, and leaves `updated` unchanged.
- [x] A stored record with no `description` key loads as empty and reads never rewrite it. Every other field stays required, and unknown fields stay rejected.
- [x] `list` and `list --all` keep exactly six columns, so descriptions appear only through `show`. `start` and `stop` get no setters, and `show` displays their stored values.
- [x] `README.md`, `docs/user-guide.md`, this plan, `CLAUDE.md`, and `ARCHITECTURE.md` describe the feature. Issue #60 is updated and stays open until the pull request merges.

**Decided (2026-12-17 planning session, carried into the plan on 2026-12-24):**

- `--description` and `-m` work on `add` and `update`. `--clear-description` is long-only and cannot be combined with either description spelling on `update`.
- The program sets no length limit for descriptions, but shells and operating systems can limit command-line arguments. Descriptions are stored exactly, including line breaks and surrounding whitespace.
- Display is escaped for the terminal, as M3 and M4 output is. A line break prints as `\n`, so a multiline description prints as one line. A literal `\n` is displayed as typed and looks the same as an escaped line break. The table's `\x7c` for `|` does not apply to `show`.
- `list` keeps its six columns. `show` is the one place a description appears in full.
- `start` and `stop` get no setters. They are stored, and `show` displays them, because it displays every field.
- `show` prints eleven `Label: value` lines in the order above. Its missing-task error is capitalized, `No task with ID n`; the other commands keep their lowercase `no task` wording.
- A record with no `description` key loads as `""`; this is the only field with a load-time default, so a corrupt file is still refused.
- `show` is read-only: it takes no lock and never saves. The write commands keep their no-op check and the `locked(path)` window from load to save (#27).
- A value that looks like an option, such as `-x`, must be given as `--description=-x`: argparse reads a separate `-x` as an option and exits with code 2, while a separate `-1` is accepted.

**Closed (2026-12-24):** met by `v0.6.0`. The release ran cleanly on its first dispatch — no workflow fix
was needed this time — and the version-consistency gate, the four-platform builds and smoke tests, the
checksummed assets, the regenerated formula, and the Homebrew installs on the Ubuntu and macOS runners
verified it. Issue #60 closed at the merge of #67.

### M15. Filter and search in list (#61)

Branch `feature/m15-filter-and-search` (from `develop`). Implementation plan: [superpowers/plans/2026-12-24-m15-filter-and-search.md](superpowers/plans/2026-12-24-m15-filter-and-search.md).

- [x] `list --priority P` (`-p`), `list --status S` (`-s`), `list --due-before DATE` (`-D`), and `list --search TEXT` (`-S`) show only the matching tasks, in the usual order.
- [x] `list --search TEXT` matches the name or the description, ignoring case, as a substring of the text as given (`casefold`, so `STRASSE` matches `Straße`); `--search ""` matches every task.
- [x] Filters combine with AND: a task must match all of them, and they run before the current/done split, so the usual order is unchanged.
- [x] A filter that matches nothing prints `No matching tasks in <path>`, and one whose matches are all done tasks prints `No matching current tasks in <path>` in the plain scope; both exit 0, and the no-filter messages stay byte for byte.
- [x] Bad values exit 2 before any file access: an unknown `list` priority or status, a `--due-before` that is not a local date or date and time, and a filter option given twice (even with the same value twice).
- [x] `list` keeps exactly six columns, takes no lock, and never saves, with or without filters.
- [x] `README.md`, `docs/user-guide.md`, this plan, `CLAUDE.md`, `ARCHITECTURE.md`, and `AGENTS.md` describe the feature. Issue #61 is updated and stays open until the pull request merges.

**Decided (2026-12-24, the issue's own proposals adopted):**

- `--status DONE` implies `--all`, so it searches the done half instead of silently matching nothing; `--status TO_DO --all` still excludes the done tasks.
- `--search` reads the description too, because #60 shipped in `v0.6.0` (the proposal's condition). Case folding uses `str.casefold`, the text is used as given — no stripping, no word boundaries, no regular expression — and `""` matches every task.
- A filter option cannot repeat: one value each, and a repeat exits 2 even when both values are identical. `--all` keeps its harmless `store_true` repetition.
- `--due-before` is exclusive — a task due exactly at the given instant does not match, and a task with no due date never matches. Past dates are accepted; the `add`-only today rule does not leak into the filter. No `--due-after` is built (the issue: only if asked).
- Short forms: `-p` and `-s` match `add`/`update`; `-D` reuses the `--due` letter, renamed `--due-before` on `list`; `-S` is the free Shift next to `-s`, and both are read-only on `list`, so a slip cannot write anything.
- The filter rule is `filter_tasks` in `domain/task_list.py`: scope-agnostic — which half of the list a command shows stays with `current_tasks`/`done_tasks` in `cli.py` — preserving input order and never sorting.
- Message rule: with at least one filter, `No matching tasks in <path>` with exit 0 when nothing matched, and `No matching current tasks in <path>` when the matches are all done tasks the plain scope hides (issue #61 asks for "a clear line such as"; the owner chose the scope naming in the PR #73 review, 2026-12-25, superseding the original wording); with no filter, the existing messages stay unchanged.
- argparse's default abbreviation stays: on `list`, `--due` uniquely abbreviates `--due-before` and is accepted; `--s` is ambiguous (`--status`/`--search`) and exits 2. Documented, not special-cased.
- A search text that looks like an option, such as `-x`, must be written `--search=-x`, as for `--description` (M14 rule carried over).
- The top-level help's one-line `list` summary names the filters, following the M4 precedent for that line.

### M16. JSON output for list and show (#62)

Branch `feature/62-json-output` (from `develop`). Implementation plan: [superpowers/plans/2026-12-24-m16-json-output.md](superpowers/plans/2026-12-24-m16-json-output.md). #61's filters landed on `develop` with PR #73 (2026-12-25), after this milestone started;
this milestone adds no parallel filtering implementation, and the merge integration runs the deferred parity check. This entry is not a ship marker: the release automation closes the milestone.

- [x] `list --json` prints the selected tasks as one JSON array — the same ordering and the same `--all`/`-a` behaviour as the table — and `show ID --json` prints one task as one JSON object. An empty selection is `[]`, not a sentence.
- [x] Every task is an object with all eleven stored fields; dates are `YYYY-MM-DDTHH:MM:SS` strings, and absent `due` and `date_completed` are `null`. Non-ASCII text is written as UTF-8, not `\uXXXX` escapes, matching the storage file.
- [x] Errors keep their contract: the one `task-tracker: error:` line on standard error, the exit codes 0/1/2, and standard output carrying the document and nothing else on success.
- [x] `README.md` documents the field names and shape as a stable interface, and `docs/user-guide.md` carries a working example.
- [x] Integration with #61's filters: they landed with PR #73, and the merge integration exercised a matching filter with `--all`, a DONE selection, the done-only scopes, a description hit, and a no-match query through the combined parser, comparing the ordered IDs with the table rows (`tests/test_cli_list_filters.py`, mutation-verified). The cross-issue check recorded on #61 is complete.

**Decided (2026-12-24):**

- `--json` is a long-only option of `list` and `show`, per the issue's proposals: `show` exists, so it takes the flag; `add` prints the new task's ID only, so it does not. The other commands refuse the flag with exit code 2.
- Load and selection happen exactly once, and only the final representation changes: `_list` serializes the same `shown` selection the table renders,
  so the JSON ordering cannot diverge from it. The records come from `storage.task_record` — the private `_to_record` renamed and made public so
  `save` and the CLI share one validated conversion — and the public schema is pinned by tests written independently of it.
- The document is `json.dumps(..., ensure_ascii=False)` plus a newline, encoded as UTF-8 bytes: text stays text, as in the storage file (D1), even when
  stdout is configured for another encoding. Terminal-unsafe characters that JSON allows literally (DEL, the C1 controls, the separators, the bidi marks)
  become `\uNNNN` escapes — `_escape`'s `\xNN` form is invalid JSON — so the decoded text is unchanged and nothing drives the terminal.
- Machine bytes go to stdout's binary buffer through `_write_document`, advancing by the count each write accepts; a write that accepts none (0 or `None`)
  is an output failure, not a retry. A text-only stream without a buffer takes the decoded string directly. `_show` keeps the one error boundary: the
  broken pipe stays quiet, a failed write, a refused encoding, or a stopped sink is one diagnostic line and exit 1, and the discard-at-exit recipe now
  skips descriptorless streams.
- Compatibility is a promise, not a format lock: adding fields is allowed and consumers ignore unknown keys; removing, renaming, or incompatibly changing a field or its meaning requires a major version. Object key order and whitespace are not public.
- #61's filters are not implemented here and no parallel filtering is added: the starting `develop` has none, and when #61 lands, its commit integrates and the combined parser gets the parity test (a matching filter with `--all`, a DONE selection, a no-match `[]`). Until then the check stays outstanding on #61.
  (Superseded 2026-12-25: #61 landed with PR #73; the merge integration ran the parity test — see the acceptance item above.)

### M17. Unattended dependency updates

Spec: [superpowers/specs/2026-12-25-dependabot-automation-design.md](superpowers/specs/2026-12-25-dependabot-automation-design.md). Implementation plan: [superpowers/plans/2026-12-25-dependabot-automation.md](superpowers/plans/2026-12-25-dependabot-automation.md).

- [ ] The maintainer removes `Branch Naming` from the required checks on both rulesets, so bot commits can reach `main` and `develop`.
- [ ] Minor and patch `uv` updates merge into `develop` without a click; majors and GitHub Actions updates wait for a human.
- [ ] `main` follows when `develop` differs from it by dependency updates alone, and a shipped dependency change publishes a patch release.
- [ ] Confirmed by a first live run: a dry run, then a real one.

**Decided (2026-12-25):** new versions wait 7 days (security updates cannot); majors always require human review and merging; a shipped security update releases the same day.

**Decided (2026-12-27):** a new minor under `0.x` is a minor update and merges without review. CI runs the ruff version in `uv.lock` as `Run locked ruff`, and the sweep requires it.
