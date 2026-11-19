# ENG-103-ticket-1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-103-session-file-and-drive-commands.md

Summary: "Session commands /code-factory:file and /code-factory:drive", component commands, Feature, M2, risk standard, ~120 lines of prompt and doc (no executable code), depends on ENG-100. Scope: new `commands/file.md` and `commands/drive.md` (slug resolution like manage.md, `control.py` call with no `--source`, exit 0/1/2/3/4/5 handling, one `question-bot.sh start` on exit 4), `commands/manage.md` Backlog intake sentence, `docs/guide.md` and `README.md` command lists, `CHANGELOG.md`. Adopted design question 3 (exit 4 with no `QUESTIONS.md` skips `question-bot.sh start`) and question 8 (single-quote words, `'\''` for an embedded quote, no `eval`). Criteria cover M2.3 session side; `test_allow_coverage.py` checks the new calls against ENG-100's allow rule.

Diagram: one Mermaid flowchart (crosses command, script, bot). No control-loop diagram.

Open questions: none.

Overlap: ENG-102 also edits `docs/guide.md` and `README.md` (different paragraphs); the later merge rebases. The guide's overview `SLASH` node is left to ENG-102.

Lint: `ticket-lint.py --graph ... --spec ... origin/main` exits 0 with no warnings (after marking `control.py` as new in ENG-100 on lines that name it).

Spec-gate items 1-15 self-check: 1 ok (files at base or marked new); 2 ok (no counts or quoted code; manage.md criterion is a doc search scoped to wording); 3 ok; 4 ok; 5 ok (names match ENG-100 and design); 6 ok; 7 ok (flowchart); 8 ok; 9 ok (none); 10 ok (no criticalPaths file touched); 11 ok (manage.md, guide, README named); 12 n/a; 13 ok; 14 ok; 15 ok (question-bot.sh and locate.sh behavior listed).

Not run: no scratch checkout, since no criterion names a runnable command beyond the existing test suites.
