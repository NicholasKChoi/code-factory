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

`run` step 0 does this for every tagged item, in parallel: launch `code-factory:ticket` with the
item (Type Bug for `(standalone bug)`, Chore for `(standalone chore)`; Milestone `none`; the Priority
the triage recommended, when it gave one), add the row with the graph script
(`milestone=none criteria=none status=draft`), and remove the item from BACKLOG.md. Route the
ticket's open questions per Owner answers.

When the ticket agent reports the item as over ~400 lines or needing a design, add no row: delete
the ticket file, remove the item's tag, and file its triage question recommending milestone.

## delivery

A standalone task never stacks, so a fix merges without waiting on feature review: it is `ready`
only when every `dependsOn` is `integrated`, its PR bases on the base branch, and a batch never mixes
standalone and milestone tasks. Chores wait on the chore budget (manage.md Graph).
