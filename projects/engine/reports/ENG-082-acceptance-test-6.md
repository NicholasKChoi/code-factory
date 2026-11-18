# ENG-082 acceptance-test 6

Branch eng-082-graph-rework-guard, tip 75c99dc. Verdict: PASS. No tests added; the implementer's cases in tests/acceptance/test_graph.py already cover the criteria. No commit made (tree clean).

## Run
`python3 -m unittest discover -s tests/acceptance`: 370 tests, OK (harness ran). Lint-equivalent (bash -n, shellcheck -S warning on graph.sh, py_compile of test_graph.py): clean.

## Criteria coverage
- Unticked item in last Rework passes: test_set_rework_checks_the_last_history_section ("unticked item", "indented unticked item").
- Refused with id on stderr and graph byte-identical: no history section, all ticked, empty ticket cell, missing file (same table plus test_set_rework_refused_without_a_ticket_file).
- Re-spec after ticked Rework passes: "re-spec after ticked rework".
- Fences, bare heading, last-section-only: the fence, bare-heading, ticked-then-unticked and unticked-then-ticked rows.
- Other sets, other statuses: test_rework_guard_leaves_other_sets_alone, plus existing add/list/get/archive tests.
- Doc criteria: the usage header states the refusal. manage.md step 2, the re-spec sentence and the babysit ESCALATE (now `## Rework N`) are updated. The remaining bare `## Rework` mentions in agents/retro.md, implementer.md, ticket.md and docs.md are readers, not append instructions.

## Mutation checks
Each break was made in scripts/graph.sh, test_graph.py rerun, then the file restored. `git diff --exit-code` was clean afterwards. Every break was killed by the named case, not a setup error.
- Drop `fence { next }`: fails the "only a fenced Rework", "fenced Rework after a ticked one", "fenced Re-spec after a ticked rework" and "unticked box only in a fence" rows.
- Drop the fence open/close toggle: fails the same fenced rows.
- Fence closes on any marker kind: fails "other fence marker inside a fence".
- Remove the empty-ticket check: fails test_set_rework_refused_without_a_ticket_file [T-1].
- Remove the missing-file check: fails the same test [T-2].
- Refuse Re-spec (`open) ;;`): fails "re-spec after ticked rework".
- Drop the `inside &&` guard: fails "unticked box under a later non-history section".
- Non-history heading keeps `inside`: fails the same row.
- Bare `## Rework` counts: fails "bare Rework heading".
- Indentation not allowed: fails "indented unticked item".
- Guard applied to every set: fails test_rework_guard_leaves_other_sets_alone and two existing set/archive tests.
- Accept the ticked state: fails "every box ticked", "unticked earlier then ticked later" and the fenced rows.
- A new Rework heading no longer resets the state: fails "unticked earlier then ticked later".
- Remove the id from the no-ticket-cell message: fails test_set_rework_refused_without_a_ticket_file [T-1].

Not individually mutated: the `ticked earlier then unticked later` pass row has no dedicated break. The "no history section" row is covered by the same refusal branch as "ticked accepted".

## Failures
None. Criteria not expressible in this harness: none.
