# ENG-157 acceptance-test 13

Verdict: PASS. No tests added; no commit. Tip tested: cdc1fa8d58637356c6684d1d270cfe79facb57d1.

## Coverage review
The specs the diff adds (tests/acceptance/test_allow.py, ProxyRefusedTest and the result_text stub key in
tests/acceptance/test_drive_loop.py) already cover every boundary-observable criterion:
- exact 8-host set, repo and --user (test_with_network_writes_exactly_the_host_set)
- merge keeps entries, no duplicates, rerun zero domain line, rule line form kept
- wrong-typed sandbox / network / allowedDomains (null, string): non-zero, file byte-identical, no .tmp
- no flag: no sandbox key, no domain line; flags combine
- proxy-refused stop after one pass, stop line names allow.sh --with-network, rerun file exists, session count
- string outside the last result event (raw, tool result, assistant text, earlier result, after result,
  no result event) is retried once; pre-existing failure cases kept
Docs and CHANGELOG criteria are prompt/prose, not testable per CLAUDE.md. Nothing left uncovered, so I wrote nothing.

## Run
- `python3 -m unittest test_allow test_drive_loop test_allow_coverage test_task_clones_migration test_checkout`
  in tests/acceptance: 274 tests, OK (235 s). Harness ran (no acceptanceSetup configured).
- Lint equivalent: bash -n on scripts and migrations, py_compile, shellcheck -S warning on allow.sh and
  drive-loop.sh: all clean. Task checkout status clean.

## Mutation checks
None run: I added no tests, rows, or assertions. The five assertions named in Rework 1 belong to the
implementer's record (reports/ENG-157-implementer-11.md) and were not re-checked here.

## Failures
None. Criteria not expressible: docs/CHANGELOG wording (by rule).
