# ENG-293 ticket report 3 (re-spec 1)

File: `projects/engine/tickets/ENG-293-port-discovery.md`

Re-spec for the one `[mechanical]` gap in spec-gate-2: `ticket-lint` read `discovery.py` and `code-repo.py` as missing paths. I applied the stated fix and searched for the same pattern across the ticket.

- Item 1's `{script}` bullet now says `discovery.py` is the new file item 2 creates.
- Item 3's `drive-loop.sh` bullet and Prompts bullet now say the same. The `drive-loop.sh` bullet was not in the gate's list. Lint found it on its next run.
- Item 3's Tests bullet says `code-repo.py` comes from ENG-269 (in Depends on) and `discovery.py` from item 2.
- I appended `## Re-spec 1 - 2026-12-22` and tagged the changed lines `(respec 1)`.
- No behavior, criterion, or risk changed. The lint is clean apart from `sibling-overlap` warnings. The gate already judged those to be textual-merge overlaps on different lines, needing a rebase and no Scope change. No Depends-on edit.
- No diagram is needed, and there are no open questions.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-293-port-discovery.md
risk: standard
questions: 0
