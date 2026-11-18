# ENG-088 spec gate (report 4)

Read at origin/main. Ticket: tickets/ENG-088-simplify-must-run-skill.md (re-spec 1).

## Verdict: NEEDS_SPEC

## Gaps

1. **Risk (understated) and untested hotspot (owner)** - The ticket says `standard`. Re-spec 1 no longer only adds a brief line. It adds a fail, relaunch, stop branch to the Batch gate, which is a core control loop in `commands/manage.md`. It also decides the rebase order across the stack on a relaunch (fork point, then `checkout.sh fetch`, then `rebase --onto`, bottom-up, over a range with earlier trim commits kept). That hits PROJECT.md strongModelTriggers "changes an existing core control loop or state machine" and "the order of operations a result depends on". Per the template that makes Risk `high`.
   At `high`, tech-lead's Review focus would list the manager's SHA verification and the lowest-lacking-member range choice. A wrong decision here pushes code that was never simplified, or leaves upper members off the new tip. The tech-lead would return NEEDS_SPEC because the only guard is a prose-only criterion whose record "review treats" by reading. Scope also puts "a script that parses the report" out of scope, which blocks the usual fix of moving the decision into code with a test.
   Proposed fix (owner): either (a) set Risk `high` and move the decision into a small script, for example `scripts/` taking the report and the member list and printing the members lacking a verified proof line (SHA checked with `git merge-base --is-ancestor`) and the relaunch range, with a unit or acceptance test under `tests/acceptance/` that fails when the range, the SHA verification, or the relaunch-once bound breaks. In that case drop the Out of scope entry about a parsing script. Or (b) the owner states that these decisions stay in prose and Risk stays `standard`, and records why in the ticket. This is the owner's call because it overrides the Out of scope line.

## Checks passed

- Grounded: Batch gate step 2 (manage.md ~1105-1139), the Rules entry that reruns an agent once on a missing report (~1439), the Rules entry on verifying agent claims (~1441), and the Recorded PR head note on `branchTip` (~1206) all exist and match the ticket's quotes. There is no `agents/simplify.md`.
- The open question is gone and Q103 is folded in (one relaunch, then Needs you). The ticket body agrees with that.
- Criteria are behavior-level and fail at the base: the base lets the gate continue to suite when the proof line is missing. No search criteria over code. No stale counts or lists.
- Docs: other statements of the simplify contract are covered by the grep rule (README.md:49, manage.md Gate order row ~583, tech-lead.md:109, pipelines/docs.md:55). CHANGELOG entry is in Scope.
- Invariants: "Rules agree across agents" is named correctly. Dependencies are none, size is about 25 LOC, no diagram needed, On merge `none`, no migration, no input-validation issue. Unverified assumptions cover the live-agent Skill invocation.
- No overlap with other open tickets in TASK-GRAPH.

## Notes

- The SHA check named in the Rules entry is `git cat-file -e <sha>^{commit}`, which proves the object exists in the checkout, not that it is on the member's branch. The ticket says "exists on that member's branch". The implementer should use `merge-base --is-ancestor <sha> <branch>` (or `git branch --contains`). Consider saying "is an ancestor of the member's branch tip".
- `commands.lint` covers scripts and Python only, so it cannot fail on this prose. Harmless.
- The "no change, names the skill" proof is still self-attestation. It is the weakest of the three forms and the ticket accepts that. If option (a) above is taken, the script cannot verify it either, so leave it as is.
