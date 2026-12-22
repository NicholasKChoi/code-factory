# ENG-288 re-spec 2

Fixed the one [mechanical] gap. Context said a bug the model exposes goes to BACKLOG.md, while Out of scope barred BACKLOG.md edits.

- I followed the design's port rule (design/M7.md line 211): the quirk is kept and filed in BACKLOG.md as a `[follow-up ENG-288]` item.
- I added Scope item 6, which has the implementer append one item per quirk and list each in the report. No quirk found means no BACKLOG.md edit.
- Context and Out of scope now use the same wording.
- No criterion changed.
- I appended a Re-spec 2 section.

ticket-lint printed no errors. It still warns that `run-command.py`, `serve.py` and `design/M7.md` are not at the base, which is expected for new files. It also gives `sibling-overlap` warnings, which round 4 already explained.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-288-port-serve.md
risk: standard
questions: 0
