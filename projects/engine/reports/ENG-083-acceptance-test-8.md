# ENG-083 acceptance-test 8

Verdict: PASS. Tip ce4812b (task checkout `worktrees/eng-083-ticket-lint-invariants-none`), no commit made (tests unchanged, none needed).

## Harness run
`python3 -m unittest discover -s tests/acceptance`: 374 tests, OK (115 s). The 7 tests in
`tests/acceptance/test_ticket_lint_invariants.py` all pass. py_compile lint on the script and test file OK.

## Tests (existing, written by the implementer; reviewed against criteria)
- test_none_with_guarded_scope_path_errors_and_listing_passes: criterion 1 (exit 1, `invariants` error naming path, title, header line; listing the entry exits 0).
- test_glob_semantics: criterion 2, 16 table rows (`dir/**`, `scripts/*.sh`, `s/*state*.sh` on its own entry, `?`, literal `.`).
- test_non_matches_leave_none_passing: criterion 3 and 4 (no glob match, entry without Paths, after Out of scope, token with space, HTML-comment Example glob).
- test_unchanged_mention_before_out_of_scope_still_fires: criterion 3 (respec).
- test_file_symbol_token_matches_on_file_part: criterion 6.
- test_explicit_file_overrides_state_dir_and_missing_skips: criterion 5 (`--invariants`, state-dir inference, skip when none).
- test_template_lints_clean: criterion 5 (template).

Criteria 7 to 10 (docs, existing tests, no retro-fix) are not harness-expressible; not checked here.

## Mutation checks (production file scripts/ticket-lint.py; each undone, `git status` clean after)
Each break was run against test_ticket_lint_invariants and failed on the named check:
- `*` -> `.*` (glob_regex): rows scripts/sub/x.sh and s/sub/state.sh failed.
- `*` -> `[^/]+` (the rework 1 mutation): rows s/foo-state.sh and s/state.sh failed. Rework finding resolved.
- `?` -> `.`: row q//.py failed.
- `?` made literal: row q/a.py failed.
- `re.escape` removed: row x/absh failed.
- `**` -> `[^/]*`: row dir/a/b/c.py failed.
- `fullmatch` -> `match`: row x/a.sh.bak failed.
- Out-of-scope split removed: non-match case "only after the out-of-scope marker" failed.
- Space-token exclusion removed: case "token with a space" failed.
- Symbol strip removed: test_file_symbol_token failed.
- Comment blanking removed in read_invariants: case "only the comment example glob" failed.
- No-Paths entry treated as match-all: many non-match rows failed.
- Check fires on any Invariants value: listing-passes half failed.
- State-dir inference disabled: tests using the state dir failed.
- `--invariants` ignored: explicit-file test failed.
- Wrong line number (1 instead of header line): `:8: invariants` assertion failed.
- Title omitted from message: assertion on "Guarded dir" failed.
- Path omitted from message: assertion on `dir/a.py` failed.

Survivors (non-blocking):
- Template skip (`and not template` removed): still passes. The template's Invariants value is a placeholder, not `none`, and its Scope names no path, so no test through the boundary can fail on the skip. The test_template_lints_clean case still guards clean output, but the skip itself is unpinned.
- `break` after the first hit removed: still passes. Only duplicates error lines for multiple guarded paths; no assertion on error count, and the ticket does not specify it. Not a defect.

## Failures
None.

## Out-of-scope findings
None.
