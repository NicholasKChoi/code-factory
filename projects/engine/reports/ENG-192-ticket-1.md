# ENG-192 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-192-tie-mutation-record-to-test-file-state.md

Bug, component engine, standard risk, about 70 lines of business logic, no dependencies, 0 open questions. Cause: `scripts/mutation-items.sh` emits no marker of the test-file state, and `scripts/verdict.py` `rule_implementer` never reads the Mutation checks table.

Scope:
- An `at <sha> <hash>` first line in `mutation-items.sh`. The hash covers the test-file diff against the merge-base plus untracked test files.
- A `verdict.py` rule for the implementer agent only. It rejects a `needs_review` report whose Mutation checks table has a row with an empty, `none`, or `gap` last cell. `n/a` stays allowed.
- Prose edits in `agents/implementer.md` and `agents/review.md`, plus the GATES row in `docs/guide.md`.

Criteria are tests for the script and verdict rule, and review-checked scenarios for the prose. Docs line: `docs/guide.md` GATES row. No diagrams.

Choices I made that the issue left open: the hash line is always printed, so the existing no-item output test needs a new expected value. Review runs the staleness check over the full task base, not the delta base. Production-code staleness is out of scope and the ticket says so.

Lint: ticket-lint with `--spec` printed nothing. I ran no scratch checkout and no mutation criteria. No overlap with open tickets found.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-192-tie-mutation-record-to-test-file-state.md
risk: standard
questions: 0
