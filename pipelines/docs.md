# Pipeline: docs

A doc that is missing or no longer matches the code: a design doc, a README, an API reference, a
runbook. It needs no design or exit criterion: it goes from intake to a `Type: Docs` ticket, which
the docs agent writes in place of the implementer, then through the same gates as other standalone
work. Its ticket says `Milestone: none`, and its graph row `milestone=none criteria=none`.

Intake: `(docs)` items in `$FACTORY_DIR/BACKLOG.md`, filed by the owner, by init (an area with no
design doc), by retro's repo layer (a doc a proposal says is wrong), by discovery
(`pipelines/discovery.md`, scanner `docs`), or from the ticket agent's proposed docs item on a Bug
ticket (filed per `pipelines/standalone.md` `## ticket`, which also covers a re-spec).

| stage | agents | owner questions | drive |
|-------|--------|-----------------|-------|
| discover | discovery (`docs`) | none; its items get triage unless `discovery.autoFile` takes them | runs |
| ticket | ticket | the ticket's open questions | runs |
| delivery | the gates, with docs in place of implementer | per gate | runs |

`next` picks `run` while a `(docs)` item or a gate-eligible Docs row waits, as for standalone work.

## ticket

`run` step 0 does this with the standalone items: launch `code-factory:ticket` with the
item (Type Docs, Milestone `none`, Risk `low` unless the doc is one CONTEXT.md names as
authoritative for a contract, which makes it `standard`), add the row with the graph script
(`milestone=none criteria=none status=draft`, plus `dependsOn=<the ticket file's Depends on ids>` per Depends on below), and
remove the item from BACKLOG.md.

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
- Sibling paths: the launch prompt names only sibling tickets that got a row (a sibling reported too
  big or needing a design has its ticket file deleted and is not passed), so a later ticket can only
  name in `Depends on` a sibling that has a row.
- Depends on: after the ticket agent returns a ticket, before the row is added, run
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-deps.py" "$PROJECT_DIR/TASK-GRAPH.md" <ticket file>`. It
  adds to the ticket file's `Depends on` every row not yet `integrated`, `superseded`, or `discarded`
  (from an earlier pass too) whose ticket Scope, or open PR's changed files, shares a file with the
  ticket's Scope, and prints each addition. The row's `dependsOn` is the ticket file's `Depends on`
  after the call, so a sibling the agent named and an id the script added both land. Files listed in
  `REPO.md` `hubFiles` are skipped: their conflicts are mechanical and left to the rebase agent. The
  `sibling-overlap` lint stays as the check for what the script cannot see (a re-spec).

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
