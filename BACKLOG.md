# Backlog

  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
  ESCALATE sends a task to rework; the batch gate skips tasks that already have a PR) and agents/tech-lead.md:64
  (pushes only when opening PRs). Source: M1 design pass 2026-11-14.
  in passing). Source: M1 plan 2026-11-14.
  output through pipes waits up to 20s. Source: ENG-009 implementer.
- (standalone bug) Priority: standard. `checkout.sh task` syncs a task branch to a moved origin only when origin moved before the rework commits landed (scripts/checkout.sh:347-367); otherwise it exits 4 or the plain push is rejected. Found by tech-lead on ENG-011.
- (milestone) Backlog intake should match existing items by file and symbol (GitHub #48): BACKLOG.md had three duplicate pairs (`graph.sh list`, drive-loop `sleep 20`, `gh pr edit`); manage.md Backlog intake says only "unless ... already covers it". Recommend standalone chore, standard. Source: discovery standalone 2026-11-15, standard.
- commands/manage.md:181-182 (after ENG-030 simplify): "milestone stage 0 files no second question for an item it already filed or tagged" has the wrong subject; should say "intake already filed or tagged this pass". Found by tech-lead on ENG-030.
- (standalone chore) Priority: low. Ticket template: say what replaces the regression test for a Bug whose change is prompt prose only (nothing can fail at the base). Found by review of ENG-031.
- (standalone chore) Priority: low. commands/manage.md Batch gate step 2 (Simplify, ~line 801) has a duplicated phrase: "the lower branch there, so its ref may already be the new tip), run". Found by tech-lead on ENG-033.
- (standalone chore) Priority: low. scripts/drive-loop.sh:85 "unchanged pass" check does not look at reports/pr-*-stale-body-*.md; a pass whose only effect is deleting one could count as unchanged (unverified). Found by ENG-034 implementer.
- (standalone chore) Priority: low. Stale-body file (ENG-034) can be applied after its PR head moved; record the head SHA in the file and skip it when the head differs. Also say how a successful retry closes the earlier needs-you: line. Found by review of ENG-034.
