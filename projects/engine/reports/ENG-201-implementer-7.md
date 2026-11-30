# ENG-201 implementer report 7 (rework 1)

Ticket ENG-201, branch `eng-201-run-pass-lint-graph`, tip `9c16c546fde7cc3d3d86fde7fbdf47dd3108c65a`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-201-run-pass-lint-graph`.

## Files touched
- `tests/acceptance/test_run_pass.py`: added `FakePluginCase.respec_written(self, risk="standard", **ticket)` (row draft, ticket file when given, spec-gate NEEDS_SPEC reply, ticket WRITTEN reply) and used it in the four tests that repeated the setup (`test_lint_after_ticket_gets_graph`, `test_warning_after_ticket_is_logged`, `test_ticket_risk_change_wins_over_lint_error`, `test_ticket_lint_error_with_matching_risk_hands_off`). All assertions kept. The helper passes `risk` to the ticket file as well as to the reply, so the risk-change test's file Risk still disagrees with the row.

The only review fix is the helper. The diff touches no production code.

## Tests
`python3 -m unittest test_run_pass` from `tests/acceptance`: 111 run, 0 failures. A first run failed 2 tests because the helper did not set the ticket file's Risk. I fixed that and the run above is the rerun.

## Doc claims
None added.

## Pinned outputs
None.

## Mutation checks
Line quoted: `at 9c16c546fde7cc3d3d86fde7fbdf47dd3108c65a a43fa718caeb9a86`. A re-run at the final tip gives the same hash.
The checks ran in the `mutate-ENG-201` scratch. The tree was clean and committed, so there was no copy-in, and no dependencies, codegen, or acceptanceSetup were needed.
`tree-record.sh` of the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing, and the two match. Each break was reset after its run, and the scratch was removed.

Lines are `tests/acceptance/test_run_pass.py`. Breaks are in `scripts/run-pass.py` unless noted. The `ticket-lint.py` breaks replace a statement with `pass`.

| Item | Break | Failing line |
|---|---|---|
| 842 test, 846 returncode | drop `--graph` from the `lint_ticket` call | 846 |
| 847 re-specced log | rename the "re-specced" log text | 847 |
| 849 test, 855 handoff empty | drop `--graph` | 855 |
| 854 Rework section written | `## Rework` head renamed | 854 |
| 856 assertSet rework | Rework status cell `rework` -> `ready` | 856 (via `assertSet`, line 267) |
| 858 test, 863 below, 864 warning logged | `self.log(line)` -> `pass` | 864 |
| 865 other lines not logged | log every stdout line (`if True:`) | 865 |
| 866 pass continues | rename the "re-specced" log text | 866 |
| 863 returncode | a warning makes `lint_ticket` return code 1 (the warning-blocks alternative) | 863 |
| 868 test, 873 warning logged | `self.log(line)` -> `pass` | 873 |
| 874 handoff empty | lint error branch also fires on any stdout (`or p.stdout`) | 874 |
| 875 assertSet rework | status cell `rework` -> `ready` | 875 (via `assertSet`, line 267) |
| 877 test, 882 lint precondition (risk) | `ticket-lint.py`: drop the graph-row risk report | 882 |
| 883 lint precondition (Type) | `ticket-lint.py`: drop the Type report | 883 |
| 885 returncode 10 | risk-change branch prints instead of adding a handoff | 885 |
| 887 exactly one handoff | risk-change branch adds a second handoff | 887 |
| 888 risk-change text; rejected alternative (lint first, as the base does) | disable the risk check so the lint runs first | 888 |
| 890 test, 893 returncode 10 | lint error branch disabled (`if False:`) | 893 |
| 895 error handoff text | `ticket-lint:` prefix -> `lint:` | 895 |

## Codegen, build, lint
Codegen and build are not set. Lint (`bash -n`, `py_compile`) passes. The run printed `lint-ok`; shellcheck was not run in this step. `git status` is clean after the commit.

## Invariant check
Unchanged from the prior pass, and the diff touches only the test file.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 9c16c546fde7cc3d3d86fde7fbdf47dd3108c65a
