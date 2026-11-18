# ENG-080 spec gate (report 6)

**Verdict: NEEDS_SPEC**

Gaps 1 and 2 of report 4 are closed. Scope now names the Issues bullet, the grep is the bare word "cover", the identifier case exists, and `questionBoard` gates board items. I re-ran the grep at origin/main. The four cover tests Scope lists (manage.md Backlog intake, pipelines/discovery.md step 2, agents/discovery.md opening paragraph and Issues bullet) are the only ones, and the "unrelated" examples are right. One small gap remains.

## Gaps

1. **Correct as written - "open ticket" definition names a status that does not exist (Scope, commands/manage.md bullet).** It says an open ticket is "any row in a project's TASK-GRAPH.md that is not `integrated` or dropped". templates/TASK-GRAPH.md has no `dropped` status. Its side states are `needs_spec`, `rework`, `bounced`, `blocked`, `superseded`, `discarded`. An implementer would guess which of these count as dropped. Proposed fix: write "not `integrated`, `superseded`, or `discarded`", using the template's exact status names.

## Notes

- The identifier case says a ticket matches on the identifier "in its text or its `Source`". The compared text for a ticket is title and Scope. agents/discovery.md's "reads title and Scope" should also say it reads `Source`, or the identifier case cannot fire for tickets there. Have the rule say once that `Source` is read for the identifier case.
- No test under tests/ asserts on intake or discovery cover wording. The "existing tests keep their assertions" criterion is fine.
- Criteria 1-4 are searches over prose wording only, which is allowed.
- Risk `low`, On merge `none`, Unverified assumptions `none` and no migration are correct. LOC 40 is fine.
- No other open ticket touches Backlog intake.
