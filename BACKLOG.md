# Backlog

  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
  ESCALATE sends a task to rework; the batch gate skips tasks that already have a PR) and agents/tech-lead.md:64
  (pushes only when opening PRs). Source: M1 design pass 2026-11-14.
  in passing). Source: M1 plan 2026-11-14.
  output through pipes waits up to 20s. Source: ENG-009 implementer.
- (milestone) Backlog intake should match existing items by file and symbol (GitHub #48): BACKLOG.md had three duplicate pairs (`graph.sh list`, drive-loop `sleep 20`, `gh pr edit`); manage.md Backlog intake says only "unless ... already covers it". Recommend standalone chore, standard. Source: discovery standalone 2026-11-15, standard.
- (standalone bug) Priority: low. commands/manage.md:219 and Commits: the state commit at mode end is not placed before or after the Final summary, so a `resolved:` line written by the Final-summary sweep (ENG-048) can stay uncommitted until the next commit. Found by ENG-048 review.
- (standalone bug) Priority: low. commands/manage.md Auto-merge: "A PR that does not qualify stays draft" is imprecise for an awaiting_merge row under humanReviewSignal: undraft (already ready for review). Found by ENG-049 implementer.
- (standalone bug) Priority: standard. commands/manage.md Auto-merge: callers other than the open-PR pass (Batch gate step 5, babysit GREEN) log declined PRs free-form ("needs-you: #69 ... not merged (requireChecks)"), and no rule closes a non-stale-body needs-you line, so such a PR is never auto-merged by the open-PR pass (fails safe). Give every Auto-merge caller the same `not auto-merged: <reason>` form and decide whether it is ever open. Found by ENG-049 review 2.
- (standalone bug) Priority: low. commands/manage.md Open-PR pass step 3 runs up to 5 minutes of ci-wait.sh per candidate even with autoMerge.maxMergeRisk empty, where nothing can merge; Batch gate step 5 gates on "when maxMergeRisk is set". Found by ENG-049 review 2.
- (standalone bug) Priority: standard. commands/manage.md Auto-merge runs `gh pr merge` without `--match-head-commit <headRefOid>`, so a push between the checks evidence and the merge lands unchecked (with `--admin`). True for every Auto-merge caller. Found by ENG-049 tech-lead.
- (standalone bug) Priority: low. scripts/allow.sh and commands/upgrade.md Permissions check: repos that ran allow.sh before ENG-049 lack the new `checks-evidence.sh` allow rule and the upgrade check only looks for `gh pr merge`, so headless auto-merge is denied (fails safe). Found by ENG-049 implementer.
- Bot: start a drive pass for each project when the service starts (GitHub #99). bot/run.py starts a loop at boot only when a scanner is due. Recommend standalone chore, Priority standard. Source: discovery standalone 2026-11-16, standard confidence; report discovery/standalone-2026-11-16-1.md.
