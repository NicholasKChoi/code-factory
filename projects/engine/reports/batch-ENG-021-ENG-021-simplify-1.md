# Simplify ENG-021

Branch eng-021-push-over-https-fallback, tip ec53492 -> ba88db8. Nothing pushed.

Trim in scripts/push.sh:
- `attempt()` no longer captures and re-returns the status by hand; the timeout/git status is the function's own.
- Exit-status header comment wrapped to the line width.

Left alone: the rest of the diff (agents, docs, CHANGELOG, test_push.py), which is already tight.

Checks: `bash -n` clean; shellcheck -S warning gave no output (it may be absent locally); unit (`python3 -m unittest discover -s bot/tests`) 71 tests OK, 18 skipped. Acceptance (test_push.py) not run, since simplify runs unit tests only; it should be re-run by acceptance-test.
