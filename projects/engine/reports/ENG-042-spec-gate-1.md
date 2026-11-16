# ENG-042 spec gate 1

Verdict: READY

Read at origin/main (after `git fetch origin`): CHANGELOG.md, .gitattributes, commands/manage.md Backlog intake, the tests that read Unreleased, TASK-GRAPH.md.

## Checks
- Grounded scope: CHANGELOG.md has `## Unreleased` (line 3) with the two intake bullets (lines 60-67) and the two `.gitattributes` bullets (lines 77-78). The `commands/manage.md` intake-paragraph bullet exists (line 19) and is correctly marked as a separate change.
- Facts to keep match manage.md: intake runs once in a lock-holding pass (`run` after reconcile, `discover` at step 4, `next`-picked and drive terminal picks right after the lock). It covers every untagged item. A named `milestone <id>` does intake only when it starts a milestone, at stage 0. Run-log gating and the `triage: found <n> untagged, tagged <t>, filed <f>, asked <a>, left <l>` line plus one line per item are all in manage.md. The later bullet is the more accurate one, which the ticket anticipates.
- Existing tests: `test_checkout.py` (lines 1839, 1900) and `test_task_clones_migration.py` (line 668) read Unreleased only for the scratch/clean, checkout.sh, and migration 005 bullets. Neither duplicate pair is touched, so they stay passing. The ticket states the rule (leave them passing, no assertion edits), not a closed list.
- Criteria are testable: one bullet per change, facts preserved, `git diff` confined to the pair, acceptance suite green.
- No open questions, no invariants, no contracts, no dependencies, no diagram trigger. LOC 0, `On merge: none`, Risk low.
- No overlap with other open tickets (ENG-041, ENG-043 to ENG-047 do not touch these bullets).

## Notes (non-blocking)
- Duplicate-looking pairs outside scope, which the ticket says to report instead of fixing: the two `gh api -X PATCH` / `gh pr edit` bullets near CHANGELOG.md lines 79-80 and the `gh pr view ... --jq .body` variant (differ only by `--jq .body`). Consider a follow-up backlog item.
- Context sentence "two bullets for the same change twice over" is awkward; harmless.
