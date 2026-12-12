# Correct the Test-Count Attribution — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix the two documents that credit `tests/test_cli.py` with the suite's 501-test count — the file itself held 226 — per the final review's Minor finding on branch `feature/split-test-cli-32` (PR #38).

**Architecture:** Docs-only edits to `TODO.md` and the split plan document, plus a prepended `SUMMARY.md` entry. No code, no tests, and no suite-level "501" statement touched; one commit on the existing PR branch.

**Tech Stack:** Markdown; prettier and the super-linter Markdown gates; pytest unchanged.

**Spec:** The whole-branch review of PR #38, Minor finding 1, verbatim: "The '501 tests' claim is wrong for `test_cli.py`. Where: `TODO.md` (new `[2026-12-10]` entry, Objective), `docs/superpowers/plans/2026-12-10-split-test-cli.md` (lines 5 and 97), the SUMMARY entries... Fix: reword to 'the suite's 501 tests, 226 of them in `test_cli.py`', or leave it with a note." Review check of
every `501` occurrence in the repository: the SUMMARY.md entries and the issue #32 comment are all suite-scoped and correct — no change needed there. The review's "lines 5 and 97" maps to the current file as line 97 (the Objective quote) and line 76 (move-procedure step 1, which conflates the file's collected count with the suite total); line 5 carries no count.

## Global Constraints

- Docs only: nothing under `src/` or `tests/` changes; the suite stays at 501 passed / 100% coverage.
- Correct only the wrong attributions (the file credited with 501). Suite-level statements — "The suite is unchanged: 501 passed", "501 tests collected", `TODO.md` step 4's gate — are accurate and stay untouched.
- Markdown gates on every touched file: prettier-clean, no line over 400 characters (super-linter markdownlint), trailing newline (end-of-file hook).
- Conventional Commit, type `docs`; prepend the `SUMMARY.md` entry before committing; no co-author or AI-generation tags.
- Commit on `feature/split-test-cli-32` and push — PR #38 updates automatically; no new PR, no merge.

## Review Focus

1. **A "fix" that edits a correct suite-level count** — e.g. a SUMMARY entry or `TODO.md` step 4. Pinned by: Step 4's grep classification of every `501` hit before and after the edit.
2. **The plan's Objective quote drifting from `TODO.md`'s entry** — the two must carry the same reworded phrase. Pinned by: Step 4's grep showing the identical new wording in both files.
3. **Prettier or the Markdown gates reflowing an edited line** (over 400 chars, or a prettier diff) so PR #38's Lint job fails. Pinned by: Step 4's prettier `--check` and the 400-char scan on all three files.

---

### Task 1: Reword the three lines and ship

**Files:**

- Modify: `TODO.md` — the `[2026-12-10] Feature: Split tests/test_cli.py` entry, Objective line
- Modify: `docs/superpowers/plans/2026-12-10-split-test-cli.md` — line 97 (Objective quote) and line 76 (move-procedure step 1)
- Modify: `SUMMARY.md` — prepend the entry for this commit

- [x] **Step 1: `TODO.md` Objective**

Replace `(2,357 lines, 501 tests)` with `(2,357 lines, 226 of the suite's 501 tests)`.

- [x] **Step 2: Plan line 97**

The plan quotes the `TODO.md` entry: apply the identical replacement so the quote stays in sync.

- [x] **Step 3: Plan line 76 (move-procedure step 1)**

The current text says to collect `tests/test_cli.py` and "note the total (501 at the start; it only ever stays 501)" — that file collects 226; 501 is the suite. Reword the parenthetical to: `(the file itself holds 226; the suite total stays 501 throughout)`. The command stays as written.

- [x] **Step 4: Verify the wording and the Markdown gates**

Run: `grep -n "226 of the suite" TODO.md docs/superpowers/plans/2026-12-10-split-test-cli.md`
Expected: one hit in each file, identical phrase.

Run: `grep -rn "501" TODO.md docs/superpowers/plans/2026-12-10-split-test-cli.md SUMMARY.md | grep -v "501 passed\|501 collected\|501 tests, 100\|501 tests and 100\|501 tests still pass\|226 of the suite\|below 501\|stays 501"`
Expected: no hits — every remaining `501` is suite-scoped or part of the new wording.

Run: `npx -y prettier@3 --check TODO.md SUMMARY.md docs/superpowers/plans/2026-12-10-split-test-cli.md docs/superpowers/plans/2026-12-10-fix-test-count-wording.md`
Expected: all four pass (run `--write` on any file that fails, then re-check).

Run: `awk 'length > 400 {print FILENAME": "FNR}' TODO.md SUMMARY.md docs/superpowers/plans/2026-12-10-split-test-cli.md docs/superpowers/plans/2026-12-10-fix-test-count-wording.md`
Expected: no output.

- [x] **Step 5: Sanity-run the suite (docs-only change)**

Run: `uv run pytest --cov=task_tracker --cov-report=term -q`
Expected: `501 passed`, `TOTAL 493 0 100%` — proves nothing else moved.

- [x] **Step 6: Fix the Markdown gates CI flagged (Task 2 scope, same commit)**

PR #38's Lint job failed on both Markdown linters after the first push. The complete CI failure list (super-linter run 48705874849):

- **MD013/line-length (limit 400 characters, counted in characters — macOS `awk` counts bytes and overstates lines containing em dashes):** 23 lines in the split plan (Review Focus item 2; the whole File Structure table, whose prettier-padded rows are 504 characters; the deviation, import-mode, and step-2 paragraphs; five task-block lines) and 10 lines in `SUMMARY.md` (the Summary or
  Rationale paragraph of ten entries). Pre-existing >400-byte lines in `TODO.md` and older `SUMMARY.md` entries are ≤400 characters and pass — untouched.
- **textlint terminology (7 errors):** `SUMMARY.md`: `line-break` → `line break`. Split plan: `blank line` ×2 → `empty line`, `parametrize id` → `parametrize ID`, `parametrize ids` → `parametrize IDs`, bare `TODO.md` in the Step 1 heading → backticked, `Risks & Tradeoffs` → `Risks and trade-offs`.

Fixes: rewrap every >400-character line of the three branch-authored Markdown files at word boundaries (≤390, continuation indent matching the list marker); convert the File Structure table to a nested bullet list (table rows cannot wrap); apply the seven terminology fixes; keep the new entry and this plan under the same gates.

A second textlint round, run on the push of this fix, flagged the fix plan's own prose: lowercase `markdown` for `Markdown`, `repo` for `repository`, and three bare `TODO.md` references. All are fixed in the follow-up commit, and the phrases above show the linter's preferred form.

- [x] **Step 7: Verify, paper, commit, push**

Run: `python3 -c "..."` character-count scan over the four branch-authored Markdown files
Expected: no line over 400 characters.

Run: `npx -y prettier@3 --check` over the same four files
Expected: all pass.

Run: `grep -n "blank line\|line-break\|Tradeoffs" SUMMARY.md docs/superpowers/plans/*.md`
Expected: no hits in branch-authored files.

Run: `uv run pytest --cov=task_tracker --cov-report=term -q`
Expected: `501 passed`, `TOTAL 493 0 100%` (docs-only change).

Prepend the `SUMMARY.md` entry (Change Type: Docs; the wording correction and the markdown-gate fixes; the CI run that exposed them), then:

```bash
git add TODO.md SUMMARY.md docs/superpowers/plans/
git commit -m "docs: correct the test-count wording and pass the Markdown gates"
git push
```

PR #38 updates on push and its Lint job re-runs. No merge; the owner integrates.
