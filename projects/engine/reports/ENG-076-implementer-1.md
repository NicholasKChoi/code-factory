# ENG-076 implementer report 1

- Branch eng-076-prose-only-bug-pointer, tip c56bfff45519973ec4444eae17b38e43ac813396
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-076-prose-only-bug-pointer
- Resumed from the interrupted run's uncommitted edits; verified and committed them.

## Files touched
- agents/ticket.md: Bug bullet gets a `high`-risk pointer sentence (prose-only fix moves the decision into code the prose calls).
- templates/ticket.md: Acceptance-criteria comment gets the same pointer.
- agents/review.md: Bug entry under "By ticket Type" gets the pointer.
- agents/implementer.md: prose-only Bug paragraph gets the pointer, with `needs_spec` as the report status.
- CHANGELOG.md: Unreleased entry.

## Tests
- `python3 -m unittest discover -s tests/acceptance`: 337 run, OK. No script touched, no assertion edited. No new tests (prose only).

## Doc claims
- "A `high` risk Bug is still held to spec-gate's "Untested hotspots" item, so a prose-only fix is not enough there": true per agents/spec-gate.md item 16, "Untested hotspots (`high` risk only)".
- ticket.md: "a prose-only fix there moves the decision into code the prose calls": matches the ticket's stated route.
- implementer.md: "report `needs_spec`": my addition. The implementer cannot make a prose-only high-risk Bug pass, so it routes back to spec.

## Other
- Mutation checks, pinned outputs, regression test: n/a (Chore, prose only).
- Codegen, build, lint: none set for this change. Non-high prose-only rule text is unchanged.
- Invariants: none apply. Unverified assumptions added: none.
- Out-of-scope findings: none.

Status: needs_review
