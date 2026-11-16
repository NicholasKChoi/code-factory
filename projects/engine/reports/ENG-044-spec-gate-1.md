# ENG-044 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main (4e8a59d): commands/manage.md Batch gate, scripts/checkout.sh (decide_reconcile, guard_replay, replay), tests/acceptance/test_checkout.py (RepeatTest, SimplifyRebaseUpTest). The ticket's named files, helpers and the checkout.sh functions all exist; the existing replay and squash-stop tests are as described. No scratch checkout was made; I judged from file reads only.

## Gaps

1. Context / Scope (premise) - the differing-patch-id case is already stopped by the step 1 own-commit check, which the ticket never mentions - an implementer would build a test and a step 2 check for a case the factory cannot reach.
   Step 1 (manage.md, own-commit list and check) records each task's own-commit patch-ids before `checkout.sh task` and compares them after, and an unequal list is a human-stop. In the scenario, the lower copy R goes to R' on the lower replay and R'' on the upper replay. If R' or R'' has a patch-id different from R, step 1 stops that task. If neither differs, R' and R'' both equal R, so `rebase --onto` drops the copy. A copy whose patch-id differs from the lower's commit after both syncs passed the own-commit check is therefore not reachable through step 1 and step 2 together. The test (a subprocess run of checkout.sh) never runs that prose check, so the "differs" sub-case would exercise a state the manager never gets to.
   Fix: have the ticket say what it means. Either (a) narrow it to the identical-copy test plus a note that the differing case is stopped by step 1, and drop or reword the step 2 check; or (b) keep the step 2 check as a defense, say so, and say it is reachable only when step 1's check was skipped (tip equals the pre-sync tip or the PR's recorded head).

2. Scope, manage.md bullet and AC 3 - "the upper branch holds only its own commits above the lower branch" has no operational definition - the implementer must invent how simplify tells a duplicate from an own commit.
   The obvious check, comparing patch-ids of commits above the lower branch with the lower's own commits, cannot catch the one case the check exists for (a copy whose patch-id differs). Subject comparison or range-diff would be guesses.
   Fix: name the observable rule. For example, "the list of commits in `<lower>..<upper>` after the rebase equals the upper's step 1 post-sync own-commit list minus the commits dropped as copies of lower commits" (state which source of truth), or the check is by count against a recorded value. Say what the simplify agent does if the rebase itself conflicts (step 2 currently has no stop for that; a differing copy most likely conflicts rather than silently duplicating).

3. AC 2 and the Scope's last sentence of bullet 1 - the expected outcome of the second case is left to what git happens to do - the criterion passes whatever happens ("fails the test or is pinned as the observed outcome"), so it is not testable.
   Fix: decide it from git's documented behavior and write it: "git keeps the differing copy (or stops on a conflict); the test asserts `<lower>..<upper>` lists the copy plus the upper's own commit, or that the rebase exits non-zero with the branch unchanged", and have the implementer run the experiment once to choose which. Do not leave the pin to the implementer's report.

4. Scope, test bullet - the setup for "the upper checkout also holds the lower rework commit" is not stated - it needs a known construction (upper created from the lower via `checkout.sh task <upper> <lower>`, rework committed in the lower checkout, then the lower branch fetched or rebased into the upper checkout without pushing, so the commit is local-only in both and above each checkout's previous origin tip, which `guard_replay` requires). Without it a guard stop (exit 4) is the likely accidental outcome.
   Fix: add one sentence giving that construction and that the test first asserts both syncs exit `updated` (not 4) and that the copy is in the upper's `git cherry` `+` list.

## Notes

- Check 9 (On merge `none`), 10 (Risk standard matches TASK-GRAPH; no criticalPaths/strongModelTriggers hit, prose plus test only), 12, 15 (assumption listed) are fine. Invariants field correct; "Rules agree across agents" is covered by the grep scope item.
- AC 4 should name the places to check: manage.md step 4 re-check text and agents/rebase.md (`rebase --onto`) are the only other `--onto` statements found; neither contradicts.
- BACKLOG line for this item exists in the state branch (`code-factory-state:BACKLOG.md`), matching Source.
