# ENG-227 spec gate (round 2)

Ticket: `tickets/ENG-227-footer-waiting.md`, base `origin/main`, judged against ENG-225's ticket for `scripts/drive-end.py` (new at base, as the lint path error confirms; ENG-225 adds it).

## Notes

- Lint: the `path: scripts/drive-end.py does not exist` error is expected; the file comes from ENG-225 (Depends on). The `sibling-overlap` warnings (ENG-223/224/226/228/231) are on `docs/guide.md` (a `hubFiles` entry), `templates/QUESTIONS.md`, `bot/board.py` (read only here), and `scripts/drive-end.py` (ENG-226 also edits it). The `hubFiles` rule covers `docs/guide.md`. ENG-226 and ENG-227 add separate code (a bot sweep and a `footer` subcommand), so the overlap in `drive-end.py` is mechanical for the rebase agent. This is not a gap.
- Grounded: `locate()` in `hooks/register.ts` reads the state dir from `locate.sh` and discards it. `poll` sets `text = IDLE` or `DISCONNECTED`, saves `resting`, and the `◆ factory:` label replaces it only when `mine.length > 0`. All of that matches the ticket. `lock.sh status <PROJECT_DIR>` exists.
- Stale docs: the search found only `docs/guide.md` ("Manager locks and the footer label" paragraph, lines 322-327) and the `hooks/register.ts` header comment. Both are in Scope. No command, agent, or test pins the label text.
- Ambiguity, edge only: the resting-label branch in `poll` is also reached when `lock.sh status` throws (`text = resting` in the catch). Scope says to call `footer` "only when no lock of this repo is held". A failed status call is not evidence of no lock. Say whether a failed status skips the footer (the safer reading, matching the design row "a lock is held").
- A project whose newest log is `stop` stays in the footer until a newer log exists, whatever the owner does. The design says the same ("no newer log"), so this is fine as specified.

## Spec gaps

- Acceptance criteria 10 (hook behavior) - the hook's composition rules (resting label, `disconnected · <footer>`, empty output, non-zero exit, timeout, lock precedence) are runnable code that only a reviewer reading `hooks/register.ts` can confirm. A reviewer-only criterion on runnable code is a gap at every risk, and the lint's `review-only` warning at line 70 stands. An implementer could get the join, the `disconnected` form, or the empty-output fallback wrong and no test would fail. Proposed fix: move the decision into the script and test it. For example, `drive-end.py footer <FACTORY_DIR> [--disconnected]` prints the full label text (`◇ factory: <footer>` or `◇ factory: disconnected · <footer>`) or nothing, and the hook prints it when non-empty and keeps the resting label otherwise. Rewrite criterion 10 as a test row for the script: with and without `--disconnected`, and with empty output. Leave only the "call it with `timeoutMs: 5000`, keep the resting label on any failure, skip it when a lock is held" wiring to review. The alternative is for the owner to accept a review-only hook criterion explicitly in the design (`design/M5.md` M5.3 row already says "checked in review"); then the ticket should name that as a Decision in PROJECT.md. [owner]

## Verdict

verdict: NEEDS_SPEC
gaps: 1 owner=1 mechanical=0
