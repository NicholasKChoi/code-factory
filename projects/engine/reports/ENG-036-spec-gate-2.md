# ENG-036 spec gate 2

Verdict: NEEDS_SPEC (two gaps in the respec 2 manager prose; checkout.sh Scope, diagram, script criteria stay ready)

Read at origin/main (fetched): scripts/checkout.sh, commands/manage.md Batch gate, agents/tech-lead.md, agents/review.md Delta mode, tests/acceptance/test_checkout.py, LESSONS, INVARIANTS, TASK-GRAPH.

## Gaps

1. Scope, Step 1 review re-run (range-diff forks) - correct as written (check 13). The ticket runs range-diff "after the sync" with each fork "the merge-base of that tip with the same ref" (`origin/<dependency branch>` or `origin/<baseBranch>`). `checkout.sh task` fetches origin (`fetch_origin` in the reuse path), so after the sync that ref is already the moved one. In the case this ticket exists for (rebase agent rewrote the lower branch or base), the old fork is then `merge-base(pre-sync tip, new origin ref)`, which sits before the lower task's old commits. The old range then holds the lower task's old-base commits and the new range does not, so they show as `<`, and the ticket counts `<` as changed. A rewrite always triggers a delta review, and the check cannot tell own commits from a moved base. An implementer would either follow it and review every time, or invent a fix. Fix: record the old fork before the call, with the pre-sync tip (`git -C <task checkout> merge-base <branch> origin/<ref>` before `checkout.sh task`, so the ref is the pre-fetch one); the new fork is computed after the sync. Say that in Step 1 sync and in Step 4 ("against the step 4 pre-call tip" needs the same pre-call fork).

2. Scope, Step 1 review re-run (pre-sync tip as approved tip) - unverified, will fail as written. Delta mode runs `git diff <approved-tip>..HEAD` in review's scratch checkout (`review-<branch>`, which lists only the branch and its dependency). After a replay the pre-sync tip is no longer reachable from the branch, so it does not exist in the scratch clone and the diff fails. Even when reachable, a rewritten base puts the base's own changes in that diff. An implementer would guess how to make the tip resolvable. Fix: state the mechanism, for example the manager pins the pre-sync tip as a temporary branch in the task checkout before the sync and lists it as an extra task branch in the review scratch (manage.md Checkouts table, review row), and removes it after; or state that delta mode here reviews the range-diff output instead of `approved..HEAD`. Name which, and update review.md Delta mode and the Checkouts table in the same Scope (Rules agree).

## Verified OK

- Grounded: `decide_reconcile`, `reconcile`, header lines (task description; exit 4 "diverged with local-only commits") match base. `die 4` is at the ahead>0 branch. Tests at test_checkout.py 728/736 (exit 4 asserts at 732 and 742) exist; the existing-tests rule covers them. No test pins manage.md, tech-lead.md, or review.md text.
- Re-spec 1 gaps resolved: the base has no update-task sync (manage.md only at line 455 and the simplify note at 801, tech-lead.md line 107 and `description:`); Scope now says step 1 adds it, drops "remove from step 4", orders bottom-up, defines skip after sync, dependents leaving the batch, the step 2 exit carve-out, the step 4 move test with a once-only suite bound, and lists manage.md Checkouts and the tech-lead `description:`. `references/common.md` exit 4 line stays true, as stated.
- Criteria hold in the end state; the doc-wording search criterion is allowed; no pinned counts or quoted function names.
- Invariants: "Rules agree across agents" named and covered. Risk high correct. Open questions none. Depends on none; Milestone none, no design decision pending. Diagrams present for both state changes. On merge `none`. Input validation and migration N/A. No overlapping open ticket in TASK-GRAPH. Unverified assumptions `none` fine (real git in tests; the manage.md prose is not faked).

## Notes

- A sync that fast-forwards a `tested` open-PR task (origin moved by a babysitter fix, no local commits) shows `>` entries in the range-diff and would trigger a delta review of a commit the babysitter already shipped. State that a task whose post-sync tip equals its recorded head is skipped before the review check, or that the review check applies only to update tasks.
- The replay's `git rebase` needs a committer identity in the task checkout; the implementer should confirm tests set one.
