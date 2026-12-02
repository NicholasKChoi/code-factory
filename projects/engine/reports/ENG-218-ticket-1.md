# ENG-218 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-218-start-checks-bot-lock.md

Bug, component scripts, standard risk, ~25 LOC, no dependencies, no open questions. Root cause: `start` in scripts/question-bot.sh spawns a wrapper whose `flock -n 7 || exit 0` exits silently on a lost lock, and `start` writes `bot.pid`/`bot.signature` regardless, then `await_login` can pass on the winner's login line. Criteria: start fails and does not print `started` on a lost lock (test fails at base), records are not overwritten, a later mismatched start still finds the winner via `stop`, and the uncontended path is unchanged. Docs line: `docs/guide.md` Answering questions from Discord (scope asks the implementer to check for stale statements; the grep found none that assert always-record). ticket-lint --graph --spec printed no errors or warnings. No scratch checkout made; no overlap with other tickets checked beyond the lint graph (no warnings). No diagram (single component).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-218-start-checks-bot-lock.md
risk: standard
questions: 0
