# ENG-215: Document the state dir's .gitignore and what the state branch tracks

- **Type**: Docs
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: State upgrades are never skipped; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 0 (docs only: about 4 lines in one file)
- **Depends on**: ENG-210, ENG-211
- **On merge**: none
- **Source**: BACKLOG.md `(docs)` item, from the ENG-210 ticket report

## Context

`scripts/init-state.sh` creates the state dir as a clone of an orphan branch and writes its `.gitignore`; once ENG-210 lands, that file and `migrations/017-state-scratch-ignore.sh` ignore `worktrees/` plus agent scratch directories (`scratch/`, `scratch-*/`). `docs/guide.md` Layers describes the state branch and `worktreeRoot` but never says what the state commit tracks, what is ignored, or that an agent must not write scratch files under the state dir. `docs/guide.md` is `CONTEXT.md`'s authority for state files, so Risk is `standard`.

## Scope

One doc, described against the code as ENG-210 leaves it (read ENG-210's Scope for the end state until it is integrated).

- `docs/guide.md`, `### Layers` (the paragraph on the state branch and the paragraph on task and scratch checkouts). It describes `scripts/init-state.sh` (the `.gitignore` it writes for a new state dir) and `migrations/017-state-scratch-ignore.sh` (adds the same rules to an existing state dir). Claims missing:
  - the state branch tracks everything under the state dir that the state dir's `.gitignore` does not ignore;
  - the `.gitignore` ignores the `worktreeRoot` checkouts and agent scratch directories (a directory named `scratch`, and directories whose name starts with `scratch-`, at any depth), and an existing state dir gets the same rules from a state upgrade;
  - agent scratch files must not be written under the state dir outside `worktreeRoot`; an agent with no scratchpad uses a temp directory instead (as the Shell commands scratch-files bullet of the shared rules states it after ENG-210).
- Claim already in the doc and still true, kept: `worktrees/` is gitignored (the sentence on `worktreeRoot`). Fix only if the new text makes it read as the whole ignore list.
- Docs searched for statements this makes untrue: `git grep -n -i "gitignore\|tracks\|tracked"` over the docs, the README, the init command, the templates, and the shared references finds only that `worktrees/` sentence, the REPO template's `worktreeRoot` comment ("gitignored there", still true), and an unrelated line on generated files. No other doc is made untrue. `scripts/init-state.sh`'s header comment does not mention the `.gitignore`; it is a code comment, not edited here.

**Out of scope:** any code or migration change, the shared rules (ENG-210 edits them), the README, and tests (docs only).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `docs/guide.md` states that the state branch tracks every state-dir file the `.gitignore` does not ignore, and that the `.gitignore` ignores `worktreeRoot` and the `scratch` / `scratch-*` directories (review-checked against `scripts/init-state.sh` and `migrations/017-state-scratch-ignore.sh`).
- [ ] `docs/guide.md` states that agent scratch files are never written under the state dir outside `worktreeRoot`, and that an existing state dir gets the ignore rules by state upgrade (review-checked against `references/common.md` Shell commands and the migration).
- [ ] Every changed sentence is true of the code at the branch tip.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-01 (review, text)

Source: reports/ENG-215-review-4.md; passed tips: none; bounced tip: 4d6d6a4e3a030e83162c1ca705e9be265b40b282

### Required fixes

- [x] docs/guide.md:198 - (text) Replace "An agent never writes scratch files under the state dir outside `worktreeRoot`: it uses its scratchpad, or a temp directory when it has none, so the state commit does not pick them up." with exactly: "An agent never writes scratch files under the state dir outside `worktreeRoot`: it uses its scratchpad; with none, a dir in its own checkout, or a temp directory when it has no checkout either, so the state commit does not pick them up."
