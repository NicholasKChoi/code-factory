# ENG-184 ticket author (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-184-rebase-above-hand-merged-pr.md

## Summary

ENG-184 "Rebase and retarget the open PRs above a PR merged outside the manager" (Bug, scripts, ~90 LOC, Depends on none, Risk standard). I folded in the one spec-gate round 2 gap. The reconcile criterion's worked example merged the middle PR of a stack. Scope sends that case to Needs you, because the middle PR's base is not `baseBranch`. The criterion now uses this example: the bottom PR of a three-PR stack, based on `baseBranch`, merged by hand. The expected result is that the row turns `integrated`, the middle PR is re-pointed to `baseBranch`, `rebase.sh --merged` runs over the middle and top PRs bottom-up, and babysitting starts `direct`. A second worked input states that a middle-PR merge goes under Needs you with no retarget and no `rebase.sh` call. Scope's "base was not `baseBranch`" case now names a non-bottom PR merged into the branch below it, and also rules out the retarget. Context now says "the PR above it" instead of "the top PR". The criterion is tagged `(respec 1)`, and `## Re-spec 1 - 2026-11-28` is appended. No other criterion assumed a non-bottom merge.

Criteria covered: the `pr.sh base` regression test and its edge and usage tests, safe passing of branch names, the retarget made through the script in rebase.md and manage.md, the reconcile caller's cases and the two worked inputs, the guide.md `PR` row, unchanged test_rebase.py assertions, and invariants.

Diagrams: the existing component flowchart, unchanged.

Open questions: none.

Overlap: none found.

Lint: `ticket-lint.py --spec` passes with one warning, the review-only criterion 5 (manage.md and rebase.md prompt prose; the script behind it is tested by criteria 1-4). It stands, as spec-gate round 2 accepted.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-184-rebase-above-hand-merged-pr.md
risk: standard
questions: 0
