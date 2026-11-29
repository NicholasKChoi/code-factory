# ENG-155 ticket 9 (re-spec 4)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-155-manage-driver-handoff-and-guide.md

## Summary

"Route the driver handoff in the manager and document the driver". Component commands, M4, risk high, about 260 LOC (was 200), depends on ENG-154 (integrated). I folded in the one spec-gate 8 gap (item 16, untested hotspots). The liveness, `state`-routing, and per-kind decisions now live in a new read-only `driver-handoff.py route <PROJECT_DIR> <key> [<pr state>]` subcommand. It prints `route: <key> <kind>[ #<n>]`, `relaunch: <key> <id>`, or `retire: <key> <reason>`. It reads the row status through `graph.sh get` and reads `checkpoint.json` `openPRs`. The PR state comes from the manager's `gh pr view` call. Exits: 0 printed, 1 no line, 2 usage, 4 read, parse, or no-row failure.

Changes to the ticket:
- **Scope 1** adds `route` and the reused-key `done` header sentence.
- **Scope 2** notes that the one allow rule covers all three subcommands.
- **Scope 3:**
  - manage.md calls `route` after `gh pr view` and acts on its output without restating the checks.
  - A live `ci` line runs Mode `babysit` with its CI wait again on the current head.
  - The `done` timing against launches is named as prose. The `route` retire tests and the `done` idempotence tests bound a wrong order.
- **Criteria** tagged `(respec 4)`:
  - a `route` `state` table;
  - a `ci`/`auto-merge` liveness table: live, merged, closed, row moved on, and an absent `openPRs` entry;
  - a `route` exits criterion that also checks no file changes;
  - a manage.md call-site criterion;
  - a `done`-timing criterion that says what a test sees;
  - a reused-key `done` test.
- **Diagrams**: both updated. The flowchart now has the `route` read and the graph/checkpoint inputs. The read/act/record diagram now routes on `route`'s output.

Spec-gate 8 non-blocking notes:
- "Header and test that `done` removes a reused-key line": folded in.
- "A `ci` line's non-green word goes straight to the babysitter without repeating the CI wait": not adopted. It contradicts Re-spec 3's repeat-safety reasoning, which counts on the CI wait judging the current head. Scope now says outright that the wait runs again and why.

Diagrams: crosses-components flowchart; read/act/record flowchart of the load sequence.

Open questions: none.

Overlap: none. ENG-150 to ENG-154 and ENG-160 are integrated, and no open ticket touches these files.

Branch work at f98572e still stands: `list`, `done`, their tests, allow lists, guide, template, Rework in place, Mode `drive`/`status`. The rework adds `route` and its tests, and rewrites manage.md Driver handoff to Re-spec 3 and 4.

Lint: ticket-lint with `--graph` and `--spec` against origin/main exited 0 with no errors or warnings. The ticket is `high` risk, so the self-check items are left to spec-gate. The item 2/11/17 searches (tests, docs, rule statements) found nothing new: `route` sits under the same allow rule, `test_allow_coverage.py` covers the new manage.md call, and no test or doc names the subcommand.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-155-manage-driver-handoff-and-guide.md
risk: high
questions: 0
