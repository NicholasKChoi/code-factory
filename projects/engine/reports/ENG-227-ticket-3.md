# ENG-227 ticket report 3 (re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-227-footer-waiting.md`

Per owner answer Q202 (A), label composition moved from the hook into the script.
- `drive-end.py footer <FACTORY_DIR> [--disconnected]` now prints the full label (`◇ factory: <footer>` or `◇ factory: disconnected · <footer>`), or nothing. Other options and a wrong argument count exit 2.
- The criteria are now test rows for that script (tagged `(respec 1)`):
  - criterion 1: empty output, with and without the flag;
  - criterion 7: the flag and the prefix, with and without it;
  - criterion 9: usage exits, including a bogus option.
- Criterion 10 now covers only the hook wiring, left to review: no call when a lock is held, `--disconnected` exactly when the bot is down, `timeoutMs: 5000`, and the resting label on any failure.
- The diagram, the Context sentence, and the LOC estimate (hook about 25) were updated, and a `## Re-spec 1` section was appended. Type, Risk, and dependencies are unchanged.

Lint: no errors beyond one path message.
- `scripts/drive-end.py` is "not at origin/main" because ENG-225 (a dependency) adds it, so the message is expected.
- Two `review-only` warnings stand on criterion 10 (the hook wiring) and the `docs/guide.md` criterion (prose). The owner answer left the wiring to review, and no test harness exists for `hooks/register.ts`.
- The `sibling-overlap` warnings against ENG-223, 224, 226, and 228 (files `docs/guide.md`, `bot/board.py`, `templates/QUESTIONS.md`, `lock.sh`, `scripts/drive-end.py`) were already there. The `Depends on` field is unchanged. Whoever manages the graph should check ENG-226, which edits `scripts/drive-end.py` too, so ENG-227 and ENG-226 may need an ordering.

Open questions: 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-227-footer-waiting.md
risk: standard
questions: 0
