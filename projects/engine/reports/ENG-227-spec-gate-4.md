# ENG-227 spec gate (re-spec 1)

Ticket: `tickets/ENG-227-footer-waiting.md`, base `origin/main`, judged against ENG-225's ticket for `scripts/drive-end.py` (new; the lint `path` error is expected, ENG-225 adds the file).

## Notes

- Lint: the `sibling-overlap` warnings (ENG-223/224/226/228) are on `docs/guide.md`, `templates/QUESTIONS.md`, `bot/board.py` (read only here), `lock.sh` (read only), and `scripts/drive-end.py` (ENG-226 adds separate code). They are rebase work, not a gap.
- Round 2's gap is closed: the label composition (`--disconnected`, full label, empty output) now lives in `footer` and criteria 1 and 7 are tests. Criterion 10 keeps only the hook wiring (skip when a lock is held, `timeoutMs: 5000`, resting label on failure) for review. That is the split the round 2 report proposed, and the module has no TS harness. The lint `review-only` warning at line 70 is accepted on that basis. The line 71 warning is a doc paragraph, which review may confirm.
- Grounded against `hooks/register.ts` at base: `locate()` reads `locate.sh` output into `state` and returns only `git.stdout`. `poll` sets `text = IDLE` or `DISCONNECTED`, saves `resting`, and the lock label replaces it only when `mine.length > 0`. `lock.sh status <PROJECT_DIR>` exists. The guide paragraph (lines 322-327) and the `register.ts` header comment are the only stale docs; the search of `docs/`, `hooks/`, `scripts/`, `bot/`, `commands/`, `agents/` finds no other statement of the label text.
- Edge, not blocking: `poll`'s `catch` after a failed `lock.sh status` sets `text = resting`, which the ticket's "no lock held" branch could also reach. State that a failed status skips the footer call. It is the safer reading and does not need a gap.
- Risk `standard` is right: no `criticalPaths` symbol changes and item 16 does not apply.

## Spec gaps

- Contracts / Decisions - `design/M5.md` still says `drive-end.py footer <FACTORY_DIR>` (Contracts usage block, line 59), says `register.ts` adds the disconnected prefix (Failure table, line 222: "`register.ts` shows `◇ factory: disconnected`, followed by ` · <footer line>`"), and describes `footer` as printing the parts, not the full label (line 98). `plans/M5.md` outline F and Design question 9 say the same. The re-spec changed the contract (new `--disconnected` flag, full label printed) in the ticket only, so an implementer or ENG-226/228 reader of the design sees two contracts. Fix: add to Scope an edit of `design/M5.md` (usage block, the `footer` paragraph under Contracts, the Failure table row at line 222) and `plans/M5.md` outline F, so each states `footer <FACTORY_DIR> [--disconnected]` and the full-label output. Item 5 requires the ticket to match the design; the design takes the ticket's contract. [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
