# Pipeline: docs

A doc that is missing or no longer matches the code: a design doc, a README, an API reference, a
runbook. It needs no design or exit criterion: it goes from intake to a `Type: Docs` ticket, which
the docs agent writes in place of the implementer, then through the same gates as other standalone
work. Its ticket says `Milestone: none`, and its graph row `milestone=none criteria=none`.

Intake: `(docs)` items in `$FACTORY_DIR/BACKLOG.md`, filed by the owner, by init (an area with no
design doc), by retro's repo layer (a doc a proposal says is wrong), or by discovery
(`pipelines/discovery.md`, scanner `docs`).

| stage | agents | owner questions | drive |
|-------|--------|-----------------|-------|
| discover | discovery (`docs`) | none; its items get triage unless `discovery.autoFile` takes them | runs |
| ticket | ticket | the ticket's open questions | runs |
| delivery | the gates, with docs in place of implementer | per gate | runs |

`next` picks `run` while a `(docs)` item or a gate-eligible Docs row waits, as for standalone work.

## ticket

`run` step 0 does this with the standalone items, in parallel: launch `code-factory:ticket` with the
item (Type Docs, Milestone `none`, Risk `low` unless the doc is one CONTEXT.md names as
authoritative for a contract, which makes it `standard`), add the row with the graph script
(`milestone=none criteria=none status=draft`), and remove the item from BACKLOG.md.

A docs ticket names each doc it touches and, for each, the code it describes (`file:symbol`) and
the claims that are wrong or missing. When the item turns out to need a decision no code states
(what a contract should be, not what it is), add no row: delete the ticket file, remove the tag, and
file its triage question recommending milestone.

## delivery

The same as standalone delivery (`standalone.md`): never stacked, based on the base branch, never
batched with milestone tasks, and waiting on the chore budget (manage.md Graph). At the
implementer gate, launch `code-factory:docs` instead of `code-factory:implementer`. acceptance-test
and simplify skip (docs only); review runs its Docs check: every changed sentence is true of the
code at the branch tip.
