# ENG-324: Document how rebase.py reports a failed gh pr list

- **Type**: Docs
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Merging stays gated (Paths `scripts/**`; the change edits only the header text of `scripts/rebase.py` and calls no gh create, ready, or merge); Rules agree across agents and Plugin paths stay portable (both guard the agent prompts, which this change does not edit)
- **Unverified assumptions**: none
- **LOC estimate**: 6 (a few header lines in `scripts/rebase.py`; no business logic)
- **Depends on**: ENG-323
- **On merge**: none
- **Source**: BACKLOG.md `(docs)` follow-up of ENG-323

## Context

`scripts/rebase.py` ends a failed run with an `<outcome> <child>: <cause>; unprocessed above: ...` line, and for a failed `gh pr list` (`Rebase.list_prs`) the cause is `gh pr list: ` plus one line. Once ENG-323 lands, that line is the first line of gh's stderr, else the first line of its stdout, else `exited non-zero`. The module header (the only doc of this script's output; `docs/guide.md`, `README.md`, `agents/rebase.md` and `commands/manage.md` do not describe it) names the `<outcome> <child>: <cause>` line and the exit 1 `gh` case but never says what the gh cause holds.

## Scope

Doc touched: the module docstring of `scripts/rebase.py`, which describes `Rebase.list_prs` (file exists only on branch `eng-284-port-rebase` until ENG-284 integrates; ENG-323 edits the same function, hence the dependency). The ticket changes no executable code.

- Under `Stdout`, at the `<outcome> <child>: <cause>; unprocessed above` entry, or in the `Exit codes` entry for exit 1 that lists gh: add the claim that when `gh pr list` exits non-zero the outcome is `failed`, the cause is `gh pr list: ` followed by a single line, and that line comes from the first source that is non-empty, in order: the first line of gh's stderr, the first line of gh's stdout, the text `exited non-zero`. State that the sources are never joined.
- Claim that is missing, not wrong: no existing header sentence describes the glued form (searched `docs/`, `README.md`, `agents/`, `commands/`, `pipelines/`, `references/` and the header for `gh pr list:` and `exited non-zero`; the only hits are the gh command lines in `agents/rebase.md` and `commands/init.md`, which describe other calls). The implementer repeats the search after ENG-323 lands and fixes any sentence that describes the cause differently.
- Do not quote the wording of a stderr message gh prints; it is gh's, not the script's.

**Out of scope:** any change to `list_prs` or other code (ENG-323); the `git rebase` and `push` cause lines; `docs/guide.md`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The `scripts/rebase.py` header states that a failed `gh pr list` reports outcome `failed` with cause `gh pr list: ` plus one line taken from the first non-empty of: gh's stderr, gh's stdout, `exited non-zero`, in that order, and that they are not concatenated. Review reads it against `Rebase.list_prs` as ENG-323 leaves it.
- [ ] The header's statements of the exit code for a gh failure (exit 1) and of the line shape are unchanged.
- [ ] No executable line of `scripts/rebase.py` changes: a diff against the base touches only the module docstring, and the existing acceptance tests keep their assertions and pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Discarded - 2026-12-31

Obsolete: scripts/rebase.py no longer calls `gh pr list`; it reads PRs through scripts/ghapi.py (`Rebase.list_prs`). Owner approved discarding it.
