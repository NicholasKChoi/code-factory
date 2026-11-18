# ENG-097 review 10

- Branch `eng-097-merge-message-pr-json-over-stdin`, tip `7d0bf3a0fabada3b44c45af5f19f6a6c2880e34f`, base `origin/main`. I bounced the previous tip (`5b9d8f3`, review 8), so this is a full re-review, not delta mode.
- Verdict: **APPROVE**

## Rework 1 Required fixes

- Oversize test pads inside Summary: **landed verbatim**. `body = pr_body([*SUMMARY, padding.rstrip("\n")])` and `self.assertGreater(body.index("## Merge risk"), 128 * 1024)` are at test_merge_message.py:258-260. The padding is 2000 lines of 79 characters, about 158,000 characters, so the Merge risk section starts past 131072. The filler lines hold no `#<digit>`, id, `Q`/`M` number, or state-file name, and the summary keeps only its first two non-skipped lines (merge-message.sh:177), so the expected output equals the small body's. The implementer's mutation record shows `(data.get("body") or "")[:100000]` at merge-message.sh:138 now fails the test with `#12: merge risk read failed: ...`.
- `prepare_utf8` docstring (text): **landed verbatim** at test_merge_message.py:249. It is true: `subprocess.run` is called without `text=`, so stdout and stderr come back as bytes.
- The 5b9d8f3..7d0bf3a delta touches only those lines of `tests/acceptance/test_merge_message.py`. The script and CHANGELOG are unchanged since review 8.

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

- Over-128-KiB body succeeds: **pass**. The test checks the stub file is over 128 KiB and runs it through `prepared()`, which checks exit 0, the stdout lines, and the body file. The base failure (`python3 exited 126`) is recorded in implementer 7.
- Oversize content matches the unpadded output: **pass**. The body lines are compared for equality, and the Merge risk precondition means a body truncation now fails (mutation recorded in implementer 9).
- (respec 1) Raw UTF-8 under a non-UTF-8 stdio encoding: **pass**. Unchanged since review 8: both preconditions are asserted, and the program reads `sys.stdin.buffer` and reconfigures stdout to UTF-8.
- `\r\n` body has no `\r`: **pass**. The existing test is unchanged.
- (respec 2) No file outside `reports/`: **pass**. Unchanged since review 8.
- (respec 2) Invalid, empty, or non-UTF-8 output ends in `PR read failed`: **pass**. Unchanged since review 8.
- `bash -n`, `shellcheck -S warning`, existing cases keep their assertions: **pass**. `commands.lint` exited 0 with `/usr/bin/shellcheck` present. No pre-existing assertion is edited.
- CHANGELOG bullet: **pass**. I reread it against the whole branch diff (LESSONS): every clause still holds (stdin route, UTF-8 decode and print, non-UTF-8 ends in `PR read failed`).
- No INVARIANTS.md regressions: **pass**.

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. The only gh call is still `gh pr view` (merge-message.sh:81).
- No other invariant's paths are touched.

## Contract and scope

The script matches the Scope as review 8 found. It uses `printf '%s' "$view" | python3 -c "$prog"`, with no temp file and no trap. The UTF-8 decode sits inside the parse `try`, and the header comment is untouched. Out-of-scope files (manage.md, `clean`, the summary/risk/pipeline rules) are unchanged.

## Linter

`commands.lint` exited 0. No findings.

## Review bot

`REPO.md` has no `reviewBot` block, so this step was skipped.

## Conventions

The test edit follows the file's existing helpers (`pr_body`, `SUMMARY`, `stub_gh`). No new departures.

## Correctness

No defects. Python's `str.index` raises if the section is missing, so the precondition cannot pass vacuously.

## Non-blocking notes

- These carry over from review 8 and are unchanged: a lone surrogate escape still ends in `body build failed`, as at the base, and project files are still read with the locale encoding. Both are out of scope.

## Review checklist (REPO.md)

- Every diff: no REPO.md field or state format changes, so no migration is needed. The CHANGELOG has an entry.
- Scripts: no change since review 8, and the review 8 checks still hold.

## Coverage

- Reviewed: the 5b9d8f3..7d0bf3a delta; the whole branch diff of `scripts/merge-message.sh`, `CHANGELOG.md`, and `tests/acceptance/test_merge_message.py` (lines 1-80 and 200-305, the new tests in full).
- Not run: no acceptance tests (review rule). Test claims rest on reading the tests and on the implementer's base-run and mutation records.
- No UI is involved.
