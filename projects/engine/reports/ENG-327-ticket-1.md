# ENG-327 ticket (new)

Ticket: `/home/user/code-factory/.claude/code-factory/projects/engine/tickets/ENG-327-inline-hubfiles-list.md`

**Read a one-line `[a, b]` list in REPO.md `hubFiles` and `criticalPaths`.** Bug, component `scripts`, priority high, risk standard (invariant "Merging stays gated" matches `scripts/**`), about 10 lines, depends on nothing. Criteria: the one-line `hubFiles` form in `ticket-deps.py`; the one-line `criticalPaths` form in `ticket-lint.py`; a block list whose key-line comment holds brackets; no invariant regressions. No diagrams. No open questions. No overlap with other tickets (`ticket-lint.py --graph --spec` at origin/main 0199545 exits 0 with no output).

## Findings from exploring

- The cause is `read_critical_paths` in `scripts/ticket-lint.py`, as the issue says.
- Two cases beyond the issue, both from the same function and in the ticket's Scope: a one-line `criticalPaths` list makes the lint skip its `critical-path` rule, and a key-line comment containing `[]` makes a block list read as empty. Both follow from reading the code; I did not run a reproduction of either.
- The engine stream's `REPO.md` now writes `hubFiles` in block form, and the function reads it correctly there. The issue's "returns []" on that file is no longer reproducible.
- Out of scope, possible follow-up: multi-line flow lists and flow mappings stay silently unread, although the PROJECT.md Decision of 2026-11-23 says hand readers reject forms they do not know (`scripts/ticket-lint.py` `read_critical_paths`).

## Proposed docs item

- Title: `Document hubFiles and criticalPaths in the guide`
- Code to describe: `scripts/ticket-deps.py` `main` (skips `hubFiles` paths on both sides); `scripts/ticket-lint.py` `read_critical_paths` and `spec_checks` (`critical-path`).
- Claim the doc must add: `docs/guide.md` mentions neither field. It should say that `REPO.md` `hubFiles` names files that add no ticket dependency when shared, that `criticalPaths` names code whose change makes a ticket high risk, and which list forms each accepts.

## Verdict
verdict: WRITTEN
ticket: /home/user/code-factory/.claude/code-factory/projects/engine/tickets/ENG-327-inline-hubfiles-list.md
risk: standard
questions: 0
