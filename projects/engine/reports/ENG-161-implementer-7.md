# ENG-161 implementer 7 (Rework 1)

Branch eng-161-log-names-seconds-exclusive, tip 4cfaf04405ce31086ce2a37334fe315bad44e795 (parent f57e9dd), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-161-log-names-seconds-exclusive. Not pushed.

## Files touched
- tests/acceptance/test_drive_loop.py: the byte-identical check in test_log_names_are_exclusive_and_sorted_under_a_frozen_clock now compares every file that existed before the run (the loop's chosen file included) to its prior text, then records the new file (the reviewer's replacement, verbatim). Precondition `drive-20261118-090000.md` holds `other session\n` was already in the test.
- Ticket Rework 1 checklist ticked. No production change.

## Required fixes
1. Byte-identical check: fixed. Break `: > "$log"` -> `: >> "$log"` (drive-loop.sh:147) now fails at test_drive_loop.py:308: `'other session\n# drive loop: ...' != 'other session\n'`.
2. `assertEqual(code, 0)` (line 304): break replacing drive-loop.sh last line `exit "$status"` with `exit 1` fails `1 != 0` at line 304. (The reviewer's suggested break, `exit 1` as the `until` body, fails earlier at `drive()` with IndexError, since no log path is printed, so it does not isolate the assertion.) Header assertion (`lines[0].startswith("# drive loop: ")`, now line 311): break changing printf at drive-loop.sh:185 to `# loop: ` fails `False is not true` at line 311. Both kept.
3. test_drive_cost.py entries, run against test_seconds_and_suffixed_names_are_counted_and_malformed_ones_ignored: minute form dropped (`-\d{6}(?:_\d\d)?`) fails `'passes 4,' not found` (output `passes 3`), which kills the counted `20261116-0000`; loose width (`-\d{4,6}(?:_\d\d)?`) fails (output `passes 6`), which kills the ignored `20261116-00000` (also `20261116-0000_01`). Entries kept.
4. Mutation record correction: the newest-by-mtime break fails control test row 2 ("seconds then minute" order), not row 1; in row 1 the seconds-form log is also newest by mtime, so row 1 passes under it. Row 1 is still failed by the seconds-rejected and reversed-order breaks (per the earlier record).

## Tests
- test_drive_loop.py single file (`python3 -m unittest discover -s tests/acceptance -p test_drive_loop.py`): 41 tests, OK. Invariants: no-clobber create, a distinct counter name each run under a frozen clock, existing logs unchanged, names sort chronologically.
- Lint (bash -n, py_compile, shellcheck -S warning) exit 0. No build or codegen stage in REPO.md for this change. `commands.unit` (bot tests) not run: the change touches no bot code.

## Mutation checks
All in the `mutate-ENG-161` scratch (checkout.sh scratch, branch committed first, so the scratch held the tip; provisioning needed none, the tests use only python3/bash). Each break reset with `git checkout --` and `git diff --exit-code`; scratch removed. Breaks listed above (drive-loop.sh:147 `>>`; drive-loop.sh last line `exit 1`; drive-loop.sh:185 header text; drive-cost.py:71 two patterns). Rejected-alternative break for the stated choice (no-clobber create, not append) is the `>>` one.
tree-record of the task checkout: before (uncommitted edit) ` M tests/acceptance/test_drive_loop.py`, hash e488d4a41c384a1e3b97bb673a737c63719d70a8; after, the edit was already committed, so the listing is empty and hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f. They differ only by that commit (I committed before creating the scratch so the scratch held the change); the checkout was untouched by the breaks (status clean after).

## Other
- Doc claims added: none. Pinned outputs: none new. Unverified assumptions: none added. Out-of-scope findings: none new (review's non-blocking notes on the 2>/dev/null create and long header lines were not in the checklist and are left alone).
- Status: needs_review.
