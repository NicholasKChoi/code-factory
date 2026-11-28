# ENG-171 spec gate (report 4)

Verdict: NEEDS_SPEC

ticket-lint (`--graph`, `--spec`, origin/main): no errors, one warning (review-only criterion at line 96, the
"every statement agrees" criterion). That criterion is on doc and prompt text no test runs, so it may stay
review-checked. I read origin/main: scripts/next.sh, scripts/merge.sh, scripts/drive-loop.sh,
commands/manage.md (Load state, Run log, Final summary, Commits, Backlog intake, Lean, Mode next, run, drive,
Auto-merge, Rebases, babysit, retro), docs/guide.md, pipelines/retro.md, templates/REPO.md,
tests/acceptance/test_next.py, test_merge.py, test_rebase.py, test_drive_loop.py, and the ticket's three
INVARIANTS entries. The five gate-2 gaps are closed: the repeat rule compares heads for the final classes, the
reader outcomes and the head parse are stated, the Behind PRs selection stays `run` step 0.5's with the
`rebase.sh` guard tests named (`ForkTest` and the five tests exist), the stale-statement list is in Scope,
and `sys.path` is stated. `scripts/declines.py` is absent and the ticket says it is new. No test sets
`maxMergeRisk` (grep of tests), so the rule is off in every existing next.sh and drive-loop test and the
existing expected values hold. No `checks-evidence.sh` detail ends in ` head <hex>`, so the new detail check
rejects no current caller. No open ticket in TASK-GRAPH removes code this ticket extends (ENG-155 and
ENG-167 edit nearby manage.md prose, which is a merge-conflict risk, not throwaway work).

## Gaps

1. **Scope, `commands/manage.md` Mode `merge` (item 11, 17, 13) - the mode has no run log, closing order, or
   commit, and the statements that give them to other modes are not in Scope.** Mode `merge` logs
   `needs-you: #<n> not auto-merged:` lines and `behind: #<n> exit <code> at <base tip>` lines "with your time
   prefix" and reads the latest `behind:` line from `reports/run-*.md` for its dedupe. But the Run log section
   says only `run`, `drive`, and `babysit` keep a run log, and Mode `merge` as written does not say it keeps
   one. A `merge` pick taken by an interactive `next` (the one case with no drive or run session around it)
   has nowhere to put a decline line. The decline line is the only thing that stops a final-class PR firing
   again. The same statements also leave the mode without these, each of which names only `run`, `drive`,
   or `babysit` today:
   - Run log (manage.md ~395): who keeps the log, resume, and the `ended` line.
   - Lock phases and release (~169): "A `run`, `drive`, or `babysit` ends in the order Final summary gives,
     and `lock.sh release` is its last command"; other modes do the closing board check, then release.
   - Final summary (~425), including `stale-body.sh sweep` and the handoff filing step.
   - Commits (~479): the state commit and push at the end of the mode. The rebase pushes a head the mode
     records in `checkpoint.json`, and the declines go to a run log, so an uncommitted pass loses both.
   - Question board "`run`, `drive`, `babysit`: never stop for a question" (~588).
   - `checkout.sh clean` at the start of `run`, `drive`, `babysit` (~768), whether or not Mode `merge`
     calls it. The base-behind caller creates task checkouts through `checkout.sh task`.
   The implementer must guess whether `merge` is a fourth member of that set or a mode that borrows the
   enclosing session's log. Fix: decide it in Mode `merge` (a `merge` pick keeps a run log like `run`, ends in
   the Final summary order, commits and pushes state, and releases its lock; in a drive pass the drive's own log
   and lock hold), and add each statement above to the Scope list of statements fixed in this ticket, so
   every statement of "which modes keep a log and close in this order" agrees (INVARIANTS Rules agree across
   agents). Unmarked: it decides behavior.

## Notes

- A drive pass that picks `merge` with `then: continue` and reaches a due retro runs the open-PR pass for every
  candidate, including the PRs the `merge` step just retried. Step 3 considers such a PR twice in one pass
  (`checks-evidence.sh` can wait up to its bound twice for a `checks-pending` PR). The repeat rule keeps it from
  logging twice. Consider adding to the accepted-cost paragraph, or have the retro pass skip PRs `merge`
  already considered this pass.
- Mode `merge` picks the PRs to retry by reading the `why:` line's PR numbers, free text. The ticket tests that
  `why:` names them, which pins the set; the order of reconcile, rebase, Auto-merge, then `then:` is prose with
  the safety in `rebase.sh` and the unchanged Auto-merge conditions, which gate 2 accepted for item 16.
- A `merge.sh run` decline detail that ends in ` head <hex>` (a `gh` stderr line, unlikely) would make
  `merge.sh decline` exit 2 and log nothing. State what the manager does on that exit (log an `issue:` line).
- The line "A `merge.sh decline` carrying a head" is passed by every caller from `openPRs.<PR>.headSha`; a
  babysit GREEN or batch-gate caller that has no recorded head omits it. Already stated, no change needed.
