# ENG-127 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-127-rule-exceptions-designed-out-or-scripted.md

Chore, component agents, Risk standard, about 25 LOC of prose, Depends on ENG-126 (both add a bullet to `agents/ticket.md` Write). No dependency on ENG-122 or ENG-123: they edit the Subagents paragraph and Rebases, this edits the Batch gate step 2 simplify brief.

Covers issue #173's three edits: a new `agents/ticket.md` Write bullet (design out, or script it, else list and edit every statement); a new all-risk spec-gate item 17 after item 16, with the `agents/ticket.md` Lint range ("items 1 to 15") widened so `low` tickets cover it; and a simplify-brief clause in `commands/manage.md`. It also has a CHANGELOG entry and a doc check. Prose-only scenarios are given for the two behavior criteria.

Diagrams: none (single-component).
Open questions: none. Overlap: none with throwaway work.
Lint: `ticket-lint.py` exits 0 with no output.
The `low` self-check does not apply (standard risk).
