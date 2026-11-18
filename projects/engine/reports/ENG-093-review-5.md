# ENG-093 review 5

Verdict: APPROVE (tip 268db73d4936bcf1c23d670278992a1a5b15c96d, base main)

Diff: `commands/manage.md` (one 4-line paragraph after the Exit list in Batch gate step 2) and one CHANGELOG bullet under `## Unreleased`. No script or test changes.

## Blocking findings
None.

## Acceptance criteria
- Chore, no script or test changes: pass. The diff touches only the two prose files, and no assertion changed.
- manage.md states that a stopped batch runs no proof check and that stop wins over `relaunch`: pass (lines 1157-1160).
  - It names both stop causes: a failed `git rebase --onto` and a failed `checkout.sh fetch`, in the first run or the relaunch. This matches lines 1131-1135 and 1167-1168.
  - Tips are recorded, tasks stay `tested`, nothing is pushed, and the cause goes under Needs you. All of this matches the existing stop wording and the "Record the new tips" line.
  - The Exit 3 and Exit 4 lines and the "stops the batch as above" relaunch wording are unchanged and do not contradict it. The paragraph only scopes them to batches that were not already stopped.
- CHANGELOG bullet present: pass. It matches the style of the neighbouring bullets.
- No INVARIANTS.md regressions: pass.
  - "Rules agree across agents" holds. A grep of agents, commands, pipelines and references found no other statement about the proof check that conflicts. The only other hits are allowlist mentions in upgrade.md and init.md.

## Invariants touched
"Rules agree across agents" holds.

## Linter
`bash -n` on scripts and migrations passed. No script changed.

## Bot
`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes
- Line 1145 still says "after each simplify run" without the exception. The new paragraph two screens down supplies it, so this is acceptable.

## Coverage
Reviewed `commands/manage.md` lines 1110-1180 and the CHANGELOG diff. No UI. I did not read the implementer's report because a Chore needs no mutation or regression record.
