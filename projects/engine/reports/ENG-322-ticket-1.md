# ENG-322 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-322-next-py-surface-answered-board-items.md

Summary: Bug, component scripts, Risk standard, about 20 LOC. Root cause: the driver's prescan (`scripts/run-pass.py` `prescan`) exits to a session on any answered board item, but nothing in the session's pick carries it. `scripts/next.py` `RULES` gives `run` (row "gate-status row", forced no) and names answered items only in the lean, blocked-milestone, and `wait` rows. Routing lives only as prose in `references/manage/questions.md` ("At the start of every mode"), and `commands/manage.md` Mode `next` and Mode `run` never mention it. So the pass found no eligible row, drained, and drive-loop did not rerun it because the pick was unforced. Fix: next.py names answered ids on `why:` (via `notes()`) and sets `forced: yes` for any non-failure pick when an answered item exists. Prose in manage.md, questions.md, lean.md, and the next.py docstring is updated to match. Criteria: regression test in test_next.py (run pick with a gate row, `continue`, and lean; several ids; open-only items unchanged; merge `then:` and exit 1 unchanged). Fails at base (forced no, no ids).

Diagrams: none (single component).

Open questions: none.

Overlap and lint: Depends on ENG-281, ENG-283, ENG-284, ENG-309, which clears all `sibling-overlap` warnings (they name manage.md, next.py, lean.md, drive-loop, and the drive-loop tests). The cost is that this high-priority fix waits behind ENG-309. If the owner wants it sooner, drop the dependency and the drive-loop header and test mentions, and accept a merge conflict with ENG-309. ticket-lint exits 0.

Choice to confirm: forcing on any answered item makes drive-loop rerun a pass that did not delete it. The loop's existing "two passes changed nothing" stop bounds that.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-322-next-py-surface-answered-board-items.md
risk: standard
questions: 0
