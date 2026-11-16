# Backlog

  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
  ESCALATE sends a task to rework; the batch gate skips tasks that already have a PR) and agents/tech-lead.md:64
  (pushes only when opening PRs). Source: M1 design pass 2026-11-14.
  in passing). Source: M1 plan 2026-11-14.
  output through pipes waits up to 20s. Source: ENG-009 implementer.
- (milestone) Backlog intake should match existing items by file and symbol (GitHub #48): BACKLOG.md had three duplicate pairs (`graph.sh list`, drive-loop `sleep 20`, `gh pr edit`); manage.md Backlog intake says only "unless ... already covers it". Recommend standalone chore, standard. Source: discovery standalone 2026-11-15, standard.
- CI does not install discord.py, so the 21 bot/tests discord tests (including ENG-059 BootDriveTest) skip in CI and locally. Evidence: .github/workflows/ci.yml has no discord.py install; suite ENG-059 report shows OK (skipped=21). Source: ENG-059 tech-lead report.
- (standalone chore) Priority: low. commands/manage.md Batch gate step 2 tells the simplify brief to include "the verbatim report line above", but no report line appears above it (stale reference). Source: ENG-063 implementer report.
