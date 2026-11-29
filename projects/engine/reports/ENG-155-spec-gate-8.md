# ENG-155 spec-gate 8

Ticket: tickets/ENG-155-manage-driver-handoff-and-guide.md (risk high, re-spec 3). Base origin/main. ticket-lint (--graph, --spec): exit 0, no errors or warnings. Read at origin/main: scripts/run-pass.py (handoff writer, prepare_impl, run_group, finish, ci_wait, on_tech_lead), scripts/allow.sh, commands/upgrade.md Permissions check, commands/manage.md, docs/guide.md, and the unit and acceptance tests that mention run-pass.py, verdict.py, drive once, or the Fresh-session loop.

## Checked and fine

- Handoff grammar, kinds, agent set, and the `ci` / `auto-merge` / `state` writers match run-pass.py (`add_handoff`, `write_handoff`, `ci_wait` writes `ci` with agent babysitter and word the exit, `on_tech_lead` writes `auto-merge` with why `#<n>`, `on_suite` sets `needs_spec` before the `return` line).
- The usage-limit `state` / `in_progress` case is real: `prepare_impl` sets `in_progress` before the launch that `run_group` or `finish` then skips. The relaunch-on-recorded-branch routing closes it.
- Existing tests: nothing pins the Rework section form, manage.md Load state, or the guide. `test_allow.py` and `test_allow_coverage.py` need no edit beyond the new rule. No other open task in TASK-GRAPH touches the same files (ENG-150 to ENG-154 and ENG-160 are integrated).
- Diagrams present, Risk `high` is right, On merge is well formed, Open questions none.

## Notes (non-blocking)

- State in manage.md that a `ci` line's non-green `ci-wait.sh` word goes straight to the babysitter without repeating the CI wait (carried from gate 4).
- Say in the script header that `done` also removes a reused-key line that `list` reports as malformed, and test it.

## Spec gaps

- Acceptance criteria, item 16 (untested hotspots, high risk) - three decisions that sit where a defect does the most damage have only reviewer-read criteria: (a) the `ci` / `auto-merge` liveness check (row `in_review`, `openPRs` holds `<n>`, `gh pr view` reports `OPEN`), whose wrong answer routes an Auto-merge, a merge a revert does not undo, onto a merged, closed, or moved-on PR; (b) the `done` timing per kind (before any launch, after the state change, after the implementer return is routed), whose wrong order loses a line or repeats a launch; (c) the `state` routing on the row's status (relaunch only while `in_progress`). The criteria for them read "manage.md ... states ... checks ..." and are met by a reviewer reading prose, and no test fails when the logic breaks. A reviewer or tech-lead has no test to hold, so tech-lead returns NEEDS_SPEC for an untested hotspot - proposed fix: move the decisions that are mechanical into `driver-handoff.py` and test them. Add a read-only subcommand (for example `driver-handoff.py route <PROJECT_DIR> <key>`, or a `live` check taking the graph row status, the `openPRs` keys, and the `gh pr view` state) that prints for a line whether it is `retire-now` (a `state` line on a row not `in_progress`, or a `ci` / `auto-merge` line failing liveness) or `route`, with a table test (a live PR, a merged PR, a closed PR, a row moved off `in_review`, an absent `openPRs` entry, a `state` row `in_progress` and not), so manage.md calls it instead of stating the rule in prose. Add the allow-list and manage.md call-site edits that follows. For (b) the order of `done` against a launch cannot be tested in prose, so state in the ticket which part stays prose and name the script's idempotence tests (rerun-safety criterion) as the test that bounds a wrong order, and let each such criterion say what a test sees (a second `done` is a no-op, a stale line is retired without routing) in place of a reader's reading.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
