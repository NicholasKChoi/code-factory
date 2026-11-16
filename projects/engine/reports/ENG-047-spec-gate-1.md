# ENG-047 spec gate 1

Verdict: READY

Checked at origin/main.

- Grounded: `decide_reconcile` (checkout.sh:373), its two `--is-ancestor` calls (380, 383), and `guard_replay` (401, with the rc handling and the "git merge-base failed in $ck" message) match the ticket. The tests `test_failing_merge_base_probe_still_leads_to_the_cherry_check` (533) and `test_failing_guard_reads_exit_1_leaving_the_branch` (899) exist as described. `noisy_git` exits 1 (179). Nothing else calls `--is-ancestor` in scripts, migrations, hooks, or agents except the prose in agents/rebase.md, which is not a caller.
- Criteria are observable and none pins a stale number or list. Risk `standard` is right: `decide_reconcile` is not among the criticalPaths symbols (read_rows, judge_checkout, clear_scratch_path). No open questions, no invariants apply, and the Unverified assumption on `--is-ancestor` statuses is listed.
- No other test depends on exit 1 from an `--is-ancestor` probe. The only other uses are `fail_git` and `noisy_git` calls on other patterns.

## Notes (non-blocking)

- Scope omits the CHANGELOG `## Unreleased` entry that the repo's CLAUDE.md requires for every change. Add it to Scope or the implementer should do it anyway.
- `noisy_git` hardcodes exit 1, so the tests need a way to fail a chosen nth match with a status other than 0 or 1, for example an exit-code parameter on the helper. The second-probe case needs "nth=2 fails, first answers a genuine no". This is an implementation detail, but the ticket could say it.
- The message requirement ("naming the failed merge-base") is loose. Reusing `git merge-base failed in <ck>` keeps the existing guard test's substring working.
