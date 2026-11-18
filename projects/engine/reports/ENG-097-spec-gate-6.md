# ENG-097 spec-gate 6

**Verdict**: READY

Read at origin/main (ffaa861; scripts/merge-message.sh unchanged since 0186748): scripts/merge-message.sh, scripts/next.sh, tests/acceptance/test_merge_message.py, tests/acceptance/fixture.py, CHANGELOG.md, TASK-GRAPH.md.

## Gaps

None. The gap from gate 4 is closed: the file-listing criterion now excludes `gh-calls` and takes the "before" listing after the stub is installed.

## Checked

- Grounded scope: the `python3 - "$view" ...` heredoc, `stub_gh` (`json.dump` defaults, so `ensure_ascii=True`), the `\r\n` test, and the `PR read` failure case all exist as described. The header does not describe how the JSON is passed, so leaving it alone is right.
- Listing criterion: `next.sh report` only prints a path. The only file `prepare` writes is the body file, so "the only new path after a success is the one body file" holds. The fixture's scratch root holds `tmp` (TMPDIR), `bin`, `code` (with the project dir), and `origin.git`, so a whole-root listing works. `s.run` accepts `env=`, so the test can set `PYTHONIOENCODING`.
- The non-UTF-8 stdio criterion can fail: at the base, `print` of a non-ASCII title under `PYTHONIOENCODING=ascii` raises, so the test fails there.
- The invalid-bytes case: `view=$(...)` and `printf '%s'` carry arbitrary bytes. A UTF-8 decode inside the `try` raises `UnicodeDecodeError`, a `ValueError`, so it ends in `PR read failed`.
- Oversize case: the output is small, `printf` is a builtin, and the base failure is exec E2BIG, python3 exit 126.
- Risk `standard` (scripts/merge-message.sh is not in criticalPaths), so item 16 does not apply. Invariants, `On merge: none`, CHANGELOG scope, and `Unverified assumptions: none` are consistent. No overlapping ticket: ENG-096 and ENG-098 touch `commands/manage.md`, which is out of scope here. The change is under 400 lines and has no diagram trigger.

## Notes (non-blocking)

- The program's argv unpack (`sys.argv[1:5]`) must drop `view`, so it becomes `[1:4]`. The Scope's `-c` invocation implies this.
- In the new tests, read the body file and the subprocess stdout as UTF-8 explicitly. `s.run` uses `text=True` and the existing `prepared` helper opens files with the default locale encoding, which can differ from UTF-8 on some hosts.
- A lone-surrogate `\ud800` escape in the JSON would fail the explicit UTF-8 output as `body build failed`. This is an edge case the base also fails on.
- "About 110 lines" for the program is approximate (about 125 today). It is not a criterion, so no action is needed.
