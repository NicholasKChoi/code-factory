# ENG-108 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-108-checks-evidence-always-waits.md

## Summary

ENG-108 "checks-evidence.sh always waits on CI, whatever babysit is" (Bug, component scripts, Milestone none,
~30 business LOC, no dependencies, Source GitHub issue #151 and Q115). Re-spec 1 folds in spec-gate-2's gaps:

- Risk is now `high`. The change alters the cross-component contract of `checks-evidence.sh` that the
  manage.md open-PR pass and `merge.sh` `CLASSES` depend on, and it changes the Auto-merge decision.
- AC5 now reads: the header lists the arguments and the exit codes, names no `babysit` argument and no exit 3,
  and still states the `#<pr> babysit: GREEN at <head>` run-log line it accepts. Tagged `(respec 1)`. At the
  base, the header writes this line with `<current head>`.
- Item 16 hotspots:
  - qualifying only on ci-wait exit 0 or on a GREEN at a matching head is covered by AC1 and AC2;
  - the pin, and a decline line that never matches it, is covered by AC3;
  - the old shape failing closed with exit 2 and no gh call, with `true`/`false` never read as the bound, is
    covered by AC4;
  - the bound and leftover processes are covered by a new explicit `(respec 1)` criterion. I did not leave
    this one to AC7. It names the existing `test_7_checks_pending_at_the_bound_exit_124_and_leave_no_process`,
    which I verified at origin/main.
- On merge: update the `babysit` comment in the state dir's `REPO.md`, which still says "false leaves CI on
  open PRs entirely to humans", to the new template wording. It is a comment only, so no migration.
- I appended a `## Re-spec 1 - 2026-11-18` section. There is no branch work to keep.

## Lint

ticket-lint exits 1 with one error:
`risk: Risk 'high' disagrees with the graph row ('standard')`. The manager has to update the TASK-GRAPH.md
risk column for ENG-108. Per instructions I did not edit it. There are no other errors or warnings.

Spec-gate items 1-15 self-check: skipped, because the ticket is `high` and spec-gate runs on it.

## Diagrams

None: "Single-component change outside the core control loop; no diagram required" (unchanged).

## Open questions

none

## Overlap

None with open tickets. Spec-gate-2 confirmed this.

## Checkouts

No scratch checkout was made.
