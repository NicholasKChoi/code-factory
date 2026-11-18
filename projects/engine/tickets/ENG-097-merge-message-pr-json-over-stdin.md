# ENG-097: Read the PR JSON in merge-message.sh from stdin, not an argument

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (the script reads only; the change adds no gh call other than the existing `gh pr view`)
- **Unverified assumptions**: none
- **LOC estimate**: 20 (scripts/merge-message.sh: the python3 invocation, how it receives the PR JSON, and its stdin/stdout encoding)
- **Depends on**: none
- **On merge**: none
- **Source**: ENG-091 review 18

## Context

`scripts/merge-message.sh prepare` captures `gh pr view --json title,body` in `view` and passes it to
`python3 - "$view" "$project" "$pr" "$trailer"` as one argv entry, with the program fed to `python3 -` by
a quoted heredoc (`<<'PY'`) on stdin. Linux caps a single argument (and a single environment string) at
128 KiB (`MAX_ARG_STRLEN`), so a PR body over that size makes the exec fail (`Argument list too long`,
python3 exit 126). The script then reports `body build failed: python3 exited 126` and exits 1, and the
manager treats it as a preparation failure and declines the Auto-merge (`merge-failed`). The existing
tests in `tests/acceptance/test_merge_message.py` use a small body, so none crossed the limit. The other
arguments to python3 (`project`, `pr`, `trailer`) are short paths, a number, and one trailer line;
`body` is written with the `printf` builtin, which has no argument limit; so `view` is the only large
datum passed as an argument or environment value in the script.

Moving the JSON to stdin changes how python decodes it: argv is decoded with the filesystem encoding,
stdin with Python's standard-stream encoding, which follows the locale and `PYTHONIOENCODING`. The
test stub (`MergeMessageCase.stub_gh`) writes its JSON with `json.dump` defaults (`ensure_ascii=True`),
so today every non-ASCII character reaches the script as a `\uXXXX` escape and no test sees a decoding
difference. Real `gh` output carries raw UTF-8. Note that `LC_ALL=C` / `LANG=C` alone do not make
Python's stdio non-UTF-8: Python 3.7+ turns on UTF-8 mode under the C locale (checked on the dev
host's Python 3.12: `sys.stdin.encoding` is `utf-8` under `LC_ALL=C`, `ascii` strict under
`PYTHONIOENCODING=ascii`).

## Scope

- `scripts/merge-message.sh` `prepare`: pipe the PR JSON to python on stdin, as
  `printf '%s' "$view" | python3 -c "$prog" "$project" "$pr" "$trailer"`, with the program text held in
  a shell variable (for example read from a quoted heredoc). No temp file and no trap. The program is
  about 110 lines, far below the 128 KiB single-argument limit, so passing it with `-c` cannot hit the
  same limit. The program reads all of stdin before any step that can exit, so `printf` never writes
  to a closed pipe.
- The program decodes stdin as UTF-8 explicitly (read the bytes, for example `sys.stdin.buffer`, and
  decode) and writes its output to stdout as UTF-8 explicitly, so neither depends on the locale or
  `PYTHONIOENCODING`. The title and body reach the program byte for byte as before, including `\r\n`
  line ends (the header says no `\r` reaches the file). A failed read or an empty or invalid JSON still
  ends in `PR read failed`, as today. The UTF-8 decode sits inside the same `try` as the JSON parse
  (a decode error is a `ValueError`), so stdin bytes that are not valid UTF-8 also end in
  `PR read failed`, not a traceback and `body build failed`.
- Update the script's header comment only if it describes how the JSON is passed (it does not at the
  base; leave it untouched otherwise).
- `CHANGELOG.md`: add one bullet under `## Unreleased` saying `merge-message.sh prepare` now handles a
  PR body larger than 128 KiB instead of failing and declining the merge.
- `tests/acceptance/test_merge_message.py`: the tests the criteria below name. The stub helper may gain
  an option to write raw UTF-8 JSON (`ensure_ascii=False`, a UTF-8 file), invalid or empty JSON, or
  raw bytes that are not valid UTF-8, all to its existing view file; existing
  tests keep their assertions and their current stub output.

**Out of scope:** `commands/manage.md` (siblings change it); the summary, source, risk, and pipeline
rules; the `clean` subcommand; the gh stub's output path.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `prepare` with a squash method succeeds (exit 0, `subject:` and `body-file:` lines, body file
      written) when the fake `gh` returns a PR whose body is over 128 KiB (pad the body in a section
      that does not change the summary, e.g. after `## Review focus`, or with long lines in the summary
      section). The test first asserts the stub's JSON is larger than 128 KiB so a later edit cannot
      shrink it unnoticed, and it fails at the base commit with `body build failed: python3 exited 126`
      (the implementer runs it at the base and records the failure in the report).
