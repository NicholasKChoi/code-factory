# ENG-184 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-184-rebase-above-hand-merged-pr.md

Summary: "Rebase and retarget the open PRs above a PR merged outside the manager". Bug, Priority high, Risk standard, Milestone none, component scripts, about 90 LOC, no dependencies, On merge none. Cause: manage.md Rebases has no caller for a merge that `run` step 0.2 discovers, and the base retarget exists only as the rebase agent's inline `gh api` call. Scope:
- New `pr.sh base` subcommand, tested.
- The agent's Bookkeeping 1 calls `pr.sh base`.
- A manage.md reconcile caller for `rebase.sh --merged`, with a retarget step before the call.
- A `rebase.sh` header note.
- A docs/guide.md update.

Criteria cover the `pr.sh base` regression test (fails at the base: no such subcommand), the unchanged case, failure and usage exits, argument safety, and prose-only criteria for the manage.md caller with a concrete input scenario.

Diagram: one Mermaid flowchart (the merge, reconcile, retarget, rebase, agent path across components).

Open questions: none.

Overlap: none with ENG-183. Scope deliberately leaves `allow.sh`, `init.md`, and `upgrade.md` alone because ENG-183 is editing them. Their `pr.sh` and `rebase.sh` descriptions stay true as non-exhaustive lists, and `pr.sh` is already in the `--with-prs` group.

Lint: `ticket-lint.py --spec` exits 0 with one warning (review-only criterion). It stands because the criterion covers manage.md prompt prose, which no test can run. The script it calls is tested in the other criteria.

Decisions the implementer should know:
- The reconcile caller acts only on a row that turns `integrated` in the pass, so Auto-merge's own reconcile does not double-run. A merge reconciled in an interrupted pass is out of scope.
- The reconcile caller uses the babysitting `direct` call.
- A merged PR whose base was not `baseBranch` goes under Needs you.

Checks: I read all of Rebases, `run` step 0.2, the Auto-merge exit 0 bullet, `rebase.sh` and `pr.sh` headers, and `agents/rebase.md` at origin/main. I ran no mutation or scratch checkout, because no criterion names a command to run.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-184-rebase-above-hand-merged-pr.md
risk: standard
questions: 0
