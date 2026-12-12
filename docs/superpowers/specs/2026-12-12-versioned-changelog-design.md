# Versioned Changelog Design

## Intent

Make each release's user-visible changes easy to discover and verify. The project should keep one automatically generated `CHANGELOG.md` that records what every released version adds, fixes, and changes.

## Goals

- Preserve the existing dated, versioned `CHANGELOG.md` entries generated from Conventional Commits.
- Make the changelog discoverable through a clearly visible link in `README.md`.
- Add an explicit M9 acceptance criterion verifying that the `v0.2.0` release creates the correct changelog entry.
- Keep `docs/implementation-plan.md` and GitHub issue #13 aligned with the expanded M9 scope.

## Non-goals

- Changing the version-bump or changelog-generation logic.
- Hand-editing generated changelog entries.
- Adding curated GitHub Release notes or a second release-notes source.
- Retroactively rewriting commit-derived wording.

## Anti-goals

- Duplicate release-notes sources that can drift apart.
- A manual changelog step that can be forgotten during a release.
- Treating the existence of `CHANGELOG.md` alone as proof that its version entry is correct.

## Constraints

- Release automation owns `CHANGELOG.md`; contributors must not hand-edit its generated entries.
- `scripts/bump-version.sh` already prepends `## [X.Y.Z] - YYYY-MM-DD` entries with applicable Added, Fixed, and Changed sections.
- The version-bump workflow commits and tags `CHANGELOG.md` on `main`; M9 must still merge `main` back into `develop`.
- The `README.md` link lands before the release workflow runs, so its target may not exist on the release branch. Do not hand-create a placeholder; verify that the link resolves after the automated release and the merge back to `develop`.
- A milestone change updates `docs/implementation-plan.md`, issue #13, and `README.md` together.

## Approaches

### Automatic changelog plus `README.md` link — selected

Keep the existing generator, add an explicit M9 verification criterion, and link `CHANGELOG.md` from `README.md`.

- **Pros:** no additional release work, one source of truth, and consistent version history.
- **Cons:** entry wording depends on the quality of Conventional Commit messages.

### Curated GitHub Release notes — deferred

Add human-written release highlights alongside the generated changelog.

- **Pros:** polished summaries for users.
- **Cons:** another manual release step and a second source to maintain; unnecessary for the current requirement.

### Issue-only clarification — rejected

Record the requirement without adding a `README.md` link.

- **Pros:** smallest documentation edit.
- **Cons:** leaves the changelog hard for users to discover.

## Implementation Shape

- Add a changelog link near the top of `README.md`.
- Add an M9 acceptance item requiring the generated `v0.2.0` entry to appear in `CHANGELOG.md` with the changes derived from commits since `v0.1.0`, using the applicable Added, Fixed, and Changed groups.
- Mirror that acceptance item in issue #13.
- Leave `scripts/bump-version.sh`, its tests, and `.github/workflows/version-bump.yml` unchanged unless implementation evidence shows the existing behavior does not satisfy this design.

## Builder Discretion

Choose the `README.md` link's exact wording and placement, provided it is visible without reading the entire document. Choose concise acceptance-criterion wording that preserves the verification requirement above.