- [ ] The oversize case still yields the right content: the summary lines, `Merge risk`, and `Pipeline`
      match what the same PR body without the padding produces, so a fix that truncates or drops the
      body fails.
- [ ] (respec 1) A stub that writes its JSON as raw UTF-8 (not `\uXXXX` escapes), with a non-ASCII
      character in the title and in the summary, produces a subject and body file holding those
      characters intact, when the script runs in an environment where Python's default
      standard-stream encoding is not UTF-8. The test first asserts both preconditions (the stub file
      holds the raw UTF-8 bytes, and a `python3` started with the test's environment reports a
      non-UTF-8 `sys.stdin.encoding`), so it fails if the program reads stdin or writes stdout through
      the locale-dependent default. `LC_ALL=C` alone does not meet the second precondition (see
      Context).
- [ ] A body with `\r\n` line ends still produces a body file with no `\r` (the existing
      `\r\n` test keeps passing unchanged).
- [ ] (respec 2) The script creates no file outside `reports/`: a test lists every path under the
      fixture's scratch root (which holds the fixture's `TMPDIR` and the project dir) before and after
      a run, leaving out the gh stub's own call log (`gh-calls`, which the stub appends to on every
      call). The "before" listing is taken after the stub for that run is installed, so the stub's
      own files are already there. The only new path after a success is the one body file in
      `reports/`; after a `PR read failed` exit (a failing `gh`, a `gh` that returns invalid JSON, and
      one that returns bytes that are not UTF-8) there is no new path. Any other file the script or
      python3 writes (a temp file in `TMPDIR`, an extra file in `reports/`) fails the test.
- [ ] (respec 2) An invalid or empty JSON from `gh`, or one holding bytes that are not valid UTF-8,
      ends in exit 1 with one stdout line starting `#<pr>: PR read failed: `; a test fails if the
      non-UTF-8 case ends in any other step's failure line.
- [ ] `bash -n` and `shellcheck -S warning` pass on `scripts/merge-message.sh`, and the existing
      `tests/acceptance/test_merge_message.py` cases keep their assertions.
- [ ] `CHANGELOG.md` `## Unreleased` has a bullet for this fix.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-17

- Underspecified: the non-ASCII criterion could not fail (the stub sends `\uXXXX` escapes, and `LC_ALL=C` puts Python in UTF-8 mode), "no temp file" had no observable check, and stdin versus temp file was left to the implementer.
- Changed: Scope fixes the route as `printf '%s' "$view" | python3 -c "$prog"` with explicit UTF-8 stdin and stdout and no temp file; criteria add a raw-UTF-8 stub under a non-UTF-8 stdio encoding, a before/after file listing of the scratch root, and an invalid-JSON `PR read failed` case.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-17

- Underspecified: the file-listing criterion counted the gh stub's own `gh-calls` log (created on the first gh call) as a new path, so it could never hold; non-UTF-8 stdin had no stated outcome.
- Changed: the listing leaves out `gh-calls` and is taken after the run's stub is installed; Scope keeps the UTF-8 decode inside the JSON-parse `try`, and the failure criteria add a non-UTF-8 `gh` output that must end in `PR read failed`.
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-11-17 (review)

Review (reports/ENG-097-review-8.md) at tip 5b9d8f3c6115e7ca89f803dac7e58d442366de52 returned REQUEST CHANGES; the script fix passed. Scope and Acceptance stand as written; the oversize-body criterion ("a fix that truncates or drops the body fails") is what the findings enforce. Test-only rework in `tests/acceptance/test_merge_message.py`; acceptance-test is skipped for this Bug only if review passes its delta (no behavior changes).

### Findings

- `tests/acceptance/test_merge_message.py:256-258`: the oversize test pads after `## Review focus`, the last section of the body, so `## Summary` and `## Merge risk` stay in the first ~200 characters. A fix that truncates the PR body but keeps the JSON valid (for example `pr_body = (data.get("body") or "")[:100000]` at `scripts/merge-message.sh:138`) still passes.
- `tests/acceptance/test_merge_message.py:249`: the `prepare_utf8` docstring says stdout is "read as UTF-8", but the helper returns bytes and the caller decodes them.

### Required fixes

- [x] In the oversize test, pad inside the Summary section after the two kept summary lines: `pr_body([*SUMMARY, padding.rstrip("\n")])`. Add the precondition `self.assertGreater(body.index("## Merge risk"), 128 * 1024)`, so the truncation above cuts off the Merge risk section and the run fails with `merge risk read failed`.
- [x] (text) Replace the `prepare_utf8` docstring with exactly: `"""Runs prepare and returns its stdout and stderr as bytes, so no locale decodes them."""`
