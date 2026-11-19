# ENG-100 spec-gate report 2

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-100-control-py-file-and-drive.md (risk high)
Base: origin/main (fetched). Read at origin/main; no dependency; no scratch checkout made.
ticket-lint (`--graph --spec origin/main`): no errors, no warnings.

## Verdict: NEEDS_SPEC

## Gaps

1. **Acceptance criteria / Untested hotspots (item 16) - the locked, atomic BACKLOG append has no test that fails when the lock is dropped.**
   The ticket rewrites `intake.add` (new duplicate rule, `source`) and lists the invariant "No owner answer is lost" and the assumption that bot and session appends serialize on `board.locked`. If the edit moves the read-check-write outside `with board.locked(path)`, two simultaneous filings lose one owner item, and every listed criterion still passes (all are sequential). An implementer would not add a test the ticket does not name.
   Fix: add a criterion: N (for example 8) concurrent `control.py file` subprocesses with distinct summaries on one project leave all N bullets in BACKLOG.md exactly once, and a concurrent pair with the same tag and text leaves one bullet (one exit 0, one exit 5).

2. **Scope `intake.add` duplicate rule / criterion `file` duplicate - "compare the text before ` (owner via `" is ambiguous, and where exit 5's "existing item text" comes from is unstated.**
   Today's check is a substring test of `- (tag) text` against the whole file, so filing "fix x" is dropped as a duplicate of an existing "- (standalone bug) fix x y ..." bullet: the owner's item is silently lost. Keeping that semantics satisfies every listed test but contradicts "same tag and text". Also `add` returns `None` on a duplicate, so control.py has no existing item to print; the implementer must guess (re-read BACKLOG outside the lock, or derive it from the new bullet).
   Fix: state the rule as "an existing bullet whose tag and whole text (up to ` (owner via `) equal the new item's", add a table row where the existing text only extends the new text (appended, exit 0), and state that stdout for exit 5 is the matching existing bullet text as `add` found it (for example `add` returns it, or control.py prints the new item's own text, which is equal by the rule).

3. **Scope stdout rule / criteria - the 1900-character cap has no rule for an over-long `file` summary and no criterion.**
   "stdout is one reply message of at most 1900 characters" and "stdout names the bullet written" conflict for a long summary (Discord option text can be longer). The implementer must guess: truncate, reject with exit 2, or print it all and break the Discord reply.
   Fix: say stdout echoes the bullet cut to fit with a trailing `…` (BACKLOG keeps the full bullet), and add a criterion: a 3000-character summary gives exit 0, `len(stdout) <= 1900`, and the full bullet in BACKLOG.md. Apply the same cap to the holder-summary replies.

## Notes (non-blocking)

- Holder summary: say what happens for a lock JSON line with no `kind` (only `kind == "interactive"` refuses; a missing kind falls to "write the request"). Edge case; the stated rule already implies it.
- Docs: the `bot/intake.py` module docstring ("Used by the Discord slash commands ... (manage.md Backlog intake)") becomes untrue once `control.py` imports it; update it within Scope. `commands/manage.md` line ~248 ("Items the owner files from Discord ... the question bot writes them") also becomes partly untrue once session filings exist; the design assigns that to the session-commands ticket (ENG-103), which is fine as long as it lands in M2.
- Verified correct as written: `run.drive_on_answer` regex and missing-file behavior; `lock.sh` `summary()` format (`%r` phase, `.get` for kind, mode, updated) and `status` printing only live locks; `drive-loop.sh` key (`sha1sum` of the realpath, first 16 hex) equals the stated key; `XDG_STATE_HOME` unset-or-empty rule matches bash `${:-}`; `lock.sh` `mkdir -p` failure under a regular file gives a non-zero `status` exit; `allow_coverage` already has the `ticket-lint.py` assertion to sit beside; `slash.py` calls `intake.add(pdir, kind, summary)` unchanged; no other repo text pins `owner via Discord`.
- Risk `high` is right (order of operations, an adjacent invariant, concurrency). Other hotspots (lock check before request write, staleness and project match in the bot-serves rule, temp-file cleanup, symlink replace, cross-source duplicate) each have a named failing test.
- Overlap check: ENG-102 later moves `run.drive_on_answer` callers; the planned duplicate is not throwaway work.
