# ENG-201 implementer report (5)

- Ticket ENG-201, branch `eng-201-run-pass-lint-graph`, tip `4057bf95b51e692712fc1e08881aa7fe74e2fac0` (commit from the earlier interrupted run, verified against every criterion; nothing further needed).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-201-run-pass-lint-graph`. `checkout.sh task` reused it, tip unchanged; the checkout held no `origin/<branch>` ref, so the own-commit check is skipped.

## Files touched
- `scripts/run-pass.py`: new `lint_ticket` (passes `--graph`, logs `: warning: ` lines on exit 0); `on_ticket` checks report risk against the row before linting; Rework step uses `lint_ticket`.
- `tests/acceptance/test_run_pass.py`: `graph_lint` helper and 6 tests in `FakePluginCase`.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_run_pass.py`: 111 run, OK.
- `commands.unit`: 113 run, OK (36 skipped, discord.py absent).
- Invariants encoded: lint gets `--graph` after ticket and after Rework; warnings reach the pass log and never block; risk-change handoff wins over a lint error; a lint error with matching risk still hands off.
- No acceptance spec file added (the ticket's tests are in the existing acceptance file, run with `python3 -m unittest discover -s tests/acceptance -p test_run_pass.py`; result above). `commands.acceptanceSetup` is empty.
- Pre-existing tests edited: none.

## Doc claims
None added. No comments or docs were written.

## Pinned outputs
None.

## Bug regression
Base `bb6281739368fe183e7554e2343fb0f3b9814680` in scratch `regress-ENG-201`, with the branch's test file copied in. Command: `python3 -m unittest test_run_pass.FakePluginCase.<six new tests>` from `tests/acceptance`. Failed at the base:
- `test_lint_after_ticket_gets_graph` line 841 (returncode, the fake lint rejects the missing `--graph`)
- `test_lint_after_rework_gets_graph` line 850 (handoff not empty)
- `test_warning_after_ticket_is_logged` line 860
- `test_warning_after_rework_is_logged` line 870
- `test_ticket_risk_change_wins_over_lint_error` line 888 (error handoff instead of risk-change return)
- `test_ticket_lint_error_with_matching_risk_hands_off` passes at base, by design: it guards that the reorder does not drop a lint error.

Scratch removed.

## Mutation checks
`mutation-items.sh` line: `at 4057bf95b51e692712fc1e08881aa7fe74e2fac0 695e503f3310c380`. Re-run at the final tip gives the same hash. Breaks ran in the `mutate-ENG-201` scratch (clean tree, so no copy-in; no dependencies, codegen, or acceptanceSetup to provision). `tree-record.sh` before: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (empty status listing); after: same hash. Each break was reset after its run.

Lines below are `test_run_pass.py`. Breaks are in `scripts/run-pass.py` unless named.

| Item (test.py line) | Break | Failing line |
|---|---|---|
| 835 test, 841 returncode | drop `--graph` from the `lint_ticket` call | 841 |
| 842 re-specced log | rename the "re-specced; next pass gates it" log text | 842 |
| 844 test, 850 handoff empty | drop `--graph` | 850 |
| 849 Rework section written | rename the `## Rework` heading | 849 |
| 851 assertSet rework | Rework status cell `rework` -> `ready` | 851 (via `assertSet`, line 267) |
| 853 test, 860 returncode | drop `--graph` | 860 |
| 861 warning logged | `self.log(line)` -> `pass` | 861 |
| 862 other lines not logged | log every stdout line, not only `: warning: ` ones | 862 |
| 863 pass continues | rename the "re-specced" log text | 863 |
| 865 test, 870 warning logged | `self.log(line)` -> `pass` | 870 |
| 871 handoff empty | `lint_ticket` returns code 1 when output holds a warning | 871 |
| 872 assertSet rework | Rework status `rework` -> `ready` | 872 (via `assertSet`) |
| 874 test, 882 lint precondition (risk) | `scripts/ticket-lint.py`: disable the graph-row risk report | 882 |
| 883 lint precondition (Type) | `scripts/ticket-lint.py`: disable the Type report | 883 |
| 885 returncode 10 | risk-change branch returns without a handoff | 885 |
| 887 exactly one handoff | risk-change branch adds a second handoff | 887 |
| 888 risk-change text; rejected alternative (lint first, as base does) | swap: lint block before the risk check | 888 |
| 890 test, 896 returncode 10 | lint error branch disabled (`if False:`) | 896 |
| 898 error handoff text | `ticket-lint:` prefix -> `lint:` | 898 |

## Codegen, build, lint
Codegen and build are not set. Lint (`bash -n`, `py_compile`, shellcheck) passes with no output. `git status` is clean.

## Invariant check
Merging stays gated: unchanged, the lint still blocks a ticket on an error. Rules agree across agents: the driver now matches the manager's `--graph` calls. Plugin paths stay portable: only `self.script(...)` is used.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 4057bf95b51e692712fc1e08881aa7fe74e2fac0
