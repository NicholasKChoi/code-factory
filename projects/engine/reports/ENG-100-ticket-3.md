# ENG-100 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-100-control-py-file-and-drive.md

Summary: "control.py file and drive, and the shared intake state paths". Feature, scripts, M2, Risk high,
LOC estimate now 210 (control.py ~165, intake ~45), Depends on none. This pass adds the spec-gate-2 gaps
and notes to the ticket. Bases read at origin/main (fetched): `bot/intake.py` (`add` substring duplicate
test, `None` return), `bot/board.py:locked`, `bot/slash.py` caller, `scripts/lock.sh:summary`, design M2
exit table (line 133 keeps `add` returning `None`).

Changes (Re-spec 1):
- Gap 1 (lock untested): two new criteria. (a) Concurrent `control.py file` subprocesses with distinct
  summaries each leave their bullet once, and a same-item pair gives one bullet with exits 0 and 5. (b) A
  deterministic `test_intake.py` case: while the test holds `board.locked` and writes another bullet,
  `add` waits; after release both bullets are present. A same-item write in that window makes `add`
  return `None`. The case fails if `add` writes without the lock or reads before taking it. Scope says
  the read, the check, and the replace all happen under one lock.
- Gap 2 (duplicate rule ambiguous): Scope now makes a duplicate a whole-text match per bullet line,
  compared up to ` (owner via `, and says the substring test goes. This also changes the Discord
  behavior, in the same direction. A new criterion row: an existing bullet that only extends the new
  text means the new item is appended (exit 0), and the row fails on a substring test. Exit 5 stdout is
  the new item's own text, which equals the existing one under the rule, because `add` keeps its `None`
  contract from the design.
- Gap 3 (1900 cap): Scope adds one reply-cap helper. It cuts only the echoed text (bullet or holder
  summary), ending it with `…`, and never cuts the fixed sentence or commands. BACKLOG keeps the full
  bullet. A new criterion covers a long summary on exit 0 and exit 4 and a long-phase holder summary on
  exit 3, and it fails if the cap is dropped or cuts the end of the whole reply.
- Note: a live lock line with no `kind` does not refuse `drive`, now stated in Scope with its own criterion.
- Note: the `bot/intake.py` module docstring is added to Docs Scope. The `commands/manage.md` Backlog intake
  sentence stays with ENG-103, which already scopes it.
- `(respec 1)` tags appear on acceptance criteria only (template rule). A `## Re-spec 1 - 2026-11-18`
  section was appended.

Diagrams: unchanged (the flowchart plus the read/act/record line for `drive`).
Open questions: none.
Overlap: none new. ENG-103 owns the manage.md sentence, and ENG-102 moves the `run.drive_on_answer` callers (planned).
Lint: `ticket-lint.py --graph --spec origin/main` first flagged a bare `control.py` path in Docs. I fixed
it to say "the new `scripts/control.py`", and the rerun is clean (exit 0, no warnings). I skipped the
spec-gate item walk because the ticket is high risk and spec-gate runs on it.
Scratch checkout: none made. No criterion names a runnable search or mutation command against current code.
