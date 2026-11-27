# ENG-165 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-165-chore-type-mismatch.md

Chore, component agents, Risk standard, about 12 lines of prompt prose, Depends on none, Source GitHub issue #217.
Scope: one sentence in agents/ticket.md Write (Type bullet) telling the author to report a Chore mismatch with the correct Type instead of writing the ticket; one clause in agents/spec-gate.md Check (item 13 suggested) making it a gap naming the right Type; one CHANGELOG entry. Criteria are prose-end-state only, with no wording tests.

Decisions:
- The issue asks for a `mechanical` gap. The `mechanical` definition in spec-gate (a) to (c) does not cover a retype, which changes which gates run (acceptance-test skips Chores). The ticket therefore makes it an unmarked gap and leaves the definition unchanged. The owner can override.
- Non-overlapping with ENG-163: that ticket adds a bullet in the "Criteria hold" group; this one edits only the Type bullet. No dependency. Both Scope lines say so.
- Lint: first run flagged a missing invariant (State upgrades, via templates/ticket.md named in the searched list); added. Now exit 0, no warnings.
- Diagram: none required. Open questions: none. No scratch checkout used.
