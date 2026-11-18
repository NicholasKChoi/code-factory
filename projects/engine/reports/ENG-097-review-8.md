# ENG-097 review 8

- Branch `eng-097-merge-message-pr-json-over-stdin`, tip `5b9d8f3c6115e7ca89f803dac7e58d442366de52`, base `origin/main` (full review, not delta mode).
- Verdict: **REQUEST CHANGES**

## Blocking findings

1. `tests/acceptance/test_merge_message.py:256-258` - test - The oversize test pads the body after `## Review focus`, the last section, so `## Summary` and `## Merge risk` sit in the first ~200 characters of the body. A fix that truncates the PR body text while keeping the JSON valid (for example `pr_body = (data.get("body") or "")[:100000]` at `scripts/merge-message.sh:138`, or `gh pr view ... --jq` capping `.body`) keeps both sections, produces the same body lines, and passes. Criterion 2 requires that "a fix that truncates or drops the body fails"; the implementer's truncation mutation cut the whole JSON (an invalid-JSON failure), not the body, so it did not exercise this. The ticket's own padding example does not downgrade this (Bar).
   Direction: put the padding inside the Summary section after the two kept lines, so the Merge risk section starts past 128 KiB:
   `body = pr_body([*SUMMARY, padding.rstrip("\n")])`
   (the filler lines hold no `#<digits>`, id, or `Q`/`M` number, and the summary keeps only its first two lines, so the expected output is unchanged), and add the precondition `self.assertGreater(body.index("## Merge risk"), 128 * 1024)` next to the file-size check. Production change it then fails on: `scripts/merge-message.sh:138`, `pr_body = (data.get("body") or "")[:100000]`. Before the move, `body.index("## Merge risk")` is about 170 and the mutation passes; after it, the index is over 131072, the mutation cuts the section off, and the run ends `#12: merge risk read failed: ...` with exit 1, failing `prepared()`.

2. `tests/acceptance/test_merge_message.py:249` - test (text) - The `prepare_utf8` docstring says it "Runs prepare with stdout read as UTF-8", but the helper decodes nothing: it calls `subprocess.run` without `text=True` and returns stdout and stderr as bytes, and the caller decodes them (`done.stdout.decode("utf-8")`, line 276). Replace the docstring with:
   `"""Runs prepare and returns its stdout and stderr as bytes, so no locale decodes them."""`
   Facts kept: it runs prepare; the result does not depend on the test's locale.

## Spec gaps

None.

## Acceptance criteria

