# ENG-129 spec gate 6

**Verdict**: READY

Lint: `ticket-lint.py` against origin/main printed nothing (no errors or warnings). I read the base at origin/main. ENG-124 and ENG-125 show `integrated` in TASK-GRAPH, and their text is already in the base. ENG-129 is judged as stated.

## Gaps

none

## Checked and fine

- Grounded scope: the implementer's Unit tests paragraph ("For each test you write") and its Report back "Mutation checks" item exist. So do acceptance-test's Run paragraph and its Report back item. In review.md, the "judge an implementer-run spec by its run and mutation record" sentence (line 44), "Every pre-existing test the diff edits" (line 88) and the Bar's "a mutation check that a different assertion caught" (line 175) all exist.
- The base already has the ENG-124 alternative naming and the ENG-125 `mutate-<id>` scratch statement. The ticket's "do not restate" instruction holds.
- Gap from gate 4 (which implementer report is the record) is closed by re-spec 2 and mirrored in criterion 3.
- The mutation grep matches the ticket's list. `references/common.md`, `agents/spec-gate.md` and `agents/ticket.md` state the rule or the mutation criterion, not the record shape, so they need no change.
- No other open ticket in TASK-GRAPH touches these paragraphs. ENG-123, ENG-128 and ENG-130 are unrelated, so there is no throwaway work.
- Tests: the criteria assert no prompt wording, and no search criterion targets code. The wording criteria are over prose only. No existing test depends on the change.
- Risk `standard` is right: prose in `agents/` only, with no criticalPaths entry or strongModelTriggers item. Item 16 does not apply.
- The Invariants field names the entries whose Paths match, and the criteria do not contradict them. The lint passes.
- Open questions: none. On merge `none` is correctly formed. Unverified assumptions `none` is right for prose-only work. Diagrams are not required. The tasks stay under the size limit at about 25 LOC.
- Rule exceptions (item 17): the acceptance-test carve-out in review is a statement of scope for a new check, not an exception to an existing rule. The ticket edits all three statements of the unit.

## Notes

- Review has to judge "code the break was run against changed after it was recorded". It can use the commit SHA in each implementer report and `git log` on the named file. This is feasible. The implementer can make it easier by recording the tip SHA with each break.
- Criterion 1's "describes an 'unchecked' entry" is a prose-wording check. Do not turn it into a test (CLAUDE.md).
