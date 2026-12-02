# ENG-213 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-213-mutation-record-one-break-per-claim.md

Summary: Chore, component agents, risk standard, about 20 lines of prose, depends on ENG-212 (same two files' Report sections). The implementer's mutation record gets one claim row per claim a `test` item's name makes, each with its own break. Review treats a missing claim row, or a failing assertion that does not check the claim, as a blocking `test` finding. Four review-checked prose criteria plus the invariants and no-test-change criteria. Open questions: none. Lint (`ticket-lint.py --graph --spec`) printed nothing.

Diagrams: none (single-component).

Overlap: ENG-212 edits the Report back sections of the same two files, so the dependency is set. ENG-210 and ENG-211 share no file.

Notes:
- The issue's "agents/review.md Tests" section does not exist. The ticket targets the contract record check ("Every item of the checked unit") and the "test whose name claims a check" bullet instead.
- `agents/acceptance-test.md` states the same "claimed case" rule for its own record. It is out of scope per the item. A follow-up may be needed so the claim-row format agrees across agents.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-213-mutation-record-one-break-per-claim.md
risk: standard
questions: 0
