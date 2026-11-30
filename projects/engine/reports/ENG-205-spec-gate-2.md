# ENG-205 spec-gate report 2

ticket-lint (with --graph and --spec against origin/main): no errors, no warnings.

## Checks run
- Scope sites exist at origin/main: `scripts/ticket-lint.py` (header `review-only` paragraph and the message at the `review-only` check), `agents/ticket.md` Write (the "text no test can run" bullet), `agents/spec-gate.md` item 2. A search of agents, commands, pipelines, references, docs, README, templates, and tests found no other statement of the carve-out. The `review-only` tests in `tests/acceptance/test_ticket_lint_spec.py` assert the code and line only.
- No stale-number, open-question, invariant, contract, diagram, size, or On merge problem. Risk `standard` is fine. The rule is not an exception clause, and the ticket edits every statement of it.
- Depends-on ENG-179 and ENG-196 are in_review and ENG-203 is spec_ready. Their edits do not overlap these sentences.

## Notes
- Criterion 1 pins the word "data" in the warning message. That is tolerable as a script-message test. Phrase it as "the message states that data in a source file is runnable and needs a test" so the test rests on the content, not on one word.

## Spec gaps
- Type / Scope - the ticket is a Chore but its Scope changes owner-visible script output (the `review-only` warning message, with a new acceptance test on that message), which agents/ticket.md Write rules out for a Chore - the implementer would follow a Type that does not fit and skip the Bug rules - rewrite as a Bug (Milestone none), since the message misleads ticket writers today, with the cause in Context and the `Docs:` line. If you judge it new behavior instead, it needs an owner decision.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
