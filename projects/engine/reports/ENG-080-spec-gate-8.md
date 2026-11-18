# ENG-080 spec gate (report 8)

**Verdict: READY**

Read at origin/main after `git fetch`.

## Gaps

none

## Checks of the re-spec 3 changes

- Open ticket is now "not `integrated`, `superseded`, or `discarded`". templates/TASK-GRAPH.md lists `integrated` and the side states `needs_spec`, `rework`, `bounced`, `blocked`, `superseded`, `discarded`, so the names are right.
- agents/discovery.md Scope now says the agent reads each ticket's `Source`, so the identifier case can fire for tickets there.
- I re-ran the grep for cover, covers, covered and covering. The four cover tests are commands/manage.md Backlog intake (line 217), pipelines/discovery.md step 2 (line 38), and agents/discovery.md's opening paragraph (line 15) and Issues bullet (lines 63 and 67). The other hits are unrelated uses and match the ticket's examples.
- No test under tests/ asserts on intake or discovery cover wording.
- Risk `low`, On merge `none`, Unverified assumptions `none`, no migration and LOC 40 are all consistent.
- Criteria 1-4 are searches over prose only, which is allowed.

## Notes

- The Issues bullet says an issue is skipped only by the identifier case. The general rule would also let an issue match by file and symbol if its body names them. Scope settles this in favour of the identifier case. The implementer should write that restriction explicitly in the Issues bullet.
- The first sentence of Backlog intake ("work no ticket covers") is a description, not a test. Rewording it is optional.
