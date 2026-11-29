# ENG-178 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-178-drive-resume-after-interactive.md

Summary: Bug, component scripts (also touches bot), Milestone none, Risk high, about 85 LOC (was 70), no dependencies. Both spec gaps from `reports/ENG-178-spec-gate-2.md` are folded in.

- Gap 1 (the yield window). Re-reading `scripts/drive-loop.sh` at origin/main confirmed the cause: the yield stops fall through to the EXIT trap, so a write placed "before the locks are released" leaves a window where a sweep sees a `drive` holder, takes the request, and starts a `--from-answer` that touches `.rerun` and exits 0 at the flock. The held-interactive exit has the same flaw, because fd 9 is still held there, so a status-failure fallback start would hit the flock. The fix is one ordering rule for all three exits: write the request only after releasing the flock and, at a yield stop, the manager lock (the same steps as the clean-exit block). I also took option (a): `take_request` defers while `lock.sh yield-requested` is live. Without it, a sweep could start a loop that takes the free lock ahead of the waiting interactive session, which polls every 5 s, and then hold it through the 60 s debounce. Context's Cause gained a paragraph on this.
  - Criterion 2 now requires both locks to be free when the request first appears, checked deterministically.
  - A new criterion 3 covers the yield window end to end (a flock-held start, then the yield stop, still leaves a request).
  - Criterion 5 adds the yield-request deferral.
  - Criterion 6 extends the fail-open rule to `yield-requested` exits other than 0 or 3.
  - All are tagged `(respec 1)`.
- Gap 2 [mechanical]. Criterion 7 now says the chain is verified in two halves joined at the `drive_request_path` path. It names the loop half (criterion 1's acceptance case) and the bot half: a `RequestLoopTest` case with a real `lock.sh` interactive holder, the real `take_request`, and a stub `start_drive` that re-leaves the request, run through take, re-leave, live-holder sweeps, release, and exactly one start.
- Spec-gate note folded in: the Scope test rule now says the existing `RequestLoopTest` cases point the new lock and yield reads at a temp state dir with no lock and no yield request, so they stay hermetic.
- Docs search, re-run over `docs/`, `commands/`, `agents/`, `references/`, `pipelines/`, README:
  - Scope now quotes the stale guide sentence "that answer waits for the next start".
  - Scope now covers the `request_loop` docstring.
  - `commands/manage.md`'s "A loop ends before its next pass when an interactive session is waiting for the lock" stays true and is not edited.

Diagrams: the sequence diagram is updated. The bot now reads both lock status and the yield request, and the loop's writes now come after it releases its locks.

Open questions: none.

Overlap: unchanged from report 1. ENG-174 may touch `bot/run.py`, so rebase conflicts are possible but there is no content overlap. The `design/M2.md` row stays out of scope (designer-owned).

Not run: no criterion names a search, diff, or mutation command, so no scratch checkout was made.

Lint: `ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>` printed nothing and exited 0. Risk is high, so the low-ticket item self-check does not apply; spec-gate runs it.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-178-drive-resume-after-interactive.md
risk: high
questions: 0
