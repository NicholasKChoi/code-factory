# ENG-036 spec gate 1

Verdict: NEEDS_SPEC (manage.md prose scope from re-spec 1; checkout.sh Scope, diagram, and script criteria are ready)

Read at origin/main (fetched). Checked: scripts/checkout.sh (decide_reconcile, reconcile, reconcile_existing, usage header), tests/acceptance/test_checkout.py, commands/manage.md Batch gate, agents/tech-lead.md step 3, agents/review.md delta mode, LESSONS, INVARIANTS.

## Gaps

1. Scope, manage.md step 4 - "Remove the sync from step 4 (Tech-lead)" names text that does not exist. At origin/main, step 4 contains no `checkout.sh task` run and manage.md has no update-task sync anywhere (the only mentions are line 455 and the simplify rerun note at line 801). The only claim of a sync is tech-lead.md line 107. An implementer would hunt for text to delete or invent a "before" state. Fix: say the Batch gate has no update-task sync today; step 1 adds it, and tech-lead.md line 107's claim is rewritten. Drop "Remove the sync from step 4". Step 4's new "run the sync again" check is then the only step 4 change.

2. Scope, step 1 sync - classification and result are undefined. Step 1 decides update vs skipped by comparing the local tip to the PR's recorded head, and the new sync changes the tip after that. Cases left open:
   - The sync drops every local commit as patch-equivalent and resets to origin, so the tip equals the recorded head. Is the task now skipped (set `in_review`, no push), or pushed as an update (a no-op push plus a body rewrite)?
   - Order across a stack of update tasks (bottom-up is implied by simplify but not stated).
   - What happens to tasks above a task whose sync stopped with exit 4. Step 2 says a non-zero `checkout.sh` exit stops the batch, while this scope says it stops that task only. An upper update task depends on it.
   Proposed fix: run the sync bottom-up. A synced task whose tip now equals its recorded head is skipped by the existing skip rule. A task that stops leaves the batch, and so does every batch member that depends on it; each stays `tested` with the exit 4 message under Needs you (on the board when `questionBoard` is true).

3. Scope, Review re-run - underspecified. "Re-run review in delta mode only when `git range-diff` ... shows a changed commit" leaves these open:
   - The "own commits" range for a stacked task. After the lower task replays, its base moved too. Proposed: the range from the merge-base with the dependency branch (or baseBranch) to the old tip, versus the range from the new base to the new tip.
   - Whether a `<` entry (an old commit dropped as patch-equivalent) counts as changed. Proposed: it counts, per "any entry other than `=`", and say so.
   - Where the re-run sits: the task is `tested`, and no status or ordering for a review launched inside the Batch gate is given. Proposed: it runs before simplify, in delta mode from the tip review last approved (as manage.md Rework step 3 passes the tip), using review's existing delta mode; a verdict other than PASS takes the normal bounce route (Rework) and the task leaves the batch.
   Also record that range-diff is run in the task checkout, and from which two tips.

4. Criteria, step 4 - "moved since the step 1 sync (checked by running the sync again)" is ambiguous. Simplify adds local-only commits to each branch after step 1, so a second `checkout.sh task` is by construction a replay whenever origin moved, and a non-move prints `reused`. State the test as the printed output: any `updated` line (or a tip different from the one the suite ran on) triggers one suite re-run on the new top-of-stack SHA. State what a second exit 4 does (same stop as gap 2) and that the suite re-run is bounded to once, with a further move under that rerun being handled the same way or as a human-stop (pick one).

5. Docs (Scope) - the grep list omits `commands/manage.md` line 455 (describes who runs `checkout.sh task`, which now includes the manager's step 1) and the `description:` frontmatter of `agents/tech-lead.md` (line 3, "plain push"). Add both to the named statements to fix. `references/common.md` line 87 (exit 4 "would lose work") stays true; say so to avoid needless edits.

## Verified OK

- Grounded scope: `decide_reconcile`, `reconcile`, `reconcile_existing`, and the header text ("fast-forward, or reset when `git cherry` finds no local-only commits", and the exit 4 line) match the base. `die 4` is at the ahead>0 branch. The two named tests exist (test_checkout.py lines 728 and 736). Test 736 (new patches on a rewritten remote) may now replay cleanly to exit 0; the existing-tests rule covers it. The failing-probe tests (cherry, status, diff, ls-files) keep their assertions.
- Criteria 1-6 hold in the end state; the doc-wording search criterion is allowed. No pinned counts or quoted function names.
- Invariants: "Rules agree across agents" is named and covered by the tech-lead.md plus manage.md statement. Risk high is correct (order of operations, and the checkout.sh destructive step).
- Open questions none; Q50 folded in. Depends on none; Milestone none with no design decision pending. Diagram present. On merge none. Unverified assumptions none is fine (real git in tests).
- Input validation, state migration: N/A. No overlap with another open ticket found by this check.

## Notes

- Consider stating the new exit 4 message for a conflict as "names the branch and the conflict" (already in Scope) and nothing more; no exact text should be pinned.
- Tech-lead's own step 3 text should keep "never retried with force" intact.
