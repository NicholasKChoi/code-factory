# ENG-205 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-205-review-only-data-is-runnable.md

Summary: Chore, component scripts, standard risk, about 10 lines of wording, no business logic. It adds one sentence to the `review-only` header paragraph and warning message in `scripts/ticket-lint.py`, and the same sentence to `agents/ticket.md` Write and `agents/spec-gate.md` item 2. The sentence says data held in a source file (a list, a table, a set) is runnable and proven by a test. It also says a completeness claim fixes set size and boundary cases in Scope. I added spec-gate beyond the two files the issue names, because INVARIANTS "Rules agree across agents" and spec-gate item 2 states the same carve-out. Existing `review-only` tests assert only the code and line, so they keep their assertions. Type stays Chore: lint output goes to ticket authors, not the owner, and the set of triggering criteria is unchanged.

Depends on: ENG-203 (open, edits `scripts/ticket-lint.py`) and ENG-179 (in_review, edits `agents/ticket.md` Write and Lint).

Lint: no errors. Sibling-overlap warnings left standing:
- ENG-196 names `agents/ticket.md` and `agents/spec-gate.md` only as "stay unchanged, out of scope", so it does not edit them and can run in parallel.
- The many directory and `README.md` warnings come from other tickets' directory tokens, which is the bug ENG-203 fixes. ENG-205 itself names no directory in backticks.

Diagrams: none (one-line statement). Open questions: none. Scratch checkouts: none.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-205-review-only-data-is-runnable.md
risk: standard
questions: 0