- Over-128-KiB body succeeds: **pass**. `test_body_over_128_kib_gives_the_same_message_as_a_small_one` asserts the stub JSON is over 128 KiB (about 156 KiB of padding) and runs it through `prepared()`, which checks exit 0, both stdout lines, and the body file. The implementer's report records the base failure `body build failed: python3 exited 126 ... Argument list too long`.
- Oversize content matches the unpadded output: **fail**. The test compares the body lines for equality, but it cannot catch a body truncation (finding 1).
- (respec 1) Raw UTF-8 under a non-UTF-8 stdio encoding: **pass**. Both preconditions are asserted (raw `\xc3\xa9` bytes in the stub file, and a probe `sys.stdin.encoding` that is not utf-8 under `PYTHONIOENCODING=ascii`). The subject and the first summary line are compared exactly, and the program reads `sys.stdin.buffer` and calls `sys.stdout.reconfigure(encoding="utf-8")`. The base failure (`UnicodeEncodeError`) and mutations (dropping the reconfigure, a default `sys.stdin.read()`) are recorded.
- `\r\n` body has no `\r`: **pass**. `test_crlf_body_matches_its_lf_form` is unchanged, and stdin is read as bytes, so no newline translation happens.
- (respec 2) No file outside `reports/`: **pass**. `scratch_paths()` walks `s.root`, which holds `tmp/` (the fixture's TMPDIR, fixture.py:47) and the project, and leaves out `gh-calls`. The "before" listing is taken after the stub is installed (setUp, or per row). A success adds exactly the body file, and every failure row adds nothing. A leaked file with a fixed name is caught only in the first row that reaches python3 (invalid JSON), which is enough.
- (respec 2) Invalid, empty, or non-UTF-8 output ends in `PR read failed`: **pass**. A four-row subTest table checks exit 1, a single stdout line, and the `#12: PR read failed: ` prefix. The decode sits inside the `try` (`merge-message.sh:137`), and `UnicodeDecodeError` is a `ValueError`. The base failure on the non-UTF-8 row (`merge risk read failed`) is recorded.
- `bash -n`, `shellcheck -S warning`, existing cases keep their assertions: **pass**. I ran `commands.lint` and it exited 0 with shellcheck present. The diff touches no existing test assertion, and `stub_gh`'s default output is unchanged (`ensure_ascii=True` when `utf8=False`; it now writes the file as UTF-8, which is the same bytes for ASCII).
- CHANGELOG bullet: **pass**. Each clause is true of the code: stdin route, UTF-8 decode and print, non-UTF-8 ends in `PR read failed`.
- No INVARIANTS.md regressions: **pass**.

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. The diff adds no gh call. The only gh call is still `gh pr view` (line 81).
- Other invariants: their paths are not touched.

## Contract and scope

- The route is as the ticket prescribes: the program sits in `$prog` via `IFS= read -r -d '' prog <<'PY'` (read returns 1 at EOF, harmless under `set -uo pipefail` without `-e`), and the call is `printf '%s' "$view" | python3 -c "$prog" ...`. There is no temp file and no trap. `printf` is a builtin, so it has no exec limit. The program reads all of stdin before any step that can exit, except the argv unpack and `reconfigure`. Under `pipefail` a failure in either still reports python3's code, since it is the rightmost non-zero status.
- The `OSError` added to the parse `except` matches "A failed read ... ends in `PR read failed`".
- The header comment is untouched, which is correct: it does not describe argv passing. The usage, stdout forms, and exit codes are unchanged, so the manage.md callers (lines 1332, 1346, 1411) are unaffected.
- No out-of-scope file is touched: manage.md, `clean`, and the summary, source, risk, and pipeline rules are all unchanged.

## Linter

`commands.lint` exited 0 (bash -n, py_compile, shellcheck -S warning). No findings.

## Review bot

`REPO.md` has no `reviewBot` block. Skipped.

## Conventions

- New tests follow the file's subTest-table style (compare `test_summary_skips_each_reference_line`, test_merge_message.py:126-140) and `MergeMessageCase` helpers.
- The `prepare_utf8` helper bypasses `s.run` because `s.run` decodes with `text=True` (fixture.py:65). That is justified.
- Neither the script comment (line 203) nor the stub docstring is contradicted by the code.

## Correctness

No defects in `scripts/merge-message.sh`. Strict UTF-8 decode replaces the argv decode (surrogateescape), and the non-UTF-8 case now fails closed at `PR read`, as the ticket specifies.

## Non-blocking notes

- A lone surrogate escape (`\ud800`) in the title or body still raises on UTF-8 output and ends in `body build failed`. This is the same as at the base with a UTF-8 locale, and the implementer noted it.
- Project files in the program are still opened with the locale encoding (`read()`, line 112). That is out of scope, and the implementer noted it.

## Review checklist (REPO.md)

- Every diff: no REPO.md field or state format change, so no migration is needed. The CHANGELOG has an entry. No prompt rules changed.
- Scripts: the usage header matches the parsing, unchanged. There are no git commands. The only destructive step (`rm -f -- "$path"` on a write failure) is unchanged. Nothing depends on the login shell's environment beyond what was already there. There is no staging.

## Coverage

Reviewed `scripts/merge-message.sh` (whole file), `tests/acceptance/test_merge_message.py` (lines 1-305), and the `CHANGELOG.md` Unreleased bullet. I also read `tests/acceptance/fixture.py` for TMPDIR and `run`, and grepped the manage.md and upgrade.md callers. I ran no acceptance tests (review rule), so the test claims rest on reading and on the implementer's base-run and mutation record. There was no UI and no UI inspection.
