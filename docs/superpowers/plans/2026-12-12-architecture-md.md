# ARCHITECTURE.md (#33) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add `ARCHITECTURE.md` at the repository root per issue #33 — the three layers, where new code goes, the known leaks, and links to the decisions — and link to it from `CLAUDE.md` and `README.md`, dropping the repeated layer description from `CLAUDE.md`.

**Architecture:** A documentation-only change: one new file, two edits, one `TODO.md` entry, and this plan. Nothing under `src/` or `tests/` changes, so the suite (501 tests, 100% coverage) is an invariant baseline re-run after every commit. The Markdown gate runs the CI's own linters from the super-linter v8.7.0 container image, at the versions in the CI log.

**Tech Stack:** markdownlint 0.49.0, textlint 15.7.1 (terminology rule), prettier 3.8.4, codespell 2.4.2 — all from `ghcr.io/super-linter/super-linter:v8.7.0`; pytest and pre-commit through `uv run`.

**Spec:** GitHub issue #33, "Add ARCHITECTURE.md". Acceptance criteria, verbatim:

- Given `ARCHITECTURE.md`, then it passes markdownlint, the textlint terminology rule and prettier at the versions in the CI log.
- Given a new teammate, then the file tells them, in under two minutes of reading, where a new rule, a new storage format and a new command belong.
- Given `CLAUDE.md` and `README.md`, then each links to it and no longer repeats the layer description.
- Given the layers change, then the update to `ARCHITECTURE.md` is part of the same pull request (add the line to the pull request template if one exists).

Two corrections to the issue body, verified against the tree on 2026-12-12 and carried in the PR text:

1. The issue's fourth "known leak" — "location.py carries one piece of CLI wording" — was removed in the review of PR #34 (2026-11-15), recorded in the M8 "Decided" block in `docs/implementation-plan.md`: `location.py` raises `HomeDirectoryError` with the reason only, and `main` adds the hint (`_FULL_PATH_HINT` in `cli.py`). The document lists the three leaks that remain.
2. No pull request template exists under `.github/` (only `linters/` and `workflows/`), so the fourth criterion's template clause is vacuous. The same-pull-request rule is recorded in `CLAUDE.md` and in the last line of `ARCHITECTURE.md` instead, and the PR description repeats it.

## Global Constraints

- Branch `feature/add-architecture-md-33` from `develop` (baseline `28491e0`, up to date with `origin/develop` on 2026-12-12). Conventional Commits, lowercase scope matching `[a-z0-9_-]+`; no co-author or AI-generation tags. Prepend a `SUMMARY.md` entry before every commit (format in the `SUMMARY.md` history and global CLAUDE.md §11.6); the `TODO.md` entry lands in Task 1, before any other change.
- Documentation only: no file under `src/` or `tests/` changes. After every commit, `uv run pytest --cov=task_tracker --cov-report=term -q` gives `501 passed` and `TOTAL 493 0 100%`.
- The Markdown gate below runs at every task, at the CI's own versions from the log of run 48920668884 (2026-12-12): markdownlint 0.49.0 with super-linter's default config, textlint 15.7.1 with the terminology rule, prettier 3.8.4 `--check` with defaults (the repository holds no `.prettierrc`, `.textlintrc` or `.markdown-lint.yml`), and codespell 2.4.2 with super-linter's `.codespellrc`.
- markdownlint's config disables MD004, MD029, MD033 and MD036, sets MD013 `line_length: 400`, MD007 `indent: 2` and MD026's punctuation list, and turns off
  the `blank_lines` tag. Everything else is at markdownlint defaults: empty lines around headings (MD022), one H1 (MD025), heading levels increment by one
  (MD001), empty lines around lists (MD032), a language on every fenced code block (MD040), an H1 as the first line (MD041), no repeated empty lines (MD012),
  exactly one trailing newline (MD047), and `-` list markers throughout.
