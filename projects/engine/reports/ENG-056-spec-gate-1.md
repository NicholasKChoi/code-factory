# ENG-056 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main: commands/manage.md (Auto-merge, Batch gate step 5, Recorded PR head, babysit, open-PR pass), scripts/checks-evidence.sh, INVARIANTS.md.

## Gaps

1. Scope / Criteria 2 - no pin is defined when `requireChecks` is false. The open-PR pass does not call `checks-evidence.sh` then (manage.md line 795), so "the head checks-evidence.sh printed" does not exist. Batch gate step 5 and babysit GREEN may also run with it false. An implementer would guess (fresh read, which defeats the pin, or no pin). Fix: state that with `requireChecks` false the pin is the recorded `openPRs.<PR>.headSha` (filled per Recorded PR head when absent, read before the qualifying conditions are judged), and the open-PR pass still pins it.

2. Scope - how the manager gets the printed head is unstated. `checks-evidence.sh` prints a prose line (`#<pr>: qualified at <sha> (...)`), and the script is out of scope. Fix: say the pin is the 7-to-64-char hex SHA after "qualified at" on the script's one output line, and that the pass must take it from that same call's output.

3. Scope - "a merge that GitHub refuses because the head moved" has no stated detection rule, and "other merge failures keep their current handling" points at nothing: Auto-merge has no handling for a failed merge today beyond permission denial. An implementer would guess how to tell a head-mismatch refusal from other failures (the error text is unverified). Fix: any non-zero `gh pr merge` exit that is not the permission denial is handled the same way: do not retry or add `--admin`, and log it as not auto-merged with the stderr first line and, if a diagnostic `gh pr view --json headRefOid` after the failure differs from the pin, the words "head moved from <pin> to <new>". That diagnostic read is never used as a pin.

4. Scope vs Criteria 4 - contradiction on PR state. Auto-merge runs `gh pr ready <n>` before the merge, so a refused PR is no longer draft, yet the prose says "PR stays as it is" and "A PR that does not qualify stays draft". Fix: either order the head-pin check so ready is only run when the merge will be attempted and say a refused PR stays ready, or say explicitly that the refused PR stays ready (not re-drafted). Also state whether the babysit caller logs anything for the refusal, since it has no Needs you line today.

5. Scope - Batch gate step 5 with ci-wait: `ci-wait.sh` judges the head current at its run, not the recorded head, so the "head the evidence judged" for step 5 and babysit GREEN is the recorded head only by assumption. State that the recorded head is the pin even if ci-wait judged a newer one, and that a mismatch then fails closed (refusal). This is the intended conservative behavior but is currently implied only.

## Notes

- Source cites a BACKLOG.md entry "gh pr merge without --match-head-commit"; no such entry is found in `$FACTORY_DIR/BACKLOG.md` now. Fine if the manager already removed it, otherwise it is a stale pointer.
- Risk high is consistent (Auto-merge, merge gate).
- Criterion 1 quoting base prose with a base SHA is fine; the grep over `commands/ agents/ pipelines/ references/ README` only hits manage.md, init.md and allow.sh text today (allow.sh and init.md need no change), so the docs step is effectively manage.md plus CHANGELOG.
- Checked: INVARIANTS (Merging stays gated, Rules agree across agents) are named; no tests reference the merge command prose (only allow.sh rule tests in tests/acceptance/test_checkout.py), so existing tests are unaffected.
- No Depends-on, no diagram trigger, no On merge item needed, no input validation.
