# ENG-063 spec-gate 1

**Verdict: READY**

Checked against origin/main (commands/manage.md Batch gate steps 1, 2, 4; agents/tech-lead.md step 3; README; docs/guide.md; tests/acceptance).

## Findings

- Grounded: the sentence ticket Scope bullet 1 says to fix exists at origin/main ("When the lower branch's tip moved, that rebase rewrites the upper branch's commits while `origin/<upper>` stays put, so for an update task step 4's re-check of it stops on the replay guard (exit 4)"). The step 4 parenthetical ("a branch simplify rewrote in step 2 ... an expected guard stop") exists. tech-lead.md step 3 "a plain push suffices only because ..." exists.
- Logic holds: any branch that sits below a skipped branch also has an update above it (through other members), so it is skipped too. A trimmed branch therefore never has a skipped branch above it, and no rebase touches an update task. An update task's own trim is a commit on its tip, so it stays fast-forward.
- Tests: the only simplify-related tests are tests/acceptance/test_checkout.py SimplifyRebase* cases. They exercise `checkout.sh`, which is out of scope, so they are unaffected.
- Open questions: none. Invariants named match (Rules agree across agents; Merging stays gated). Risk high is right (Batch gate control loop). On merge `none` and Unverified assumptions `none` are fine: prose only, no external service.
- No overlap with other open tickets (ENG-060 discarded).

## Notes (non-blocking)

- Scope bullet 4 greps `commands/ agents/ pipelines/ references/ README`. Add `docs/` too. `docs/guide.md` lines 106, 164, 181 mention simplify, and README line 49 says "simplify trims each batch". README and guide are likely still true as general statements, but the implementer should check them.
- The acceptance criterion about "no statement in ... says simplify rewrites an update task's branch" is a doc and prose wording search, which is allowed here.
- Criteria 1 and 2 ask the implementer's report to quote the base and changed prose and record a trace. That is review evidence, not a testable end-state, but it is fine for a prose-only ticket.
