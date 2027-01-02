# Stage: discover

The first stage of the docs, standalone, and milestone pipelines: a scheduled scan that finds work
nobody filed and adds it to `$FACTORY_DIR/BACKLOG.md`. It never makes tickets or changes code; what
it files goes through Backlog intake (manage.md) like any other item.

| scanner | pipeline | looks at | files | default interval |
|---------|----------|----------|-------|------------------|
| `docs` | docs | merges since its last run, against CONTEXT.md Design docs and the docs that cover the changed paths | `(docs)` items | `24h` |
| `standalone` | standalone, debug | base-branch CI, open GitHub issues by authors with write access, dependency alerts, new TODO/FIXME/HACK in merged diffs, lint or type warnings | untagged items with a recommendation | `24h` |
| `milestone` | milestone | the product (every PROJECT.md purpose, MILESTONES.md, CONTEXT.md, the code repo's README) against its field: comparable products, standards, user expectations, trends | untagged items | `7d` |

Each scanner runs at most once per its interval (`REPO.md` `discovery.<scanner>`; `""` turns it off),
and `docs` only when the base branch moved since its last run. `standalone` is also due as soon as an
open GitHub issue by an author with write access is numbered above its `issue` watermark (an issue by
anyone else never makes it due), so the next drive-loop start picks up a new
issue. The scanner keeps the watermark below the first issue it did not report, so
issues `maxItems` held back make it due again and the backlog of issues drains a few per run. Scanners share one schedule per repo,
whichever project runs them, recorded in `$FACTORY_DIR/discovery.json`:

Each is its own call, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/discovery.py" <subcommand> ...`:

```
due $FACTORY_DIR                         # prints each due scanner; exit 0 when any is due, 1 when none
base $FACTORY_DIR                        # prints the local origin/<baseBranch> SHA, no fetch; exit 1 when none resolves
record $FACTORY_DIR <scanner> [--sha <rev>] [key=value ...]   # stamps the run time and <rev>'s full SHA (default: the current base), plus watermarks
uncovered $FACTORY_DIR [<above>]           # open issues above <above> by authors with write access that no backlog line, ticket, or board item names; stderr counts the others
```

## Mode: `discover [<scanner>]`

`next` picks it when `discovery.py due` exits 0, except in a `drive-loop.py` session: the loop runs due
scanners at its start, in one `discover` session, and its passes never pick it. With a scanner
named, run only that one, due or not.

1. Capture the base SHA once with `discovery.py base $FACTORY_DIR`, before launching any scanner (when
   it exits 1, skip `--sha` in step 3). Scanners are not given it and keep reading the moving
   `origin/<baseBranch>`. A scanner that reads past the captured SHA is safe: the stamp is then only an
   earlier bound, so the next `docs` run rescans the overlap and never skips a commit. Stamping the
   ref as read at record time would skip commits that landed while the scanner ran.
   Launch one `code-factory:discovery` per due scanner, in parallel, each with `FACTORY_DIR`, your
   `PROJECT_DIR` (the lint-drift check makes its scratch under it), its scanner, its `discovery.json`
   entry (last run, base SHA, watermarks), `REPO.md` `discovery.maxItems` (default 5 when unset;
   `none` or `0` passes as `none`, no cap), `askSlots` (the project's `$B free` when `questionBoard`
   is true, else `none`) with the `autoFile` lists, so the scanner returns at most `askSlots` items
   that would get a triage question, and its report path
   `$FACTORY_DIR/discovery/<scanner>-<date>-<n>.md` (repo-level, like the backlog). The milestone scanner takes the
   `questionResearch` model (`opus` at `high`, else `sonnet`); the others use the agent's frontmatter
   model.
2. For each item a scanner returns, skip it when its confidence is `low` (it stays in the report), or
   when it matches an existing item. With a `PROJECT_DIR`, run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py" match "$PROJECT_DIR" '<item text>'` (manage.md
   Backlog intake) and skip on a `match` line; on exit 2, file the item and log an `issue:` line. With no
   `PROJECT_DIR` (init's First runs), never call the script: no project exists, so compare the item with
   the BACKLOG.md bullets by hand under the match rule in the header of `${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py`, in order,
   against BACKLOG.md as this step appends to it, so two scanners returning the same item file it once.
   Otherwise append it to BACKLOG.md with its source (`discovery <scanner> <date>, <confidence>`)
   and evidence. An item from a GitHub issue keeps `GitHub issue #<n>` in its bullet:
   `discovery.py uncovered` reads that to know the issue is filed, and the ticket's Source carries it
   on (ticket template). An item whose confidence `REPO.md` `discovery.autoFile.<scanner>` lists goes in
   with its recommended tag (`Priority: <p>` after a standalone tag), so its pipeline pulls it
   without a question; log `discovery-auto: <title> -> <tag> (<confidence>)`. Absent `autoFile`
   means `docs: [high, standard]`, `standalone: [high]`, `milestone: []`. An item any scanner
   recommends for the `milestone` pipeline (an issue proposing new behavior, say) is checked against
   `autoFile.milestone`, not its own scanner's list. The rest go in untagged, with the scanner's
   recommendation, so the triage question carries it.
3. `discovery.py record $FACTORY_DIR <scanner> --sha <the SHA from step 1> <watermarks the scanner reported>`, for each scanner that
   returned a report, including one that found nothing. A scanner that failed is not recorded, so
   it stays due: the next pass that picks `discover` retries it, or in a drive loop the next loop
   start.
4. Run backlog intake now, in this pass (manage.md Backlog intake): it covers the new untagged items
   and the backlog's older ones, so the new ones reach the board the same pass. Auto-filed items
   need no question.
5. Commit (`code-factory: discover <scanners>`). The final summary lists every auto-filed item with
   its tag and confidence, so the owner sees what went in unasked; untagging or deleting the bullet
   before its pipeline pulls it takes it back.

**First runs** happen outside a drive: `/code-factory:init` runs `docs` and `standalone` once it has
written REPO.md, as a baseline of the repo as it stands, and the milestone pipeline's stage `project`
runs `milestone` once the interview has said what the product is for. Each follows steps 1 to 3 here, and step 4 once a board exists;
the scanner gets no last run, so it covers the whole repo instead of a window. Init's runs come
before any project exists and pass no `PROJECT_DIR`, so the `standalone` scanner skips its lint-drift
check and says so in its report.

Milestone items add scope, so `triage.auto` never tags them; only `autoFile.milestone` can, and it
defaults to none. A `(milestone)` item starts the next milestone once the last one has closed and
`retro-gather.py trigger` no longer prints `retro: yes` for it (manage.md Mode: `next`), so `autoFile.milestone: [high]` lets a high-confidence idea
start one with no triage question. It still reaches the owner: stage 0 files the drafted criteria
for confirmation before any design or ticket work. Each milestone item links the scanner's report, which holds the landscape and
the case for it.
