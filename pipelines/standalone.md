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

`run` step 0 does this for every tagged item: launch `code-factory:ticket` with the
item (Type Bug for `(standalone bug)`, Chore for `(standalone chore)`; Milestone `none`; the Priority
the triage recommended, when it gave one), add the row with the graph script
(`milestone=none criteria=none status=draft`, plus `dependsOn=<sibling id>` per Depends on below), and
remove the item from BACKLOG.md. Route the ticket's open questions per Owner answers.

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
- Overlap found while exploring: when a ticket agent reports that its item overlaps a sibling item of
  the same pass, it writes no ticket; add no row for it, and relaunch it after the sibling's agent has
  finished, passing the sibling's ticket path. It stays in flight until the relaunch finishes.
- Depends on: when the ticket a later agent writes names a sibling in `Depends on`, add its row with
  `dependsOn=<sibling id>`. When that sibling ends with no row (reported as too big or needing a
  design, or relaunched for an overlap and not yet written), the later ticket was written against an
  end state that will not land: delete it and relaunch its agent once the sibling's outcome is known,
  so no row carries a `dependsOn` for an id that has no row.

When the ticket agent reports the item as over ~400 lines or needing a design, add no row: delete
the ticket file, remove the item's tag, and file its triage question recommending milestone.

## delivery

A standalone task never stacks, so a fix merges without waiting on feature review: it is `ready`
only when every `dependsOn` is `integrated`, its PR bases on the base branch, and a batch never mixes
standalone and milestone tasks. Chores wait on the chore budget (manage.md Graph).
