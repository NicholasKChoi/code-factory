# ENG-195 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-195-retro-due-check.md

Summary: Bug, standalone, component scripts, Risk high (changes the order and decision of the retro trigger in manage.md next step 2 and the Handoffs clearing; adjacent invariants: Rules agree across agents, Merging stays gated, Plugin paths stay portable). About 140 LOC. Depends on none. GitHub issue #259 is in Source.

Fix: a new `retro-gather.sh due <PROJECT_DIR> <milestone>` subcommand decides "retro due" by state-branch commit order (the milestone's newest `integrated` transition in TASK-GRAPH.md history against `retro.sha`), with a date fallback only when `retro.sha` is absent. The two retro triggers in manage.md next step 2 and the retro-handoff clearing in Handoffs both call it, so they cannot disagree. The `stateSha` problem is fixed with a reader alias (`stateSha` read as `sha`, `record` writes `sha` and drops `stateSha`). That is not a format change, so there is no migration.

Criteria cover: same-day retro and close, `record` advancing the sha (equal-sha case), the newest of several rows, archived rows read from history, the date fallback, the `stateSha` alias with its precedence and rejection of other keys, an unresolvable sha exiting 1, a prose-scenario criterion for the manager text, and agreement across all statements of the rule.

Diagram: one Mermaid flowchart (the script, its checkpoint and graph inputs, and its two callers).

Open questions: none. I picked the alias over a migration (the issue offered both) because it needs no state bump.

Overlap:
- ENG-190 edits manage.md Mode babysit and Auto-merge. ENG-194 edits the Rework and re-spec lint calls in manage.md. Neither touches the next step 2 or Handoffs sections, so I set no dependency. ENG-194's `sibling-overlap` warning is file-level and will probably fire on manage.md once it lands; that is a standing warning to explain, not a conflict.
- No ticket removes or replaces the code this one changes.

Checks: ticket-lint with `--graph` and `--spec` exits 0 after I added "Plugin paths stay portable" to Invariants. No criterion names a search or count command. The Spec check (items 1 to 15, 17) does not apply, because the ticket is `high`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-195-retro-due-check.md
risk: high
questions: 0
