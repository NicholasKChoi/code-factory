# ENG-129 ticket author (report 3): re-spec 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-129-mutation-record-keyed-by-break.md

## Summary

ENG-129, "The mutation record is keyed by break, and review checks every added test against it". It is a Chore, component agents, Milestone none, Risk standard, about 25 lines of prose. It depends on ENG-125 (which depends on ENG-124). The ticket now defines one checked unit, worded the same in all three agents: each test added, and each row, claimed case, or assertion added or changed. Under it:
- The implementer and acceptance-test mutation paragraphs and their Report back records are keyed by break, and every item of the unit is matched to a break that failed it.
- An unmatched item is rewritten or deleted before the report, so the record has no unmatched entries.
- Review checks the unit for implementer-written tests against the implementer's record and files a blocking `test` finding for each gap.
- Acceptance-test's record stays its own check.

There are six criteria. Three are tagged `(respec 1)`: implementer and acceptance-test record shape, the same unit in all three agents, and the review check. The other three are unchanged: no stale statements, tests pass with assertions unchanged, and invariants.

## Gaps folded in (spec-gate-2)

1. **Self-contradiction.** The ticket said unchecked items were both listed and absent. The "listed as unchecked" clause is gone. An unmatched item is now rewritten or deleted, so the record lists none. A criterion forbids an "unchecked" entry.
2. **Unit wider than the existing rule.** The ticket now uses a single checked unit: tests added, and rows, cases, or assertions added or changed. A pre-existing test's untouched items are outside it. The implementer's Unit tests mutation paragraph ("For each test you write") now states this unit as well, so the rule and the record agree. This is a deliberate scope addition.
3. **Which record review reads.** Review runs before acceptance-test (manage.md status table; docs/guide.md flow), so on a first review every test in the diff is the implementer's. On a later review, review excludes the tests that an earlier `$PROJECT_DIR/reports/<id>-acceptance-test-<n>.md` names as acceptance-test's own. In delta mode the check covers only what the delta adds or changes. Review does not check acceptance-test's record (added to Out of scope).

Also from the gate's notes: Scope now has review reread its two other mentions of the record (the "judge an implementer-run spec by its run and mutation record" sentence and the Bar's "a mutation check that a different assertion caught" item).

## Other

- Diagrams: none ("no diagram required" line).
- Open questions: none.
- Overlap: ENG-124 and ENG-125 edit the same paragraphs and items in place. ENG-129 is stacked on ENG-125 and reads their end state from their Scope. No throwaway work.
- Spec checklist items 1-15: skipped, because the ticket is `standard` and spec-gate runs on it.
- ticket-lint (`--graph`, `--spec`, origin/main): rc=0, no errors, no warnings.
- No scratch checkout was used.
