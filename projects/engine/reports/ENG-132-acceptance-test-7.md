# ENG-132 acceptance-test 7

Verdict: PASS. Tip debb34920a13eb70378717622b0c05fcba098d61. No commit made: no tests written.

## Coverage
The implementer's `tests/acceptance/test_batch_risk.py` already covers every script criterion
(max over members with high at bottom/middle/top, low/standard rows, unknown-word fail-closed rows,
exit 2 on no args and odd count with empty stdout). The allow-rule criterion is covered by the
existing `test_allow_coverage.py`. Nothing left uncovered, so I wrote no further tests.

## Run
Full `python3 -m unittest discover -s tests/acceptance` in the task checkout: 571 tests, OK (242 s).
`commands.acceptanceSetup` is empty. Lint on the script and spec (bash -n, shellcheck, py_compile): ok.

## Mutation checks
Ran in scratch `mutate-ENG-132` of the task branch, `git checkout -- <file>` plus `git diff --exit-code`
after each break (all reset-ok). Provisioning: none needed (no dependencies, empty `acceptanceSetup`).
Each break was failed by the named assertion of the matching row:
- batch risk = last member's / first member's risk (`scripts/batch-risk.sh` max line): fails low+standard mix, high at bottom, high in middle, typo row. Stated choice "maximum, not first or last" is covered by these working alternatives.
- standard -> opus: fails "low and standard mix" and "all standard" on tech-lead line.
- low -> opus: fails "all low". high -> sonnet: fails the three high rows and typo row.
- high -> simplify none: fails the high rows. standard -> simplify run: fails standard rows.
- high member -> skip: fails high rows. standard member -> trim: fails standard rows and high rows with standard members.
- member output reversed (a working implementation): fails "all low" and mix rows on order.
- unknown word -> low / -> standard: fails all three unknown rows. Case-insensitive match (rejected alternative): fails "other case" row. Unknown exits 1: fails exit code in all three rows.
- warning removed / omits branch / omits word: fail the one-warning-line, " for <branch>;", and "'<word>'" assertions respectively.
- odd count accepted / no args accepted: fail the matching exit-2 row. Usage printed to stdout: fails empty-stdout assertion in both rows. Exit 1 instead of 2: fails both rows.
- Removing the rule from `scripts/allow.sh`: `test_allow_coverage` fails (1 failure of 15).
A first attempt at the order-reversal break errored on a shell bug (exit 1, wrong reason); it was redone cleanly as above.

Task checkout before/after: status listing empty both times; tracked-diff hash
e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 both times (match). Scratch removed; no processes started.

## Failures
None.

## Not expressible in this harness
The `commands/manage.md`, `init.md`, `upgrade.md`, docs prose criteria (checked by reading, per ticket).
