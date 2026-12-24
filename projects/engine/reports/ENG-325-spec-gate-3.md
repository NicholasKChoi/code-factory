# ENG-325 spec-gate 3

Read at origin/main (fetched). Lint: no errors, one warning (criterion 7, the comment above `MONTHS`), judged below.

## Notes

- Grounded scope: `parse_reset`, `_RESET_FORMS`, `MONTHS`, and its comment exist in `scripts/drive-loop.py`. `reset_rows` and `LimitResetTest.test_reset_text_waits` exist in `tests/acceptance/test_drive_loop_port.py` and match the ticket's description. The test unpacks rows as `name, text, parsed`, so Scope 7's extra field is a real change to make, and the ticket says so.
- The lint warning on criterion 7 is fine. The criterion is about a code comment, which is text no test can run, so reviewer confirmation is allowed. The zone table, which a test can run, has its own criterion and test.
- I ran GNU `date -d` here and it agrees with the ticket's claims. `3pm CET` and `3pm HST` parse. `3pm UTC` and `3pm pst` parse. `Mon 3pm`, `1500`, `12/21 3pm`, `yesterday 3pm`, and `Dec 21 3pm PST` parse. `2575` is invalid, so the shell loop falls back for it. The CET boundary row is therefore a real divergence.
- The weekday and relative-word results come from the parity test against `date -d`, not from a hand list. That is the right call, and the `Unverified assumptions` field says so.
- Tests that depend on the change: the only consumer of the `reset_rows` tuple shape is `test_reset_text_waits`, which Scope 7 edits. No other test pins the form table. The existing comma rows carry `False`, and Scope 6 covers the case where the new table makes them parse.
- Risk `standard` is correct. No `criticalPaths` or `strongModelTriggers` item applies. The ticket changes parsing only, and `limit_reset` is unchanged.
- No stale docs found beyond the `MONTHS` comment, which Scope 5 covers.
- No exception-clause rule is added, and no open questions remain.

## Verdict
verdict: READY
