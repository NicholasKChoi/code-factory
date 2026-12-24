# Ticket report: ENG-325

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-325-drive-loop-parse-reset-date-d-forms.md

Bug, Milestone none, Priority low, Risk standard, component scripts, about 70 LOC, Depends on none. `scripts/drive-loop.py` `parse_reset` is extended to read the forms the old `date -d` read (weekday, relative word, zone name, numeric date, bare `HHMM`). Each result must match the archived shell loop's wait, which the existing `LimitResetTest` parity test in `tests/acceptance/test_drive_loop_port.py` already compares. Scope also rewrites the now-untrue comment above `MONTHS`. Criteria cover the parity per form class, zone sensitivity, roll-over, out-of-range and unknown-zone fallback, and unchanged existing forms.

Diagrams: none (single-component).
Open questions: none.
Overlap: ENG-322 may edit only the drive loop header docstring; this ticket edits `parse_reset` and the comment above `MONTHS`, so no shared section and no Depends on. Lint `sibling-overlap` warnings against ENG-310 and ENG-324 name `README.md` only because Scope says it was searched, not edited; they can run in parallel. The `review-only` lint warning is for the code-comment criterion, which has no runnable test.
Exploration: read at origin/main; no scratch checkout made.

## Proposed docs item

Title: `Document the usage-limit reset forms the drive loop waits for`. Code: `scripts/drive-loop.py:parse_reset` and `limit_reset`. Claim: the loop reads the reset time in the forms listed and waits an hour otherwise. No doc under `docs/` or `README.md` covers it (`docs/guide.md` only says the loop pauses for the usage limit).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-325-drive-loop-parse-reset-date-d-forms.md
risk: standard
questions: 0