- textlint's terminology dictionary, from the CI failures of 2026-12-11 and the lint notes in CLAUDE.md: it flags `blank line` (use `empty line`), `id` and
  `ids` (use `ID` and `IDs`), `repo` (use `repository`), `line-break` (use `line break`), `indexes` (use `indices`), lowercase `markdown` (use `Markdown`),
  `Tradeoffs` (use `trade-offs`), and bare `TODO` and `TODOs`. Code spans and code blocks are not linted, so file references go in backticks (`TODO.md`) —
  the way this repository's own passing files write both the banned terms and the filenames.
- The gate's file set is `git ls-files --cached --others --exclude-standard` minus `.claude/` and `.serena/` — the tracked files plus new files not yet
  committed, which is what lets the gate lint `ARCHITECTURE.md` before Task 2 commits it, and what CI sees once the branch is pushed. Verified on 2026-12-12:
  `.venv`, `.env`, the caches and `CLAUDE.local.md` are ignored, so they stay out of the set.
- This plan document passes the same gate before it is committed (Task 1, Step 3); CI lints it like every other Markdown file once it is tracked.
- Pushing the branch, opening the PR, and ticking issue #33's boxes wait for the project owner (the repository convention, as in the M8 and split entries). Task 4 is gated accordingly.

## Review Focus

Failure modes the spec implies but no single check proves; each is pinned by the named step in the owning task:

1. **The issue's leak list is stale in one place** (the `location.py` wording, fixed 2026-11-15). A document that copies the issue verbatim states a leak that does not exist. Pinned by: Task 2's content lists only the three remaining leaks, each verified against `cli.py` and `location.py` on 2026-12-12; the PR text carries the correction.
2. **textlint terminology in the new prose** — the dictionary is broader than the repository's habits suggest. Pinned by: the Markdown gate at every task.
3. **Prettier rewrites the new file** — it is the only formatter in the chain that edits. Pinned by: `prettier --check` in the gate; on failure, `prettier --write` in the container, then re-read the file and re-run the gate (Task 2, Step 3).
4. **`CLAUDE.md` keeps layer detail after the edit** — the Testing section still mentions `cli.py` (the coverage patch counts the child processes that run its terminal failure branches) and the exit-code line still mentions `main`; both are operational, not layer description, and must survive. Pinned by: Task 3's grep step with the expected survivor list.
5. **Dead anchor links into `docs/implementation-plan.md`** — no linter in the chain checks fragments. Pinned by: Task 2's anchor-verification step, which greps the target headings before the file is committed.

## File Structure

- `ARCHITECTURE.md` (create, repository root) — the description this issue asks for; content pinned in Task 2.
- `CLAUDE.md` (modify) — "Project state": the layer-description block (current lines 11 to 17) is replaced by the pinned pointer paragraph; the rest of the file is unchanged.
- `README.md` (modify) — "Developer requirements": one new bullet linking to `ARCHITECTURE.md`.
- `TODO.md` (modify) — the new entry goes after the `[2026-12-10] Fix: PR #38 review` entry, before the trailing link-reference block.
- `docs/superpowers/plans/2026-12-12-architecture-md.md` (create) — this plan.
- `SUMMARY.md` (modify) — one prepended entry per commit.

## The Markdown gate (every task)

```bash
docker run --rm --platform linux/amd64 \
  -v "$PWD:/github/workspace" -w /github/workspace \
  --entrypoint bash ghcr.io/super-linter/super-linter:v8.7.0 -c '
    MD=$(git ls-files --cached --others --exclude-standard "*.md" | grep -vE "^\.(claude|serena)/")
    ALL=$(git ls-files --cached --others --exclude-standard | grep -vE "^\.(claude|serena)/")
    markdownlint -c /action/lib/.automation/.markdown-lint.yml $MD &&
    textlint -c /action/lib/.automation/.textlintrc $MD &&
    codespell --config /action/lib/.automation/.codespellrc $ALL &&
    prettier --check $MD'
```

