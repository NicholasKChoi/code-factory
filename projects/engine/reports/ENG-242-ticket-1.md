# ENG-242 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-242-refresh-call-timeout-and-checkpoint-reread.md

Summary: Bug, component commands, milestone none, risk standard (prose only, no code, no state machine change), ~10 lines, no dependencies. Fix is in `commands/manage.md` Mode `run` step 0.5: give the `merge.sh refresh` call a foreground Bash timeout of 600000 ms (the push path waits about a minute for the new head plus up to 120 s per gh call in `scripts/refresh.py`), and tell the manager to re-read `checkpoint.json` after each refresh call before its next write, since `refresh.py` `write_head` rewrites it after step 0.4. Criteria are two prose-only input scenarios (late-visible head; later checkpoint write) plus the load-budget and allow-coverage tests staying green. Headroom under `MANAGE_LIMIT` is about 2.6 KB at origin/main, enough.

Diagrams: none (single-component, no diagram required). Open questions: none. Overlap: none; ENG-236 is integrated and no open ticket touches step 0.5. Lint (`ticket-lint.py --graph --spec`): no errors or warnings. Docs line names `docs/guide.md` Fresh-session loop and `commands/manage.md` Mode `run`. Risk 'standard' rather than 'high': the ordering concern is a re-read instruction, not a changed loop.

Note: I read manage.md from `git show origin/main`, not the main working tree.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-242-refresh-call-timeout-and-checkpoint-reread.md
risk: standard
questions: 0
