# ENG-225 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-225-drive-end-classify.md

Summary: Feature, component scripts, milestone M5 (M5.1), risk standard, about 230 business lines, no dependencies. It adds the `board:` mark line to `scripts/drive-loop.sh` and a new `scripts/drive-end.py` with `classify` (eight keys in design order). Plan defaults #5 (board argument optional, else the mark's path; an unreadable named board exits 1) and #10 (import `bot/board.py` by path, `is_open`) are folded in. No diagram (single component).

Contracts for ENG-226 and ENG-227 (names exact):
- `summarize(log, board=None) -> End`, loaded by path because the module name is hyphenated.
- `End` fields: `end`, `cls`, `reason`, `passes`, `cost`, `new` (list of `"Q<n>"`), `notify` (bool), `pauses`.
- `DriveEndError`, raised for an unreadable log or board or a failed `lock.sh`. The CLI maps it to exit 1.
- `classify` exit codes: 0, 2 (usage; `footer` is ENG-227's), 1 (unreadable).

Decisions worth a look:
- The mark line is the log's first line (before `# drive loop:`), per the design. That breaks a pre-existing assertion (`lines[0].startswith("# drive loop: ")` in `test_drive_loop.py`). Scope has that test edited to expect the header after the mark.
- A missing board named by the mark gives `new: -`, not exit 1, so the bot's sweep does not retry forever. The design is silent here.
- A failed `lock.sh status` is an error (exit 1), never a guess of `interrupted`.
- The design's "last non-pass line is a pause line" rule is copied as written: a pause followed by pass lines is still `pause` while running.
- Docs made untrue are listed in Scope: the `drive-loop.sh` header comment, a `docs/guide.md` paragraph and a `commands/manage.md` Mode `drive` sentence, both of which list the log's contents.
- No allow rule is added, since no agent or command calls the script.

Lint (`ticket-lint.py --graph --spec`): no errors. Warnings left standing:
- `sibling-overlap` on `docs/guide.md` and `commands/manage.md` with ENG-223 and ENG-228: both are `hubFiles`, so no `Depends on`.
- `sibling-overlap` on `bot/board.py` with ENG-223: this ticket only reads `parse` and `is_open` from it, so it can run in parallel. ENG-223 (outline B) adds the `links=` field, which does not change either function.
- `review-only` on the doc-wording criterion: it is on text no test can run, so it keeps the review-checked form.

Open questions: none. Overlap with other tickets: none that throws this work away.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-225-drive-end-classify.md
risk: standard
questions: 0
