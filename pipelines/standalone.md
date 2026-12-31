# Pipeline: standalone

A bug or chore outside any milestone. It needs no design, exit criterion, or planner: it goes from
intake to the ticket agent and through the same gates as milestone work. Its ticket says
`Milestone: none`, and its graph row `milestone=none criteria=none`.

Intake: `(standalone bug)` and `(standalone chore)` items in `$FACTORY_DIR/BACKLOG.md`, and a debug
CONFIRMED verdict (`debug.md`), which enters at `ticket` with the RCA as its source.

| stage | agents | owner questions | drive |
|-------|--------|-----------------|-------|
| discover | discovery (`standalone`; `discovery.md`) | none; its items get triage unless `discovery.autoFile` takes them | runs |
| ticket | ticket | the ticket's open questions | runs |
| delivery | the gates (manage.md Gate order) | per gate | runs |

`next` picks `run` while a tagged item or a gate-eligible standalone row waits, before a milestone's
next step.

## ticket

`scripts/run-pass.py` does this section itself, one item at a time (its header, stage 0). In a manager session,
`run` step 0 does it for every tagged item: launch `code-factory:ticket` with the
item (Type Bug for `(standalone bug)`, Chore for `(standalone chore)`; Milestone `none`; the Priority
the triage recommended, when it gave one), add the row with the graph script
(`milestone=none criteria=none status=draft`, plus `dependsOn=<the ticket file's Depends on ids>` per Depends on below), and
remove the item from BACKLOG.md. Route the ticket's open questions per Owner answers.

After a ticket agent returns for a Bug ticket (including the debug CONFIRMED launch and a re-spec),
judged by the Type in the ticket file it wrote, not the launch Type (a `(standalone chore)` item the
author retyped to Bug counts), file each `## Proposed docs item` in its report as a `(docs)`-tagged BACKLOG.md bullet per
`manage.md` Backlog intake, carrying the proposal's title, `file:symbol`, and claim. Intake's
`backlog.py match` call applies, so a proposal it matches to an open item files nothing.

Launch order: the ticket stage launches ticket agents in this order, not all together. This is the
exception to `manage.md`'s rule to launch parallel agents together in one message.

- Order: all standalone items first, then all docs items, each group in BACKLOG.md order.
- Same file: decide it from the files each item names. An item whose files overlap a file named by an
  item ahead of it launches only after that item's ticket agent has finished, and its launch prompt
  names the ticket path(s) already written for that file.
- Disjoint files: items whose named files share nothing with any item still in flight launch in
  parallel.
- No file named: the item launches only after every item ahead of it has finished, and every item
  behind it waits for it, whether or not that later item names a file.
- Sibling paths: the launch prompt names only sibling tickets that got a row (a sibling whose ticket
  agent returned `verdict: NEEDS_DESIGN` has its ticket file deleted and is not passed), so a later ticket can only
  name in `Depends on` a sibling that has a row.
- Depends on: after the ticket agent returns a ticket, before the row is added, run
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-deps.py" "$PROJECT_DIR/TASK-GRAPH.md" <ticket file>`. It
  adds to the ticket file's `Depends on` every row not yet `integrated`, `superseded`, or `discarded`
  (from an earlier pass too) whose ticket Scope, or open PR's changed files, shares a file with the
  ticket's Scope, and prints each addition. The row's `dependsOn` is the ticket file's `Depends on`
  after the call, so a sibling the agent named and an id the script added both land. Files listed in
  `REPO.md` `hubFiles` are skipped: their conflicts are mechanical and left to the rebase agent. The
  `sibling-overlap` lint stays as the check for what the script cannot see (a re-spec).

When the ticket agent returns `verdict: NEEDS_DESIGN`, add no row: delete the ticket file, remove
the item's tag, and file its triage question recommending milestone.

## delivery

A standalone task never stacks, so a fix merges without waiting on feature review: it is `ready`
only when every `dependsOn` is `integrated`, its PR bases on the base branch, and a batch never mixes
standalone and milestone tasks. Chores wait on the chore budget (manage.md Graph).
