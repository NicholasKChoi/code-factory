# ENG-039 spec gate 3

Verdict: READY

Read at origin/main (59930c4, fetched): scripts/drive-loop.sh `fingerprint()`, commands/manage.md (Fresh-session loop, Batch gate Recorded PR head and Stale PR body, Auto-merge), agents/tech-lead.md step 3, CHANGELOG.md, INVARIANTS.md.

Re-spec 2 closes the review-1 findings:
- Type Bug: the regression criterion (1) names the create-only and delete-only cases in `tests/acceptance/test_drive_loop.py`. Both are `changed=no` at the base, since `fingerprint()` does not hash stale-body files, so they fail at the base and pass with the fix.
- The sweep line and criterion 7 make a Batch gate entry with no stale-body file a check point.

Base moved since gate 2 (manage.md and tech-lead.md changed). Nothing quoted in the ticket went stale:
- The `fingerprint()` inputs and the `*-rca.md` glob match.
- The Fresh-session loop sentence still lists three inputs.
- Stale PR body, the Auto-merge bullet "no stale-body file exists for it", and tech-lead step 3 (the save, the `<k>` rule) match the ticket's quotes.
- The recorded-head behavior in Context (Batch gate step 1, `openPRs.<PR>.headSha`) matches main.
- The new prose-only-Bug rule does not apply, because the drive-loop.sh change is runnable code that has a real failing test.
- No tests or docs outside CHANGELOG line 15, tech-lead.md and manage.md mention the stale-body file, and Scope covers all three.

The other checks hold:
- Criteria are observable and none pins a count or a code search.
- Invariants fit: Merging stays gated, Rules agree across agents.
- The diagram is present.
- On merge is `none`.
- There are no open questions.
- Risk `high` is justified, because the change touches the Auto-merge gate.
- Unverified assumptions cover the `headRefOid` and HTML-comment behavior.
- No schema validation is involved, and no other open ticket overlaps.

Notes (non-blocking):
- The repeated failed-retry `needs-you:` line (from gate 2) is still not deduplicated. The open rule makes it harmless.
- The delete-only test must create the file before the loop starts. Setup is the implementer's choice.
- Branch d10ead4 predates the manage.md reword that re-spec 2 asks for. Review should check that reword against criterion 7.
- The acceptance-test gate is still owed for the new drive-loop cases.
