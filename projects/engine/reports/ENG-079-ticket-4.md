# ENG-079 ticket re-spec (Re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-079-question-bot-restart-on-bot-change.md

Summary: "Restart the question bot when its bot/ code changed". Bug, component scripts, Milestone none, Risk standard, about 5 business-logic lines in `scripts/question-bot.sh:boards_list`, no dependencies, Source GitHub issue #125 plus the confirmed RCA. I folded in both spec-gate-3 gaps:
1. I confirmed both claims at origin/main. `scripts/question-bot.sh` runs under `set -euo pipefail`. `git rev-parse -q HEAD:<missing>` prints the literal path and exits 128. With `--verify` it prints nothing and exits 1. Scope now requires `git -C "$root" rev-parse -q --verify HEAD:bot 2>/dev/null || true` and says why `--verify` is needed. The Unverified assumption text is corrected.
2. Scope now says `tests/acceptance/test_question_bot_stale.py` also holds the cases for criteria 2-4: no change, a commit outside `bot/`, and a non-git root. The non-git root must have no git ancestor, so the fallback really runs. Criteria 2-4 are tagged `(respec 1)` and point at that file.

I added a Re-spec 1 history section. There is no branch work yet: the TASK-GRAPH row has no branch.

Diagrams: none (the "no diagram required" line is kept).
Open questions: none.
Overlap: none. ENG-078 touches `pull-main.sh` and reconcile, not `question-bot.sh`.
Lint: `ticket-lint.py` passed with no errors.
