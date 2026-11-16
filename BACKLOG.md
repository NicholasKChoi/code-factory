# Backlog

  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
  ESCALATE sends a task to rework; the batch gate skips tasks that already have a PR) and agents/tech-lead.md:64
  (pushes only when opening PRs). Source: M1 design pass 2026-11-14.
  in passing). Source: M1 plan 2026-11-14.
  output through pipes waits up to 20s. Source: ENG-009 implementer.
- Stacked rework updates never reach their PR: batch gate step 1 (commands/manage.md) only batches a task whose dependencies are in the batch or `integrated`, so a reworked upper task under an `in_review` lower PR never forms a batch. Found by ENG-011 implementer.
- Merged PRs keep their `checkpoint.json` `openPRs.<PR>` entry: run step 0.4 says only "Update checkpoint.json". Found by ENG-011 implementer.
- A `tested` task whose branch tip equals its recorded PR `headSha` stays `tested` and never returns to `in_review` (manage.md batch gate skip rule). Found by ENG-011 implementer 2.
- tech-lead update path: update PRs pushed before a non-fast-forward rejection keep their old body and merge risk, so auto-merge could read a stale risk (agents/tech-lead.md step 3, commands/manage.md batch gate). Found by tech-lead on ENG-011.
- `gh pr edit --body-file` fails here with the Projects (classic) GraphQL deprecation error; tech-lead and the update path need to name the `gh api -X PATCH repos/<repo>/pulls/<n>` fallback. Seen on PR #52 and #53.
- `checkout.sh task` syncs a task branch to a moved origin only when origin moved before the rework commits landed (scripts/checkout.sh:347-367); otherwise it exits 4 or the plain push is rejected. Found by tech-lead on ENG-011.
- (standalone chore) Priority: low. Suite writes its unit log to the scratchpad, not worktreeRoot (GitHub #47): `$FACTORY_DIR/worktrees/suite-ENG-00{2,3,4,5}*.log` exist; agents/suite.md step 4 says "teeing output to a log" with no location. Source: discovery standalone 2026-11-15, high.
- (standalone bug) Priority: standard. Backlog triage step is skipped silently in drive passes (GitHub #49): commands/manage.md:631 requires one triage question per untagged item; no run log mentions triage and 18 items piled up. Recommend standalone bug, standard. Source: discovery standalone 2026-11-15, standard.
- (milestone) Backlog intake should match existing items by file and symbol (GitHub #48): BACKLOG.md had three duplicate pairs (`graph.sh list`, drive-loop `sleep 20`, `gh pr edit`); manage.md Backlog intake says only "unless ... already covers it". Recommend standalone chore, standard. Source: discovery standalone 2026-11-15, standard.
- (standalone chore) Priority: standard. init: offer gh PR and merge allow rules, repo or --user scope (GitHub #64). Source: discovery standalone 2026-11-15, standard. Note: uncommitted edits in scripts/allow.sh, commands/init.md, commands/upgrade.md, commands/manage.md look like this work in progress.
- ENG-027 tech-lead rule: a discarded or superseded ticket naming the same issue and depending on the shipping ticket leaves the shipping PR with only `Refs #<n>`, so the issue never closes. Evidence: tech-lead report batch-ENG-027-ENG-027-tech-lead-1.md; reported by ENG-027.
