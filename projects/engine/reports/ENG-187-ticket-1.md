# ENG-187 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-187-deny-background-agent-launches-in-drive-pass.md

Bug, component scripts, standard risk, about 70 LOC, Depends on ENG-186. Adds `scripts/agent-foreground-guard.sh`, a PreToolUse hook on the `Agent` tool that denies any launch whose `run_in_background` is not explicitly false (covers the 2 "unset" calls in issue #240), for every subagent_type, failing open on bad input. `drive-loop.sh` registers it in the same `--settings` hooks block ENG-186 builds (session and script-driver args). Docs fixed: manage.md Files, docs/guide.md drive loop paragraph. Tests: new acceptance test plus the drive-loop tests ENG-186 already edits.

Overlap with ENG-186: ENG-187 depends on it and extends its `--settings` plumbing rather than its script. Scopes are disjoint: ENG-186 owns `agent-cap-guard.sh` (start-of-unit agents only, cap logic); ENG-187 owns a separate script (all agents, foreground rule). Both edit the settings assembly in `drive-loop.sh` and the same drive-loop tests, hence the dependency.

Diagram: a flowchart (crosses loop, session, hooks). Open questions: none. Issue #240 options 2 (kill on result event) and 3 (issue line on background start) are out of scope; the existing `unfinished_agents` issue line stays.

Lint (`ticket-lint.py --spec`): no errors or warnings. No docs-only proposal needed (Docs line names existing docs). No scratch checkout made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-187-deny-background-agent-launches-in-drive-pass.md
risk: standard
questions: 0
