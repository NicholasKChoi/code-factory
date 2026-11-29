# ENG-155 spec-gate 10

Ticket: tickets/ENG-155-manage-driver-handoff-and-guide.md (risk high, re-spec 4). Base origin/main. ticket-lint (--graph, --spec): exit 0, no errors or warnings. Read at origin/main: scripts/run-pass.py (add_handoff call sites, write_handoff, on_tech_lead, ci_wait, record_pr), scripts/graph.sh, scripts/allow.sh, commands/manage.md section anchors, commands/upgrade.md and init.md lists, docs/guide.md rows. Checked the gate 8 gap against the new `route` subcommand.

## Checked and fine

- Gate 8's untested-hotspot gap is closed. `driver-handoff.py route` moves the `ci`/`auto-merge` liveness check and the `state` row-status decision into tested code, with table criteria for a live PR, MERGED, CLOSED, a row off `in_review`, and an `openPRs` with no entry for the PR. Exits 1, 2, and 4 are tested, and the files are byte-identical after every case. The `done` ordering is named as prose and bounded by the `done` idempotence test and the `route` retire cases.
- The ticket's source facts match run-pass.py. `ci`/`auto-merge` lines are written with a single task id (`rid`), so `route` finds a graph row. `record_pr` keys `openPRs` by PR number. `graph.sh get <id>` exists. The `drive-cost.py`, `test_lock.py`, and `fixture.py` exemplars exist.
- Diagrams, On merge, Unverified assumptions, Invariants, Open questions (none), and the Risk of `high` are right. No other open task overlaps these files.
- Existing tests: nothing pins the guide, the Rework section form, or manage.md Load state.

## Notes (non-blocking)

- `route` exits 2 for a PR state given on any kind other than `ci`/`auto-merge`. The criterion tests only the `return` case. Add a `state` or `error` row if cheap.
- Gate 8 note carried over: the `ci` line's non-green word is not trusted. The ticket now says the CI wait runs again, so the old note is superseded.

## Verdict
verdict: READY