Expected: no output from markdownlint, textlint or codespell, and `All matched files use Prettier code style!` from prettier. The image is amd64-only, hence
`--platform linux/amd64` — the same reason the documented `act` command carries `--container-architecture linux/amd64`. `act` is not installed on this machine;
the command above runs the same image CI uses. Baseline verified green on 2026-12-12 against the current tree.

If prettier fails: run `prettier --write` on the file inside the same container, re-read the file (an untracked file has no diff to review until it is staged), and re-run the gate.

## The other two gates (every task)

```bash
uv run pytest --cov=task_tracker --cov-report=term -q   # expect: 501 passed, TOTAL 493 0 100%
uv run pre-commit run --all-files                        # expect: every hook passes
```

---

### Task 1: Paper — branch, `TODO.md` entry, this plan

**Files:**

- Create: branch `feature/add-architecture-md-33`; `docs/superpowers/plans/2026-12-12-architecture-md.md` (this file)
- Modify: `TODO.md` (new entry), `SUMMARY.md` (prepended entry)

**Interfaces:**

- Consumes: nothing.
- Produces: the branch and the `TODO.md` entry the later tasks execute; Tasks 2 and 3 read the pinned content below.

- [ ] **Step 1: Create the branch**

```bash
git fetch origin
git switch develop
git merge --ff-only origin/develop
git switch -c feature/add-architecture-md-33
git status --porcelain   # expect: empty, except this plan file once written
```

- [ ] **Step 2: Write the `TODO.md` entry**

Insert after the `[2026-12-10] Fix: PR #38 review` entry and before the trailing link-reference block (the lines starting with `[ast]:`). Exact text:

```markdown
## [2026-12-12] Feature: ARCHITECTURE.md (#33)

**Objective:**
Add `ARCHITECTURE.md` per issue #33: the three layers and what belongs in each, the rule that they depend only downward, why `cli.py` stays one module, why there is no `Store` protocol, the known leaks, and links to decisions D1 to D6 and the M8 "Decided" block — links, not copies. `CLAUDE.md` and `README.md` each link to it, and `CLAUDE.md` no longer repeats the layer description.

**Approach:**
Branch `feature/add-architecture-md-33` (from `develop`). The plan is `docs/superpowers/plans/2026-12-12-architecture-md.md`; its pinned content and gates are
normative. One atomic commit per step, each with its own `SUMMARY.md` entry: paper, the file, the links, then verification and the remote. The issue's fourth
known leak (one piece of CLI wording in `location.py`) was removed in the review of PR #34, so the file records the three leaks that remain and the PR text
carries the correction. No pull request template exists, so the fourth acceptance criterion's template clause is vacuous; the same-pull-request rule goes into
`CLAUDE.md` instead.

**Tests:**
No new tests; the change is documentation, and the suite is the unchanged baseline (501 passed, 100% coverage) after every commit. The gates: the plan's Markdown gate (markdownlint 0.49.0, textlint 15.7.1 terminology, prettier 3.8.4, codespell 2.4.2, from the super-linter v8.7.0 image), `uv run pre-commit run --all-files`, and `uv run pytest --cov=task_tracker --cov-report=term -q`.

**Risks & Trade-offs:**

- **The issue's leak list is partly stale.** The fourth leak, one piece of CLI wording in `location.py`, was removed in the review of PR #34 (2026-11-15); the M8 "Decided" block records it. The file describes the current state, and the PR text carries the correction.
- **`CLAUDE.md` loses its module-placement detail** (the `list_path` and `_expanded` sentence and the layer bullets). It moves to `ARCHITECTURE.md`, the one description, and the same-pull-request rule keeps it current.
- **`AGENTS.md` still summarizes the architecture rules.** The issue scopes the de-duplication to `CLAUDE.md` and `README.md`, so `AGENTS.md` keeps its summary; a follow-up can point it at `ARCHITECTURE.md` if the owner wants one less copy.
- **The gate runs the linters from the CI image, not through `act`.** `act` is not installed here; the documented `act` command pulls the same `super-linter/super-linter:v8.7.0` image, and `docker run` gives the same linters at the same versions.
```

