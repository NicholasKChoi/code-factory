# ENG-103 implementer 4 (Rework 1, text only)

Branch eng-103-session-file-and-drive-commands, tip 74338a245c075572ec9a7174eff2a7e9bbf73981 (was ffb54aa), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-103-session-file-and-drive-commands. Own-commit check skipped: no origin/<branch> ref existed.

Files:
- commands/file.md: summary quoting rule replaced with "Put every word in single quotes..." (review text verbatim); command line now `file <kind> -- <summary words>`, with a sentence saying why `--` is there.
- docs/guide.md: bot-start sentence replaced verbatim; example `bug login 500s` without double quotes.
- README.md: example `bug login 500s` without double quotes.

Required-fixes: all three boxes ticked in the ticket.

Doc claims: guide "the command starts the bot once if the project has a `QUESTIONS.md`, and otherwise shows how to run the drive from a normal shell" matches commands/file.md and commands/drive.md exit 4. file.md "after `--` so a first word that starts with `-` stays part of the summary" matches the reviewer's check that control.py's parser takes `--dry-run` as a summary word after `--`.

Tests/mutation: text-only change, no code or test edited; not run. Lint/build not run (no scripts changed).
Unverified assumptions added: none. Out-of-scope: none new.

Sequencing note from review-3 stands: hold ENG-103 merge until ENG-102 (request consumer in bot/run.py) merges.

Status: needs_review
