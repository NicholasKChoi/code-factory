# ENG-204 review 10 (delta, text-only rework)

Range reviewed: 0f90789b48f6261e1a4459c0a7e2dd3c726a5efe..432db2f0460dd03aaa8cdd0cff93ef57126d1e19.

## Delta
- The change touches only scripts/mutation-items.sh header lines 21-23 (2 insertions, 1 deletion). No other file.
- The replacement text matches the Required fix of review 8 verbatim.
- Facts that survived: untracked unreadable file is named as skipped; untracked directory (nested repo, directory symlink) is not named; the directory is hashed.
- Header claim against code: scripts/mutation-items.sh:196-206 skips directories without a stderr line. `state_hash` (line 222-) hashes only paths where `language(p)` is not None, so a directory is hashed only when it is named like a test file or sits under a tests/, test/, or __tests__/ directory (`directory_state`, lines 209-219). The claim is true.

## Blocking findings
None.

## Non-blocking notes
None.

## Coverage
Delta only (git diff of the two tips, plus the code the header describes). No tests run, per delta mode on a text-only rework.

## Verdict
verdict: APPROVE
tip: 432db2f0460dd03aaa8cdd0cff93ef57126d1e19
