# ENG-081 spec gate (report 2)

**Verdict: READY**

Checked against origin/main (fetched). No dependencies.

## Checks
- Grounded scope: the quoted paragraphs exist. `agents/implementer.md` line 69 ("For each test you write, break the production code it covers") and its Report back line 131 ("Mutation checks: per test"). `agents/acceptance-test.md` line 68 and its Report back line 84 ("per passing test"). The undo steps (`git checkout -- <file>`, `git diff --exit-code`) are in acceptance-test.md as the ticket says. review.md line 173 holds the "mutation check that a different assertion caught" rule that stays.
- Other statements of the unit: a grep of agents, references, commands and pipelines finds none in tech-lead.md or spec-gate.md. spec-gate.md:86 and ticket.md:170 are about mutation criteria in tickets, not the implementer's unit. The ticket's "where present" covers this, so no change is needed there.
- Testable criteria: all are doc-wording checks, which are allowed as search criteria. There are no code-search criteria and no pinned counts. No test, script or doc outside the three prompt files depends on the wording (grep of tests, commands, pipelines and README is empty).
- Invariants: "Rules agree across agents" is the only one touched, and criterion 4 covers it. Open questions: none. On merge: `none` is correctly formed. Risk: standard is right, since there is no critical-path symbol or code. Unverified assumptions: none is right. Input validation: not applicable. Throwaway work: no overlap.
- CHANGELOG: `## Unreleased` exists. No REPO.md or state format change, so no migration.

## Notes (non-blocking)
- The Invariants field says the mutation rule is "stated in implementer, acceptance-test, and common.md Tests". common.md Tests does not state it today. Scope correctly says to add it there, so only the field wording is loose.
- Review's "Always blocking" text keeps its rule that a mutation check another assertion caught does not downgrade a finding. After the change, the implementer wording will say each assertion is checked separately. The two still agree; no review edit is needed beyond what Scope allows.
