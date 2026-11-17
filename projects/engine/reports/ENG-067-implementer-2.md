# ENG-067 implementer report 2 (rework 1)

- Branch eng-067-standalone-ticket-stage-same-file-serial, tip 29499afaad08fdc00c79260b7081770c1d65c2e8 (previous d343a1e), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-067-standalone-ticket-stage-same-file-serial. Base origin/main 17d7a1f. Not pushed.
- Own-commit check: skipped (checkout had no origin/<branch> ref); tip unchanged by checkout.sh (reused d343a1e).

## Files touched
- pipelines/standalone.md, pipelines/docs.md: removed the "Overlap found while exploring" bullet; replaced the Depends-on tail with the "Sibling paths" bullet (launch prompt names only siblings that got a row; a later ticket can only name a sibling with a row); Depends-on bullet is now its first sentence only.
- agents/ticket.md: removed the Explore-first unnamed-sibling overlap bullet and the Report-back sentence about it. Sibling-read paragraph and Write sentence kept.
- CHANGELOG.md: removed the clause about a ticket agent finding an unnamed sibling overlap and being relaunched. Whole Unreleased entry reread against the full branch diff: it states standalone-then-docs order, same-file serialization with the earlier ticket's path, no-file barrier, `dependsOn` on a named sibling, and the four files; each matches the pipeline files, manage.md (step 0 and the parallel-launch exception), and ticket.md.
- Ticket file: Rework 1 boxes ticked.

## Tests
Prose only; no runnable code, no tests, no codegen/build. Lint (`commands.lint`) and unit cover scripts/bot only and were not run, since no script changed. Grep of commands/, pipelines/, agents/, references/ for relaunch/overlap/same-pass wording: no remaining statement of an agent-detected overlap or overlap relaunch (manage.md:670 relaunch is the lint format fix, unrelated).

## Prose-only Bug/prose record
Base (17d7a1f) pipelines/standalone.md:21: "`run` step 0 does this for every tagged item, in parallel". Changed: step 0 follows a Launch order list; same-file items launch after the earlier agent finishes with its ticket path, disjoint in parallel, no-file item is a barrier.

## Doc claims
- "Sibling paths: the launch prompt names only sibling tickets that got a row (a sibling reported too big or needing a design has its ticket file deleted and is not passed), so a later ticket can only name in `Depends on` a sibling that has a row." (standalone.md, docs.md Launch order); backed by the existing too-big paragraph that deletes the ticket file and adds no row.

## Invariant check
Rules agree across agents: standalone.md, docs.md, manage.md, ticket.md, CHANGELOG agree; no doc has a ticket agent detect/report sibling overlap or the manager relaunch for one.

## Out-of-scope findings
None. Unverified assumptions added: none.

Status: needs_review
