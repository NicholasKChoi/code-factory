# ENG-097 ticket 5 (re-spec 2)

**File**: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-097-merge-message-pr-json-over-stdin.md

## Summary

ENG-097, "Read the PR JSON in merge-message.sh from stdin, not an argument". Bug, component `scripts`, Risk standard, about 20 business-logic lines in `scripts/merge-message.sh` `prepare`, no dependencies. The criteria cover: a body over 128 KiB (fails at the base with exit 126), unchanged content for the oversize case, raw UTF-8 under a non-UTF-8 stdio encoding, `\r\n` handling, no stray files, the `PR read failed` paths, bash -n and shellcheck, and CHANGELOG.

## Changes in re-spec 2

- **File-listing criterion** (respec 2): the listing now skips the gh stub's own `gh-calls` log, and the "before" listing is taken after the stub for that run is installed. This makes the criterion holdable: at the base, `setUp` makes no gh call, so `gh-calls` used to appear as a new path. The criterion still catches a temp file in `TMPDIR` or an extra file in `reports/`. The failure cases now also include `gh` output that is not valid UTF-8.
- **Scope**: the UTF-8 decode stays inside the same `try` as `json.loads`. A `UnicodeDecodeError` is a `ValueError`, so invalid bytes end in `PR read failed` (the spec-gate note). The stub helper's allowed options now include empty JSON and non-UTF-8 bytes, all written to its existing view file.
- **Failure-line criterion** (respec 2): the non-UTF-8 case was added. A test fails if that case ends in any other step's failure line.
- **Re-check for other trips the stub or fixture would cause**:
  - `stub_gh` rewrites `bin/gh` and `gh-view.json`. Both paths exist from `setUp`, and the before listing is taken after install, so neither shows as new.
  - `next.sh report` only prints a path.
  - The criterion 3 precondition probe runs a separate python3 that writes nothing under the root.
  - Criterion 2's two runs each write their own body file. That is outside the listing test.
- `ticket-lint.py` passes.

## Diagrams

None (single component, outside the core loop).

## Open questions

None.

## Overlap

None found.
