# Backlog

  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
  ESCALATE sends a task to rework; the batch gate skips tasks that already have a PR) and agents/tech-lead.md:64
  (pushes only when opening PRs). Source: M1 design pass 2026-11-14.
  in passing). Source: M1 plan 2026-11-14.
  output through pipes waits up to 20s. Source: ENG-009 implementer.
- (milestone) Backlog intake should match existing items by file and symbol (GitHub #48): BACKLOG.md had three duplicate pairs (`graph.sh list`, drive-loop `sleep 20`, `gh pr edit`); manage.md Backlog intake says only "unless ... already covers it". Recommend standalone chore, standard. Source: discovery standalone 2026-11-15, standard.
- commands/manage.md Stale PR body (after ENG-039): when the head matches but the PATCH fails, a new `needs-you:` line is logged at every check point; the once-per-file rule covers only head-moved lines. Found by ENG-039 implementer.
- commands/manage.md Stale PR body (after ENG-039): `resolved:` lines for owner-deleted files are added only at check points, so a session that reaches its Final summary without one lists a handled item under Needs you. Found by ENG-039 implementer.
- (standalone chore) Priority: low. CHANGELOG.md `## Unreleased` has near-duplicate bullets (two for backlog intake, two for `.gitattributes`); merge each pair. Found by ENG-040 implementer.
- (standalone chore) Priority: low. agents/tech-lead.md and agents/rebase.md write the literal `<stackMarker>`, but REPO.md has no stackMarker field (it is in PROJECT.md); name the source. Found by tech-lead on ENG-040.
- (standalone chore) Priority: low. Stacked case uncovered by ENG-036: if both origin/<lower> and origin/<upper> moved and both have local-only commits, the upper replay may carry copies of the lower rework commits; simplify step 2 rebase works only if git drops them as duplicates. Found by ENG-036 re-spec 2.
- (standalone chore) Priority: standard. After ENG-036, implementer-rework and acceptance-test calls to `checkout.sh task` replay silently where they used to exit 4; the Batch gate own-commit check covers only the manager's own sync calls. Found by ENG-036 implementer and spec-gate.
- (standalone chore) Priority: low. Step 4 re-check after simplify's rebase of a stacked update task stops on the replay guard with a message that blames origin moving though origin did not move (commands/manage.md Batch gate steps 2 and 4; scripts/checkout.sh guard_replay). Found by review of ENG-036.
- (standalone bug) Priority: low. scripts/checkout.sh:379-386: the two `merge-base --is-ancestor` checks read a failed git as "not an ancestor", so a failure falls through to the replay path instead of exiting 4; not fail-closed. Found by review of ENG-036.
- (standalone chore) Priority: low. After ENG-036, a replay inside an agent's own `checkout.sh task` call (rework after the babysitter moved origin) skips the manager's own-commit patch-id check, and the rebase silently drops commits that became empty; agent prompts could treat an `updated` line from a rework call as needing the same check. Found by tech-lead on ENG-036.
