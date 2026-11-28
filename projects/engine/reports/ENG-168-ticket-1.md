# ENG-168 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-168-respec-ticket-lint-call-shape.md

Summary: Bug, component commands, Risk low, about 4 lines of prose, no dependencies. In `commands/manage.md`, two `ticket-lint.py` calls (Rework step 1 and the Owner answers re-spec paragraph) write the script path unquoted, against Plugin script calls "Call shape". The spec-check call, `agents/spec-gate.md`, and `agents/ticket.md` already quote it. No other `ticket-lint.py` call is unquoted anywhere in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, or `README.md`. The fix is prose only, so criterion 1 is an input-scenario criterion with a base/changed prose record. `test_allow_coverage.py` does not catch the unquoted form because it matches on interpreter and script name, and CLAUDE.md forbids tests on prompt wording.

Docs line: `commands/manage.md` Plugin script calls. No docs proposal needed.

Diagrams: none (the one-line "no diagram required" sentence).

Open questions: none.

Overlap: none. Out of scope, as you asked: other unquoted `bash ${CLAUDE_PLUGIN_ROOT}/scripts/...` calls in `manage.md` (`checkout.sh`, `fold-knowledge.sh`, `question-bot.sh`). Those are a separate follow-up if wanted. The two calls also omit `--graph` and `--spec`, which I left alone.

Lint: `ticket-lint.py --graph ... --spec ... origin/main` exits 0. No scratch checkout was created. Because Risk is low, I met the self-check through the searches and the lint above. I did not run a numbered item-by-item pass of spec-gate items 1 to 15 and 17.
