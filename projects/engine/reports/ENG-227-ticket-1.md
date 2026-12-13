# ENG-227 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-227-footer-waiting.md`

Summary: "Show a stopped drive and open board items in the prompt footer instead of `idle`". Feature, M5 (M5.3), component scripts, Risk standard, LOC about 130, Depends on ENG-225. Scope adds the `drive-end.py footer <FACTORY_DIR>` subcommand on ENG-225's end state (`summarize`, `End`, `DriveEndError`). It also changes `hooks/register.ts` so `locate()` returns the state dir and `poll` calls `footer` with a 5 s timeout when no repo lock is held. The two docs sites are `docs/guide.md` (footer paragraph) and the `register.ts` header comment. Plan defaults #9 (`0 open` omitted, `locate()` passes its state dir) and #10 (board.py imported by path, `is_open`) are folded in. Criteria cover the output and ordering, each stopped case, the newest-log-only rule, a live lock hiding a project, a failing lock call, the open count (queued and answered excluded), per-project unreadable inputs, exit codes, and `register.ts` label composition.

Diagram: a small flowchart (hook, script, logs, boards, lock). Open questions: none.

Notes:
- Lint: no errors remain, except `scripts/drive-end.py` not at `origin/main`, which is new from ENG-225.
- Warning `review-only` (two criteria) stands: `register.ts` has no TypeScript test harness at the base, so those criteria are review-checked. The decision logic is in the script and is tested.
- Warnings `sibling-overlap` with ENG-223 and ENG-228 stand. ENG-228 edits other `docs/guide.md` paragraphs (design handoff, phone section), and this ticket edits the footer paragraph. The ENG-223 warnings (`bot/board.py`, `templates/QUESTIONS.md`) name files this ticket only reads or does not touch, so they run in parallel without conflict.
- ENG-226 touches neither `hooks/` nor the `footer` subcommand. ENG-225's test row that expects `footer` to exit 2 must be edited, and the ticket says so.
- Judgment calls (not in the design): a project with an unreadable input contributes nothing and the rest still print (exit 0), and a live lock of any owner hides that project's stopped part.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-227-footer-waiting.md
risk: standard
questions: 0
