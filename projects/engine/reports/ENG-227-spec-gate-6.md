# ENG-227 spec gate (re-spec 2)

Ticket: `tickets/ENG-227-footer-waiting.md`, base `origin/main`, judged against ENG-225's ticket for `scripts/drive-end.py` (new; the lint `path` error is expected because ENG-225 adds the file).

## Notes

- Lint: the `sibling-overlap` warnings (ENG-223/224/226/228) are on `docs/guide.md`, `templates/QUESTIONS.md`, `bot/board.py` and `lock.sh` (read only here), and `scripts/drive-end.py` (ENG-226 adds separate code). They are rebase work, not a gap. The two `review-only` warnings are the hook wiring criterion (the module has no TS harness; the label text is tested in the script) and the guide paragraph (text no test can run). Both are accepted.
- Round 4's gap is closed. `design/M5.md` now states `footer <FACTORY_DIR> [--disconnected]` (usage line 59), the full-label `footer` paragraph (lines 98-102), and the failure-table rows for a bot not running (line 222) and a held lock or failed `lock.sh status` call (line 223). `plans/M5.md` outline F and Design question 9 say the same. The Scope edit rule is stated, and the files already agree with it.
- Grounded against `hooks/register.ts` at base: `locate()` reads `locate.sh` output into `state` and returns only `git.stdout`. `poll` sets `resting`, and the lock label replaces it only when `mine.length > 0`. The `catch` after a failed `lock.sh status` resets to `resting`, which the ticket now says skips the footer call. The `docs/guide.md` paragraph (lines 322-327) and the `register.ts` header comment are the only places that state the label text. A search of `docs/`, `hooks/`, `scripts/`, `commands/`, `agents/`, `tests/`, `bot/` finds no other.
- ENG-225 is consistent with this ticket: it leaves `footer` unknown (exit 2) and its criterion 72 names the test row this ticket edits. Its `summarize` raises `DriveEndError` for a failed `lock.sh` call, which the footer handles per project. The interactive-lock check is the footer's own, on top of `summarize`'s `drive-` check.
- Risk `standard` is right: no `criticalPaths` symbol changes, and item 16 does not apply. There are no rule exceptions (item 17), no schema-library trigger (item 12), and `On merge: none` is correct.

## Verdict

verdict: READY
