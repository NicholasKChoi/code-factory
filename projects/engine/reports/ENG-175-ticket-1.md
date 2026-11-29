# ENG-175 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-175-board-decided-so-far.md

Summary: Bug, component scripts, Milestone none, Priority medium, Risk standard, about 110 business-logic lines, no dependencies. It adds `scripts/decided.sh <PROJECT_DIR> <id>...`, which collects PROJECT.md `## Decisions` lines, the milestone design's `## Owner decisions` (milestone taken from the graph or archive row), and answered board items whose `blocks` names the id. `agents/research.md` calls it for each drafted item and puts up to 3 `Decided so far:` lines in the body. `templates/QUESTIONS.md` states the rule, and `allow.sh` plus the `init` and `upgrade` lists, `docs/guide.md`, and a new `tests/acceptance/test_decided.py` follow. Context gives the cause: the research step only says to check Decisions inside a budget, and the item shape has no slot for prior decisions.

Diagram: one flowchart (research agent, script, state files, item).

Open questions: none.

Notes:
- The answer log (ENG-174, bot/) has no ticket file yet, so I could not name its path or format. The ticket puts it out of scope as a later fourth source. Earlier answers are covered through answered board items and the routed Decisions and design lines. If you want the log read in this ticket, add `Depends on: ENG-174` and a source line after ENG-174 is written.
- The ticket names no migration: the item format is unchanged (body text only). Spec-gate may question that.
- Lint: only a `review-only` warning remains, on the criterion about `agents/research.md` and `templates/QUESTIONS.md` prose. It stands, because that text can't be run by a test.
- Overlap: ENG-179 (agents/ticket.md doc search) touches no shared file. ENG-176 and ENG-178 touch other scripts. The `allow.sh` header list and the `init` and `upgrade` lists are edited by any sibling that adds a script, so those hunks may conflict in text.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-175-board-decided-so-far.md
risk: standard
questions: 0
