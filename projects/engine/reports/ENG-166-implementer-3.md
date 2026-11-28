# ENG-166 implementer report 3

Ticket ENG-166, branch `eng-166-rebase-footer-keeps-pr-body`, tip `f8d7923fca8947b0fc4ce983555becbea0108ebc` (one commit on origin/main 35350a6), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-166-rebase-footer-keeps-pr-body`.

Status: needs_review

## Files
- `scripts/pr.sh`: new `footer <host/owner/repo> <pr> <marker> <footer-file>` subcommand and header contract. Reads the body with `gh pr view`, strips jq's one newline, splices in Python (bytes, `find` = plain text), checks the sent file still starts with the old prefix (`head -c | cmp`), PATCHes `-F body=@<file>`.
- `tests/acceptance/test_pr.py`: `FooterTest` (8 tests).
- `agents/rebase.md`: Bookkeeping step 2 calls `pr.sh footer`; agent writes only the footer block.
- `docs/guide.md`: `PR` row's `pr.sh` description mentions footer repair. The rebase row and the rebase frontmatter description say "footers" and stay true.
- `CHANGELOG.md`: Unreleased entry.

## Contract (pr.sh header)
Stdout: `footer #<pr> rewritten`, or `failed: <why>`. Exit 0 done; 1 read, check or PATCH failed (no PATCH for read or check failure); 2 usage (bad pr, empty marker, missing/empty/marker-less footer file), no gh call. The rebase prose records a `failed:` line or non-zero exit in the report and goes on. Allow rule: `pr.sh` is already in `--with-prs`; `test_allow_coverage` passes (19 tests OK).

## Tests
- `test_pr` (17, was 9): OK. `test_allow_coverage`: 19 OK. `commands.unit`: 113 OK (36 skipped, no discord.py). Lint (`bash -n`, shellcheck -S warning, py_compile): clean. No codegen or build configured.
- Invariants encoded: text above the first marker is preserved byte-for-byte; no marker appends; first of several markers starts the replaced block; failed read sends no PATCH; empty successful read gives footer alone; marker is plain text; bad footer file exits 2 without gh.
- Pre-existing tests edited: none.
- Acceptance spec: `tests/acceptance/test_pr.py` is a unit-style spec run alone with `cd tests/acceptance && python3 -m unittest test_pr`: 17 OK.

## Bug regression at base
Base 35350a65ed472330de555c00bc53a8ad0950939d, scratch `regress-ENG-166` (removed), `python3 -m unittest test_pr.FooterTest.test_keeps_the_text_above_the_marker_and_replaces_the_block`: fails with `AssertionError: Tuples differ: (2, '') != (0, 'footer #57 rewritten')` (no `footer` subcommand at base).

## Mutation checks
Ran in the `mutate-ENG-166` scratch (branch tip, committed state identical to the task checkout; no dependencies to install; no codegen). `tree-record.sh` of the task checkout before and after: status listing empty both times, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. The task checkout was committed and clean when recorded. After the `pr.sh` edit that dropped the `-s`/`-f` checks, I copied the file into the scratch and re-ran the affected breaks. Each break was reset (`git diff --exit-code` clean).
- `pr.sh` splice writes footer only: fails the keep-above, no-marker, twice, plain-text, and failed-patch tests.
- No marker -> replace whole body (at=0) instead of append: `test_no_marker_appends_the_footer` fails.
- Last marker (`rfind`) instead of first: `test_marker_twice_replaces_from_the_first` fails.
- Failed read ignored (`gh pr view` result not tested): `test_failed_read_sends_no_patch` fails.
- Marker as regex (`re.search`, a working regex implementation): `test_marker_is_plain_text_not_a_pattern` fails.
- No newline strip: `test_empty_body_read_sends_the_footer_alone` and `test_no_marker_appends_the_footer` fail.
- Footer-file marker grep dropped: all four `test_bad_footer_file_is_a_usage_error_without_gh` rows (empty, no marker, near-miss marker, missing file) fail.
- PATCH failure ignored: `test_failed_patch_is_reported` fails.
- The base's behavior (the footer sent alone) is the "splice drops prefix" break; `test_keeps_the_text_above_the_marker_and_replaces_the_block` fails on it.
- Not covered: the prefix check (`head -c | cmp`) before the PATCH. The Python splice always keeps the prefix, so no input reaches the check. It is defense in depth the ticket asked for; no test fails it.

## Doc claims
- `docs/guide.md` PR row: "`pr.sh` (opens draft PRs, writes bodies, and repairs the stack footer below the marker with `footer`)" - true per `scripts/pr.sh` `footer`.
- `agents/rebase.md` step 2: "sends no update when the read fails" - `scripts/pr.sh` footer branch exits 1 before the `gh api` call (`test_failed_read_sends_no_patch`).
- `pr.sh` header: "a footer is never sent as the whole body" is narrowed to read and check failures; a body that was legitimately empty does get the footer alone.

## Unverified assumptions
None added; the ticket's two stand (fake `gh pr view` prints body plus a newline, fake `gh api` copies the `body=@` file).

## Invariant check
Rules agree across agents: rebase.md now matches the script contract; tech-lead.md unchanged (it writes whole bodies with `pr.sh body`). Merging stays gated: no create/ready/merge call added. Plugin paths use `${CLAUDE_PLUGIN_ROOT}`.

## Out-of-scope findings
None.
