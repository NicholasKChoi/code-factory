# ENG-167 spec gate 6

Verdict: READY

Lint: no errors. One warning (Open questions is not none). The open question is a follow-up about milestone PRs that are never rebased. It does not decide main-path behavior, and Out of scope says what happens meanwhile.

I read code at `origin/main`. ENG-166 is not integrated, and it touches only `agents/rebase.md` and the `docs/guide.md` PR row, so neither affects what I checked.

## Gate 4 gaps, now closed

1. Hotspot, order of operations. The script now decides the start for `update-push` and `fixed` too. It checks every listed entry's recorded `headSha` against its tip (exit 3), and criterion 3 fails a first-entry-only check. A start formed before Rebases recorded the heads therefore cannot pass. This is the failure the ticket exists to prevent, and a test covers it.
2. Denied call for callers that never needed it. Only callers whose start the script decides make the call. Auto-merge and base-behind make none. The CHANGELOG and `upgrade.md` cost wording now say what is denied until `allow.sh` is re-run.
3. Read order. Skips are decided from the arguments and `babysit` before the graph or checkpoint is read, and criterion 5 has rows for a missing graph row and a missing graph file.

The notes from gate 4 are also settled: `--in-flight` is defined, passing children stops at the first one not rebased, and a user-requested rebase is `direct`.

## Checks

- Items 1, 5, 13: `rebase.sh` header shape, `graph.sh list`, the `babysit` field in `templates/REPO.md`, and `tests/acceptance/{fixture,test_lock,test_rebase,test_allow_coverage}.py` exist. The quoted Batch gate step 4 text, the Rebases callers, the Mode `babysit` FIXED and ESCALATE bullets, and the Auto-merge exit 0 "wait on the next PR's checks" (manage.md ~1520) match the base.
- Item 2: `test_allow_coverage.py` collects only calls written as `bash "${CLAUDE_PLUGIN_ROOT}/scripts/..."` in prompt dirs. It fails until `allow.sh` has the rule, as the ticket says. No other test pins the base-group rule list. No criterion pins a stale count.
- Item 4: the three named invariants match the `Paths:` globs. No other invariant matches. LESSONS.md has no entries.
- Item 11: a search for statements of when babysitting starts, outside `manage.md`, finds `scripts/pass-context.sh` lines 12 to 14, `commands/init.md:178`, `commands/upgrade.md` lines 38, 47, 62, and the `docs/guide.md:150` PR row. All are in Scope or checked there. `agents/`, `pipelines/`, `references/`, and `README.md` hold none.
- Item 14: no open ticket removes or replaces what this edits. ENG-153 and ENG-155 (run-pass driver) handle only new non-stacked batches, and their `ci` step is not the Rebases path.
- Item 16: the two ordering hotspots (a start before Rebases, a stale head) are tested in the script. The remaining prose-only decisions have bounded damage:
  - A call with no child recorded gives a usage error and an `issue:` line.
  - A child that was not rebased has no new tip to pass.
- Item 17: the `fixed` row's "whatever `babysit` is" is an exception to "babysit false means no automatic start". Mode `babysit` already restarts after a babysitter verdict under `babysit` false, and the ticket's edits to the Mode `babysit` intro cover that statement. I found no other statement of the rule.

## Notes (non-blocking)

- Head equality: say the comparison is exact string equality (the manager passes the very value it recorded). The usage check allows 7 to 40 hex digits, so a test could otherwise mix an abbreviated tip with a full recorded head. Implementer choice is safe with exact equality.
- Both skip rules can apply to `direct` (`babysit` false plus `--in-flight`). The listed order puts `babysit` first, so name `babysit off` as the reason.
- A denied or failed `rebase.sh` call: `update-push` and `fixed` "always call", so the script is then called with only the pushed or FIXED PR. That is right, since that PR still needs its walk. State it in the prose so the implementer does not skip the step on a denied Rebases call.
- In a non-fast-forward stop, a pushed new branch has no PR. The `update-push` walk list must leave it out, since exit 1 covers a listed branch with no PR.
- ENG-155 also edits `commands/manage.md` (driver handoff, Mode `drive`). The Mode `drive` intro sentence ENG-167 edits may conflict on rebase. Add a `relatesTo` in the graph if the manager wants the order recorded.
