# ENG-035 ticket author report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-035-close-issue-discarded-sibling.md`

Summary: Bug, component agents, Milestone none, Priority low, Risk standard (adjacent invariant "Rules agree across agents"; no criticalPaths hit). About 10 LOC of prompt text in `agents/tech-lead.md` ("PR body", Issue line) plus a CHANGELOG line. Depends on: none. Cause: the Issue line scans all tickets "whatever its status", and ticket files carry no status, so a discarded or superseded sibling that depends on the shipping ticket forces `Refs`. Fix: drop `discarded`/`superseded` tickets from the compared set (status read from the graph row, then ARCHIVE.md), keep live siblings' behavior and the highest-id tiebreak. Criteria cover the bug case, the unchanged live-sibling case, doc agreement (grep found only the one "whatever its status" statement, in tech-lead.md), no ticket ids in PR bodies, CHANGELOG.

Diagrams: none (single-component). Open questions: none. Overlap with open tickets: none (ENG-027 is integrated or in PR; this edits its text).

Notes: Source is the BACKLOG item text, with no GitHub issue named. Edges through a dropped ticket are stated as not followed; the implementer may flag if that reads wrong. Size is well under 400 lines. ticket-lint passes. No scratch checkout was made.
