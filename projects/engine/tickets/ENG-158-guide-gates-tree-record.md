# ENG-158: Add tree-record.sh to the GATES row of the guide component table

- **Type**: Docs
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable (all guard files this ticket only reads, none is edited)
- **Unverified assumptions**: none
- **LOC estimate**: 0 (one table cell in docs/guide.md; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md docs item "`docs/guide.md` component table omits `scripts/tree-record.sh`" (discovery docs 2026-11-24, `discovery/docs-2026-11-24-1.md`)

## Context

The component table in `docs/guide.md` lists the scripts each box calls. The `GATES` row names `checkout.sh`, `ticket-lint.py`, `code-repo.sh`, `run.sh` and `serve.sh` but not `scripts/tree-record.sh`, which `agents/implementer.md` and `agents/acceptance-test.md` call to record the work tree before and after a mutation check (`references/common.md`, Tests).

## Scope

One doc: `docs/guide.md`, the component table row `GATES`, column of scripts called.

- Code described: `scripts/tree-record.sh` (header comment: prints the `git status --porcelain` listing of a dir plus a final `hash` line over the tracked diff and untracked file contents; called before and after a mutation check so the two records compare). Callers: `agents/implementer.md` and `agents/acceptance-test.md` (mutation-check record in their reports).
- Claim missing: the `GATES` row does not list `tree-record.sh`. Add it, attributed to the implementer and acceptance-test gates in the same style as the existing `(spec-gate)` attribution, with a short statement of what it does that matches the script header.
- Searched `docs/` and `README.md` for other statements that the gate scripts are a closed list or that name the mutation-check record: none found beyond this row.

**Out of scope:** any code or agent file change; other table rows; the paragraph below the table on `run.sh` and `serve.sh`, unless the implementer finds it claims the row's script list is complete.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The `GATES` row of the `docs/guide.md` component table names `tree-record.sh` and which gates call it, and the statement matches the header contract of `scripts/tree-record.sh`.
- [ ] Every script the row lists still exists under `scripts/` and every script that `agents/spec-gate.md`, `agents/implementer.md`, `agents/review.md`, and `agents/acceptance-test.md` call by name appears in the row.
- [ ] No code or agent file changes in the diff.
- [ ] No INVARIANTS.md regressions

## Open questions

none