- [ ] **Step 3: Run the Markdown gate**

Run the gate command above. Expected: green — the tree's current files passed on 2026-12-12, and the two changed files follow the terminology and format rules in Global Constraints. If prettier reformats this plan, run `prettier --write` on it in the container, re-read, and re-run.

- [ ] **Step 4: Prepend the `SUMMARY.md` entry**

Fields: Change Type: Docs. Scope: `TODO.md`, `docs/superpowers/plans/2026-12-12-architecture-md.md`, `SUMMARY.md`. Summary: the plan and the `TODO.md` entry for
issue #33, including the two corrections to the issue body (the stale fourth leak, the vacuous template clause). Rationale: the issue's acceptance criteria and
the repository's paper-first convention (the M8 and split entries). Verification: the Markdown gate green; the suite untouched (501 passed, 100% coverage).
References: `TODO.md`: 2026-12-12 Feature: ARCHITECTURE.md (#33); Issue: #33.

- [ ] **Step 5: Commit**

```bash
git add TODO.md docs/superpowers/plans/2026-12-12-architecture-md.md SUMMARY.md
git commit -m "docs(plan): plan ARCHITECTURE.md for #33"
```

---

### Task 2: `ARCHITECTURE.md`

**Files:**

- Create: `ARCHITECTURE.md`
- Modify: `SUMMARY.md`

**Interfaces:**

- Consumes: the branch from Task 1.
- Produces: `ARCHITECTURE.md`, which Task 3 links to from `CLAUDE.md` and `README.md`.

- [ ] **Step 1: Write the file**

Voice: match the existing documentation — plain sentences, decisions referenced as (D1) to (D6), milestones as M8, issues as #27, filenames in backticks. Every line under 400 characters; `-` list markers; a language on every fenced code block. Sections and pinned content:

**The H1: Architecture** — one H1 (MD025, MD041).

Intro paragraph (2 to 4 sentences), pinned facts:

- What the program is: a single-user task-list CLI; Python 3.14; the standard library only at runtime (`dependencies = []` in `pyproject.toml`).
- The flow of one run: argparse parses argv in `cli.py`; `list_path` picks the list file; the command loads the list, applies the domain rules, and (for `add`, `update` and `delete`) saves under the lock; `main` prints the lines and returns the exit code — 0 on success, 2 for a bad option value, 1 for anything else, one `task-tracker: error:` line on standard error, never a traceback.
- Where the other documents sit: `README.md` is the product spec; `docs/implementation-plan.md` holds the milestones and the decisions.

**Section: The three layers** — pinned content:

- The rule: three layers under `src/task_tracker/`, depending only downward — `domain`, then `infrastructure`, then `cli`.
- What enforces it: `tests/test_architecture.py` reads every module's imports with `ast` and fails when a layer imports upward, uses a relative import, or names
  the bare `task_tracker` package; when `domain` imports a file or terminal module (`os`, `sys`, `pathlib`, `json`, `tempfile`, `shutil`, `argparse`) or calls
  `print`, `open` or `input`; when `infrastructure` imports `argparse`; and when a layer holds no modules.
- The `domain/` bullet: what a task is and the rules over a list.
  - `priority.py` and `status.py` (the `Priority` and `Status` `StrEnum`s).
  - `task.py` (the `Task` dataclass, `Task.restore` for rebuilding a stored task, `Task.update` for changing one, and `as_naive_datetime`, the one home of the
    D6 date rule).
  - `task_list.py` (`next_id`, `find`, `current_tasks`, `done_tasks`).
  - Pure: no file or terminal import.
- The `infrastructure/` bullet: the files.
  - `storage.py` (`load` and `save`, the atomic JSON write).
  - `location.py` (`list_path`, the one place that chooses the list file, and `_expanded`, the one home-directory lookup for `--global` and a leading `~`;
    `HomeDirectoryError` carries the reason and `main` adds the hint).
  - `locking.py` (`locked`, the exclusive list lock of #27).
  - It may import `domain` and knows nothing of the command line.
- The `cli.py` bullet: `main()`, the parser (`_build_parser`), the `add`, `list` (with `list --all`), `update` and `delete` commands, and the terminal output
  (`_printable`, `_say`, `_show`). `__init__.py` reexports `main` for the `task_tracker:main` entry point.

**Section: Where new code goes** — pinned content (this section carries the second acceptance criterion):

- A new rule about a task or a list — numbering, ordering, a field check — goes in `domain/`: `task.py` for one task, `task_list.py` for a list. It stays pure; the architecture test fails on a file or terminal import or a `print`, `open` or `input` call there.
- A new storage format, or a change to how the list is read or written, goes in `infrastructure/storage.py`; a new kind of list location goes in `location.py`; a new mutual-exclusion need goes in `locking.py`. Read Known leaks first: `Path` is the handle every command carries.
- A new command goes in `cli.py`: its options in `_build_parser`, its body in a private function that loads, changes and saves (a write command inside `locked(path)`), and returns its lines to `main`, which prints them. Keep `load`, `save` and `locked` imported at module level: the tests patch `task_tracker.cli.load`, `task_tracker.cli.save` and `task_tracker.cli.locked`.

**Section: Why `cli.py` stays one module** — pinned content:

- The commands and their tests meet at three names: the tests patch `task_tracker.cli.load`, `task_tracker.cli.save` and `task_tracker.cli.locked`, so splitting the commands into their own modules would change those targets.
- The file is still one concern — parse, run one command, print — and `main()` fits on one screen.
- The M8 "Decided" block records the decision (the Decisions section links it). The test tree was split by command in #32 (`tests/test_cli_add.py` and friends), but the patch targets did not move.

**Section: Why there is no `Store` protocol** — pinned content:

- M8 asked whether swapping JSON for SQLite would touch only the storage code. It would not; Known leaks lists what it would touch.
- A `Store` protocol with one adapter would be a hypothetical seam. It gets built when a second backend is real, and the leaks are what that work would fix first.

**Section: Known leaks** — pinned content. Lead-in: what a second storage backend would trip on first, from the M8 analysis. The three that remain (the issue's
fourth was fixed; see the Spec section above — do not list it):

- `Path` is the store handle: `main`, every command, and the empty-list message (`No tasks in <path>`) all carry a `Path`, not a store.
- `main` catches only `ValueError` and `OSError`; `sqlite3.Error` is neither, so a second backend's errors would escape as tracebacks.
- Every command loads and saves the whole list. #27's lock serialises writers — `add`, `update` and `delete` hold `locked(path)` from load to save, and `list` takes none — but the whole-list load-change-save shape stays.

**Section: Decisions** — pinned content:

- Lead-in: the decisions and their reasons live in `docs/implementation-plan.md`; this file links to them and does not restate them.
- The six links, link text equal to the heading text: [D1. Storage format](docs/implementation-plan.md#d1-storage-format), [D2. Where the lists live](docs/implementation-plan.md#d2-where-the-lists-live), [D3. CLI shape](docs/implementation-plan.md#d3-cli-shape), [D4. Test runner](docs/implementation-plan.md#d4-test-runner), [D5. Task IDs](docs/implementation-plan.md#d5-task-ids), [D6. Dates and times](docs/implementation-plan.md#d6-dates-and-times).
- [M8. Refactor](docs/implementation-plan.md#m8-refactor) with the link text "M8. Refactor (the layer decision behind this file)".
- The file's last line, pinned: "When the layers change, this file changes in the same pull request." — the fourth acceptance criterion's rule, in the document itself.

Length target: 60 to 90 lines; the whole file readable in under two minutes (the second acceptance criterion).

- [ ] **Step 2: Verify the anchors**

```bash
grep -nE '^### D[1-6]\. |^### M8\. ' docs/implementation-plan.md
```

Expected: six D headings and the M8 heading. GitHub's slugger lowercases, drops the period, and turns spaces into dashes: "### D1. Storage format" is `#d1-storage-format`, "### M8. Refactor" is `#m8-refactor`. Correct any link whose target heading differs.

- [ ] **Step 3: Run the three gates**

The Markdown gate, then pytest and pre-commit. Expected: green (see the gate sections). If prettier fails: `prettier --write ARCHITECTURE.md` in the container, re-read the file, re-run.

- [ ] **Step 4: The two-minute read-through**

Read `ARCHITECTURE.md` alone and answer, from the file only: where does a new rule go? A new storage format? A new command? All three must be answered by "Where new code goes" without opening another file (the second acceptance criterion). If any answer takes a detour, tighten that bullet.

- [ ] **Step 5: Prepend the `SUMMARY.md` entry and commit**

Fields: Change Type: Docs. Scope: `ARCHITECTURE.md` (new), `SUMMARY.md`. Summary: the file issue #33 asks for — the layers, where new code goes, why `cli.py`
stays one module, why there is no `Store` protocol, the three known leaks, and the decision links. Rationale: one description in one place, per the issue; the
issue's fourth leak is left out because the review of PR #34 fixed it. Verification: the gates green, with their numbers. References: `TODO.md`: 2026-12-12
Feature: ARCHITECTURE.md (#33); Issue: #33.

```bash
git add ARCHITECTURE.md SUMMARY.md
git commit -m "docs(architecture): add ARCHITECTURE.md"
```

---

### Task 3: The links from `CLAUDE.md` and `README.md`

**Files:**

- Modify: `CLAUDE.md` (the "Project state" block), `README.md` ("Developer requirements"), `SUMMARY.md`

**Interfaces:**

- Consumes: `ARCHITECTURE.md` from Task 2, so the links resolve to a committed file.
- Produces: the third acceptance criterion's state — both files link to `ARCHITECTURE.md`, and `CLAUDE.md` no longer repeats the layer description.

- [ ] **Step 1: Replace the `CLAUDE.md` block**

Replace this exact block (current lines 11 to 17, from "`list_path` in `infrastructure/location.py`" through the end of the "`cli.py`:" bullet):

```text
`list_path` in `infrastructure/location.py` is the one place that chooses the list file from them and the cwd, and `_expanded` in the same module is the one place that looks up the home directory (for `--global` and for a leading `~` in `--dir`): with none, or a relative one, it gives one error line and exit 1.
What exists is three layers under `src/task_tracker/` that depend only downward, and `tests/test_architecture.py` fails when one reaches up, or uses a relative import or the bare `task_tracker` package,
or when `domain` imports a file or terminal module (`os`, `sys`, `pathlib`, `json`, `tempfile`, `shutil`, `argparse`) or calls `print`, `open` or `input`, or `infrastructure` imports `argparse`:

- `domain/`: `priority.py` and `status.py` (the `Priority` and `Status` `StrEnum`s), `task.py` (the `Task` dataclass, with `Task.restore` for rebuilding a stored task and `Task.update` for changing one), and `task_list.py` (the rules over a list: `next_id`, `find`, `current_tasks` and `done_tasks`).
- `infrastructure/`: `storage.py` (`load` / `save`), `location.py` (`list_path`) and `locking.py` (`locked`, the list lock of #27). It may import `domain`.
- `cli.py`: `main()`, argparse, the `add`, `list` (with `list --all`), `update` and `delete` commands, and the terminal output (`__init__.py` reexports `main`). The commands stay in this one module on purpose: the tests patch `task_tracker.cli.load`, `task_tracker.cli.save` and `task_tracker.cli.locked`.
```

with this paragraph:

```text
The code is three layers under `src/task_tracker/` (`domain`, `infrastructure`, `cli`) that depend only downward. [ARCHITECTURE.md](ARCHITECTURE.md) says what belongs in each, why `cli.py` stays one module, and the known leaks; `tests/test_architecture.py` fails when a layer reaches up or does another layer's work. A layer change updates `ARCHITECTURE.md` in the same pull request.
```

- [ ] **Step 2: Add the `README.md` bullet**

After the line "- Test runner: pytest with pytest-cov (added in M1)" under "### Developer requirements", add:

```markdown
- Architecture: see [ARCHITECTURE.md](ARCHITECTURE.md) for the three layers and where new code goes
```

- [ ] **Step 3: The grep checks on `CLAUDE.md`**

```bash
grep -nE 'list_path|_expanded|task_list|locking|location\.py|storage\.py|domain/|infrastructure/' CLAUDE.md
```

Expected: no output — no module-placement or layer detail survives.

```bash
grep -nE 'cli\.py|`main`' CLAUDE.md
```

Expected survivors (operational, not layer description): the replacement paragraph's own mention of `cli.py` ("why `cli.py` stays one module"), the exit-code line ("`main` returns the exit code ..."), and the Testing line about the coverage patch counting the child processes that run `cli.py`'s terminal failure branches. Any other hit is a leftover: fix it.

- [ ] **Step 4: Run the three gates**

The Markdown gate, then pytest and pre-commit. Expected: green.

- [ ] **Step 5: Prepend the `SUMMARY.md` entry and commit**

Fields: Change Type: Docs. Scope: `CLAUDE.md`, `README.md`, `SUMMARY.md`. Summary: both files link to `ARCHITECTURE.md`; the layer-description block in
`CLAUDE.md` is replaced by the pointer paragraph, which also carries the same-pull-request rule (no pull request template exists to carry it). Rationale: the
third acceptance criterion; one description in one place. Verification: the gates green; the grep survivors are the pinned operational lines. References:
`TODO.md`: 2026-12-12 Feature: ARCHITECTURE.md (#33); Issue: #33.

```bash
git add CLAUDE.md README.md SUMMARY.md
git commit -m "docs: link ARCHITECTURE.md from CLAUDE.md and README.md"
```

---

### Task 4: Final verification and the remote (owner-gated)

**Files:**

- None — verification and the remote only.

**Interfaces:**

- Consumes: Tasks 1 to 3 committed on the branch.
- Produces: the pushed branch, the PR into `develop`, and the updated issue #33.

- [ ] **Step 1: The final full gate on the branch HEAD**

All three gates. Expected: green — 501 passed at 100% coverage, pre-commit clean, the four linters silent or "All matched files use Prettier code style!".

- [ ] **Step 2 (owner approval): Push**

```bash
git push -u origin feature/add-architecture-md-33
```

- [ ] **Step 3: Open the PR into `develop`**

Description skeleton, mirroring PR #38's shape:

```text
## Summary

<one paragraph: what and why, per issue #33>

Closes #33.

## Acceptance criteria

<the four boxes from the issue, ticked, each with one clause of evidence>

## Verification

<the gates with their numbers: 501 passed / 100% coverage, pre-commit, markdownlint 0.49.0, textlint 15.7.1, prettier 3.8.4, codespell 2.4.2 at their CI versions>

## Notes and risks

- The issue's fourth leak (the `location.py` CLI wording) was fixed in the review of PR #34; the file lists the three that remain.
- No pull request template exists, so the same-pull-request rule is recorded in `CLAUDE.md` and in the last line of `ARCHITECTURE.md`.
- `AGENTS.md` keeps its rules summary; the issue scopes the de-duplication to `CLAUDE.md` and `README.md`.
```

- [ ] **Step 4: Update issue #33**

Tick the four acceptance-criteria boxes in the issue body; add a comment with the PR link and the stale-leak correction.

- [ ] **Step 5: Watch CI**

The Lint and Tests runs on the branch go green; report the run links to the owner.
