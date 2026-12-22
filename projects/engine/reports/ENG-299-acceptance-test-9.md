# ENG-299 acceptance-test

## Tests written

None. The diff's own specs already cover every criterion observable through the script, gate, and fast-path boundaries, so I added no duplicates:

- `tests/acceptance/test_batch_risk.py`: output blocks, usage exit 2 naming `batch-risk.py`, shebang, docstring, no exec bit, runs under `python3`.
- `tests/acceptance/test_batch_risk_model.py` with `models/batch-risk.json`: rank cases, unknown words, `-h` and `--help`, no-file-left, `.sh` gone and `.py` present.
- `tests/acceptance/test_gate.py`: failing stub, and the unknown-word warning `issue:` line, both naming `batch-risk.py`.
- `tests/acceptance/test_run_pass.py`: `test_batch_risk_fails` and `test_batch_risk_prints_no_tech_lead_model`.

## Run

I ran each file with `python3 -m unittest discover -s tests/acceptance -p <file>` through `run.sh`. `commands.acceptanceSetup` is empty.

| File | Result |
|------|--------|
| `test_batch_risk.py` | 4 tests OK |
| `test_batch_risk_model.py` | 25 tests OK |
| `test_gate.py` | 21 tests OK |
| `test_run_pass.py` | 124 tests OK |

`commands.lint` ran and its tail shows OK. No test was skipped. The tip is 1dd6bcddb48fb2b504f5467d430703f92dab3c8e, and I committed nothing.

## Skipped tests

None.

## Mutation checks

None run, since I added no tests. The implementer's spec files are covered by the review's own mutation record.

## Criteria not expressible

None. Criteria 9 and 10 are review-checked text and lint.

## Verdict
verdict: PASS
tip: 1dd6bcddb48fb2b504f5467d430703f92dab3c8e
