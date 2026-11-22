# ENG-137 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-137-drive-pass-babysit-ci-wait-foreground.md

Summary: Bug, component commands, Milestone none, Priority low, Risk standard (spec-gate runs), about 25 lines, Depends on none. In a drive pass (`CODE_FACTORY_DRIVE_PASS=1`) the babysit CI wait (`commands/manage.md` Mode `drive` intro, Batch gate babysit start, Mode `babysit` background `ci-wait.sh`) dies with the `claude -p` session. The ticket moves it to a foreground bounded `checks-evidence.sh` call, the same one the open-PR pass uses. Exit 0 records GREEN. Exit 124 ends babysitting for the pass and the open-PR pass re-checks later. Any other exit launches the babysitter. Interactive and single-session `drive` are unchanged. The `lock.sh --wait` background call is left alone, since the drive loop holds the lock.

The fix is prose only, so the criterion names a scenario and the implementer records base versus changed prose. The `Docs:` line points to `docs/guide.md` Delivery, which matches the intended behavior. Diagram: none required. No overlap with open tickets. ENG-122 is integrated.

Open questions: none. Lint: clean.
