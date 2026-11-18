# ENG-097 implementer report 7

- Ticket ENG-097, branch `eng-097-merge-message-pr-json-over-stdin`, tip `5b9d8f3c6115e7ca89f803dac7e58d442366de52`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-097-merge-message-pr-json-over-stdin`
- Base: main `ffaa861`. Fresh checkout (no own-commit check needed).

## Files
- `scripts/merge-message.sh`: program held in `$prog` (`IFS= read -r -d '' prog <<'PY'`), run as `printf '%s' "$view" | python3 -c "$prog" "$project" "$pr" "$trailer"`; argv unpack `sys.argv[1:4]`; `sys.stdout.reconfigure(encoding="utf-8")`; stdin read as `sys.stdin.buffer.read().decode("utf-8")` inside the JSON-parse `try`, which now also catches `OSError`. Header untouched.
- `tests/acceptance/test_merge_message.py`: `stub_gh` gains `raw=` (bytes) and `utf8=` (ensure_ascii=False, UTF-8 file); new `PrepareStdinTest` (4 tests).
- `CHANGELOG.md`: one Unreleased bullet.

## Tests
- `python3 -W ignore -m unittest discover -s tests/acceptance -p test_merge_message.py`: 27 tests OK (23 existing unchanged + 4 new; existing assertions and stub output untouched).
- `bot/tests` unit: 83 OK (21 skipped, discord.py absent).
- I also started the whole acceptance suite by mistake before noticing it is acceptance-test's; it was backgrounded and I could not stop it (no TaskStop). Its result is not used or reported.
- New tests: over-128-KiB body (asserts stub JSON > 128 KiB, output equals the small-body output); raw UTF-8 JSON under `PYTHONIOENCODING=ascii` (preconditions asserted: file holds the UTF-8 bytes, a python3 probe in that env reports a non-utf-8 `sys.stdin.encoding`; stdout and body file read as UTF-8 explicitly); file listing of the scratch root excluding `gh-calls` (success adds only the body file; failing gh, invalid JSON, empty, non-UTF-8 add nothing); the four unreadable cases each exit 1 with one `#12: PR read failed: ` line.

## Bug regression at base (scratch `regress-ENG-097` at ffaa861, removed)
Same test file copied in; 3 failures:
- over-128-KiB test: `1 != 0 : #12: body build failed: python3 exited 126 ... Argument list too long`.
- raw UTF-8 test: `body build failed: python3 exited 1 ... UnicodeEncodeError: 'ascii' codec can't encode character '\xe9'`.
- non-UTF-8 row: `#12: merge risk read failed: ...` instead of `PR read failed` (base failed on that row too).

## Mutation checks (each applied to merge-message.sh, run, then restored; tree clean afterward)
- drop `sys.stdout.reconfigure`: raw UTF-8 test fails.
- stdin via default `sys.stdin.read()`: raw UTF-8 test and the non-UTF-8 row fail.
- decode moved outside the `try`: non-UTF-8 row fails.
- `ValueError` dropped from except: invalid JSON, empty, non-UTF-8 rows fail.
- body truncated to 100000 chars before the pipe: over-128-KiB test fails.
- temp file written to TMPDIR before python: success listing test and the invalid JSON row fail.
- extra file in reports/: same two fail.
- file written after the gh call, before the failing-gh exit: failing-gh row and success test fail.
Limits: the empty-output and non-UTF-8 rows' no-new-path check was only exercised through the invalid JSON row (the first leak persists into later rows' "before" listing); title versus summary-line assertions of the UTF-8 test were only exercised through the whole-run failures above, not separately.

## Clean
`bash -n` and `shellcheck -S warning` pass; `py_compile` of the test passes; build/codegen unset. Diff stat limited to the three files.

## Doc claims
- CHANGELOG: "now handles a PR body larger than 128 KiB instead of failing with `body build failed: python3 exited 126`": shown by the base failure above and the passing over-128-KiB test. "decoded and printed as UTF-8" and "not valid UTF-8 ends in `PR read failed`": `merge-message.sh` program lines `sys.stdout.reconfigure`, `decode("utf-8")`, tests.
- Script comment added: "The JSON goes over stdin: one argument is capped at 128 KiB, a PR body can be larger." (above the python call).

## Other
- Invariant check: only the existing `gh pr view` call; no PR mutation. Upheld.
- Unverified assumptions added: none.
- Out-of-scope: project files in the python program (`open(path, newline="")`) still use the locale encoding; a lone `\ud800` escape still fails UTF-8 output (as at base).
- Stray processes: one backgrounded full-acceptance run (bounded by `timeout 500`).

Status: needs_review
