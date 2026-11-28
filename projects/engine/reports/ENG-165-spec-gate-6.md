# ENG-165 spec gate 6

Ticket: tickets/ENG-165-chore-type-mismatch.md (Re-spec 1), base origin/main (e385c63). Read at origin/main; no scratch checkout made.

**Verdict: READY**

`ticket-lint.py` exited 0 with no errors or warnings.

## Item check

1. Grounded scope: ok. `agents/ticket.md` Write (the `Type` and `Milestone` bullet), Re-spec mode step 3, `agents/spec-gate.md` item 13, `pipelines/standalone.md` `## ticket` (the "After a ticket agent returns for a Bug ticket" paragraph), `commands/manage.md` Re-spec route (the Bug sentence) and `scripts/run-pass.py` `ticket_type` all exist at base and match the quoted text. The "branch's sentence" work exists only on the branch; the ticket says so.
2. Criteria: ok. They are scenario criteria over prose, and the ticket says no test pins prompt wording. I found none that does: `run-pass.py` and `pr.sh` read a fixture ticket's Type. No count, line number or quoted function name. The base-prose quote criterion is a report requirement, not a test.
3. Open questions: none.
4. Invariants: ok. The ticket lists "Rules agree across agents" and addresses review-4's failure of it.
5. Contracts: ok. No new names. The Bug/Feature/Milestone pairing matches `ticket-lint.py`.
6. Size: ok (about 30 lines of prose).
7. Diagram: present.
8. Decisions: ok. PROJECT.md has nothing on Type.
9. On merge: `none`, correct.
10. Risk: `standard` is right. No `criticalPaths` entry is touched.
11. Docs: ok. The Scope search covers agents, commands, pipelines, references, docs, README and templates. I found no further stale statement: `agents/review.md` Chore bullet, `templates/ticket.md`, `pipelines/milestone.md` and the `commands/manage.md` Chore budget and review condition all read the ticket file or state the launch Type.
12. Input validation: n/a.
13. Correct as written: ok. The review-4 loop (a `draft` row with no ticket file, and a re-spec with no leave to retype) is closed by routing the new-behavior case through the existing "needing a design" path and the Type read from the ticket file.
14. No throwaway work: ok. ENG-150 rewrites the `standalone.md` "over ~400 lines or needing a design" paragraph and the `spec-gate.md` Report back, and ENG-165 leaves both alone. Its ticket plans a `NEEDS_DESIGN` verdict for the ticket agent with no row, which is compatible with the new-behavior case. ENG-163 touches a different bullet.
15. Unverified assumptions: none, correct for prose.
16. Hotspots: n/a (standard).
17. Rule exceptions: the one exception (a standalone new-behavior re-spec keeps its Type and asks the owner) is listed, with every statement of the Chore and Type rule. My search of `agents/`, `commands/`, `pipelines/`, `references/` and `docs/` found no statement it leaves out.

## Notes (non-blocking)

- Spec-gate's owner gap for a standalone new-behavior Chore goes to the owner as a question (manage.md Re-spec route: "Gaps marked owner go to the user"). The re-spec's Open question offers only choices a re-spec can carry out. The implementer should keep the gap's proposed fix to those same choices (narrow Scope, or retype to Bug), or the owner's answer may name a milestone that the re-spec cannot act on.
- Template Priority wording differs by Type: a Bug's is severity, a Chore's is how soon the owner wants it. A retype to Bug keeps the triage Priority. This is acceptable, but the author may adjust it.
- Reflow the new `agents/ticket.md` lines to about 100 columns (review-4 found about 110 and 150).
