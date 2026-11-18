# ENG-097 spec-gate 4

**Verdict**: NEEDS_SPEC

Read at origin/main: scripts/merge-message.sh, tests/acceptance/test_merge_message.py, tests/acceptance/fixture.py, CHANGELOG.md.

## Gaps

1. **Acceptance criteria (file-listing criterion) - the criterion cannot hold as written.** It says that after a `PR read failed` exit "there is no new path at all" under the fixture's scratch root, and that after a success the only new path is the one body file. The gh stub (`MergeMessageCase.stub_gh`) appends to `<root>/gh-calls` on every call, and `setUp` makes no gh call. The first `prepare` therefore creates `gh-calls` under the scratch root, so every run adds a new path. An implementer must either break the criterion or guess which paths to exclude. Proposed fix: say the test takes its "before" listing after one prior gh call, or after pre-creating `gh-calls`, or excludes the stub's own `gh-calls` file. Everything else the script might create (temp files in `TMPDIR`, extra files in `reports/`) then still shows up in the diff. Add the invalid-JSON and failing-gh cases to the same rule.

## Checked and fine

- Grounded scope: `prepare`, the `python3 - "$view" ...` heredoc, `stub_gh`, and the `\r\n` test all exist as described. The header says nothing about how the JSON is passed, so leaving it alone is right. `HeaderTest` is unaffected.
- The criterion 1 base failure is real: a >128 KiB `view` passed as one argv entry gives exec E2BIG, python3 exit 126, and `body build failed: python3 exited 126`.
- The criterion 3 failure at the base is real. Under `PYTHONIOENCODING=ascii`, the base's `print` of a non-ASCII title raises, so the test fails at the base and cannot pass trivially. The test must set `PYTHONIOENCODING` through the `env` argument of `s.run`; the ticket points at Context for this.
- `sys.stdin.buffer` read plus explicit decode keeps `\r\n` intact. `fail()` output is ASCII only, so it is safe under an ascii stdio encoding.
- With `set -uo pipefail`, the `printf | python3` pipeline is safe because the program reads stdin first.
- Invariants, risk (`standard`; the script is not under `criticalPaths`), CHANGELOG scope, and `On merge: none` are consistent. The Unverified assumptions field is `none`, which fits because the change calls no new external behavior. No overlap with other tickets was found.

## Notes (non-blocking)

- Invalid UTF-8 bytes in stdin raise `UnicodeDecodeError`, a `ValueError` subclass. Keep the decode inside the existing `try` so it ends in `PR read failed`. A lone-surrogate `\ud800` escape in the JSON would fail the UTF-8 encode on output; this is an edge case, and the base fails on it too under a UTF-8 stdout.
- The `view=$(...)` capture already strips trailing newlines and any NUL byte. Both behaviors are unchanged from the base and harmless.
