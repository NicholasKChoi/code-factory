# ENG-166 implementer 7 (Rework 2)

- Ticket ENG-166, branch `eng-166-rebase-footer-keeps-pr-body`, tip `6f592f29907c447c9fd6b4b6344039429414b09b` (one commit on e266f9c), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-166-rebase-footer-keeps-pr-body`.
- Own-commit check: skipped, the checkout held no `origin/<branch>` ref before the call. The call printed `reused ... e266f9c`.

## Files touched
- `tests/acceptance/test_pr.py`: folded `test_no_marker_appends_the_footer`, `test_marker_twice_replaces_from_the_first` and `test_marker_is_plain_text_not_a_pattern` into one `test_splice_cases` with a subTest table. The rows are "no marker appends", "marker twice replaces from the first" and "marker is plain text". Nothing else changed. `scripts/pr.sh` is untouched.
- Ticket: Rework 2 boxes ticked.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_pr.py`: 15 run, OK. This is the single-file form of `commands.acceptance`, with no `acceptanceSetup` set.
- `test_allow_coverage.py`: 19 run, OK.
- `commands.unit` (`bot/tests`): 113 run, OK, 36 skipped (discord.py not installed locally).
- Lint: exit 0.
- Codegen and build are not set.
- Invariants encoded: the text above the marker survives, the first marker occurrence starts the replaced block, a marker matches as plain text, and an absent marker appends.

## Mutation checks
Run in scratch `mutate-ENG-166` (a clean copy of the committed tip). I edited `scripts/pr.sh`, ran `test_pr.py`, and reset it each time. `git diff --exit-code` passed after the run. I removed the scratch afterwards. No provisioning was needed (stdlib only).

`tree-record.sh` on the task checkout, before and after: listing empty both times (the change was committed first), hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. They match.

| Break | Test and row | Failing assertion |
|---|---|---|
| `pr.sh:148` `at = old.find(...)` replaced by `at = 0` (the base's behavior; the prefix check is skipped, exit stays 0) | `test_keeps_the_text_above_the_marker_and_replaces_the_block`, line 175 | `sent_body()` goes from `TEXT + FOOTER` to `'<!-- code-factory:stack -->\n---\nStack: #1, #2\n'` (FOOTER alone). The line 174 tuple still passes. The same break also fails all three table rows on `sent_body()`. |
| No-marker branch `at = len(old)` replaced by `at = 0` | `test_splice_cases`, row "no marker appends" only | `sent_body()` is FOOTER alone, not `TEXT + FOOTER` |
| Newline strip removed (`if old.endswith(b"\n"): old = old[:-1]` replaced by `pass`) | row "no marker appends", and `test_empty_body_read_sends_the_footer_alone` | Row: an extra `\n` before the marker. Empty-body test: `'\n<!-- ...'` is not `FOOTER`. |
| `find` replaced by `rfind` | row "marker twice replaces from the first" only | The sent body keeps `old\n<!-- code-factory:stack -->` before the new footer |
| `find` replaced by `re.search(marker, ...)` (the rejected pattern alternative, a working implementation) | row "marker is plain text" only | The body loses the `cfX stack` decoy block (`keep\n<!-- cf.*[stack] -->\nnew\n`) |
| Break (f): success echo followed by `exit 1` | every row (`1 != 0`), plus the empty-body test and the keeps test | `assertEqual(returncode, 0)` fails on each row. This break stands in for the inverted prefix check, which this tool cannot reproduce exactly. It is the same `returncode == 0` assertion. |

Breaks (a) to (e) and (g) from implementer-5 cover tests I did not change (`test_failed_read_sends_no_patch`, the empty-read test and `test_bad_footer_file_is_a_usage_error_without_gh`). Their records stand.

## Doc claims
None added or changed.

## Pre-existing tests edited
None. All three folded tests were added on this branch.

## Invariants
Unchanged, since only a test changed.

## Out-of-scope findings
The notes in review 6 stand: the prefix check cannot catch a splice position of 0 (the `at = 0` break shows it), and `<stackMarker>` is unquoted in `rebase.md:80`.

## Status
`needs_review`
