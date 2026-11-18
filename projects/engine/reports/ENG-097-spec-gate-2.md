# ENG-097 spec gate (report 2)

Verdict: NEEDS_SPEC

Read at origin/main: scripts/merge-message.sh, tests/acceptance/test_merge_message.py, tests/acceptance/fixture.py, CHANGELOG.md.

## Gaps

1. Acceptance criteria (non-ASCII) - the criterion "a non-ASCII character in the title or summary ... characters intact" cannot fail as written. The test's `stub_gh` writes the stub JSON with `json.dump` and default `ensure_ascii=True`. Every non-ASCII character reaches the script as a `\uXXXX` escape, which python decodes the same way from argv or stdin. The real regression risk of this change is stdin decoding (locale encoding on `sys.stdin`) versus argv decoding. Today's argv path would pass this criterion, and so would a stdin path that mishandles raw UTF-8. The implementer would pick whatever setup passes. Proposed fix: require the stub to write the JSON with raw UTF-8 (`ensure_ascii=False`, utf-8 file), and say the case holds when the script runs with a non-UTF-8 locale, `LANG=C`, `LC_ALL=C`, set in the fixture env for that test. Scope should also say the program reads stdin as UTF-8 explicitly (for example `sys.stdin.buffer` then decode) rather than rely on locale.

2. Acceptance criteria (temp file) - "no temp file elsewhere" has no observable check. The fixture sets `TMPDIR` to `<root>/tmp` (fixture.py line 47). Proposed fix: the criterion asserts that `$TMPDIR` is empty, and so is the scratch root outside `reports/`, after a success and after a `PR read failed` exit. It also asserts that `reports/` holds only the one body file after success and none after failure. The "no temp file" requirement becomes moot if the implementer takes the stdin or `-c` route, but the criterion must still be testable either way. As written, a reviewer can only read the code.

3. Scope (pick left to the implementer) - the two options differ in failure behavior. With a temp file, signals and `fail` exits need a trap, which the ticket says must cover "any exit path". Proposed fix: name the stdin route (`printf '%s' "$view" | python3 -c "$prog"`, with the program held in a shell variable or a quoted heredoc read via `read -d ''`) as the default, so no file or trap exists. Allow a file only with a trap that covers EXIT. The python program is about 110 lines, so the `-c` argument stays far below 128 KiB. Say so, to rule out the same limit being hit on the program text.

## Notes (non-blocking)

- `printf '%s'` on the `view` shell variable has no size limit as a builtin, and `$(...)` strips trailing newlines from the gh output. That is harmless for JSON, same as today.
- The claim that python3 exits 126 on a body over 128 KiB is consistent with `MAX_ARG_STRLEN`. I did not run it against the stub. The implementer's record of the base failure covers it.
- Risk `standard` fits. `merge-message.sh` is not in `criticalPaths`, and no `strongModelTriggers` item applies. The Invariants line is accurate (no new gh call). Docs: the header does not describe how the JSON is passed, so no doc is stale. `commands/manage.md` references are unaffected by this change. CHANGELOG, Depends-on, On merge, Unverified assumptions (the failure mode is local and testable), diagrams, and open questions are fine.
- Existing `\r\n` test (test_merge_message.py lines 227-231) already covers the CRLF behavior and stays valid.
