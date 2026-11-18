# ENG-097 acceptance-test 11

Verdict: PASS. Tip 7d0bf3a0fabada3b44c45af5f19f6a6c2880e34f. No commit made; no new tests written.

## Tests written
None. The implementer's `PrepareStdinTest` in `tests/acceptance/test_merge_message.py` already covers every
criterion observable through the boundary (oversize body, raw UTF-8 under `PYTHONIOENCODING=ascii`, file
listing before/after, `PR read failed` for failing gh / invalid JSON / empty / non-UTF-8), so nothing was left to add.

## Run (harness ran)
- `test_merge_message.py`: 27 tests, OK.
- Full `python3 -m unittest discover -s tests/acceptance`: 435 tests, OK.
- `bash -n`, `py_compile`, `shellcheck -S warning` on the script: clean. CHANGELOG bullet present (line 5).

## Mutation checks on the spec file (each undone; `git diff --exit-code` clean afterwards)
- Truncate body to 100000 chars (`merge-message.sh`, `pr_body` line): oversize test fails with `merge risk read failed`.
- Remove `sys.stdout.reconfigure(encoding="utf-8")`: raw-UTF-8 test fails (`UnicodeEncodeError`, body build failed).
- `sys.stdin.buffer.read().decode("utf-8")` replaced by `sys.stdin.read()`: raw-UTF-8 test fails (PR read failed) and the non-UTF-8 row fails.
- Drop `ValueError` from the `except`: invalid JSON, empty output, and non-UTF-8 rows each fail (`body build failed` instead of `PR read failed`).
- Add `touch "$TMPDIR/stray"` on success: the file-listing test fails, and the invalid-JSON row fails in the listing assertion.
- Base script (argv passing), restored from `origin/main`: oversize test fails with `body build failed: python3 exited 126`, as the ticket requires.
- Not separately broken: the failing-gh row, `\r\n` (existing test unchanged and passing), and the 128 KiB size precondition assertions.

## Failures
None.

## Criteria not expressible
None.
