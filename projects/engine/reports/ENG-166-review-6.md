# ENG-166 review 6

Branch `eng-166-rebase-footer-keeps-pr-body`, tip `e266f9c398215b5d81c5cfaf7beed6a7b83d6c30`, base `origin/main` (35350a6). Full review, as the manager asked (the previous review, review 4 at f8d7923, was this gate's). Scratch `review-eng-166-rebase-footer-keeps-pr-body`.

**Verdict: REQUEST CHANGES**

Both Rework 1 fixes landed. The header sentence matches the required text word for word, and breaks (a) to (g) are recorded in `ENG-166-implementer-5.md` with their before and after values. The code is still correct against the ticket. Two test findings block the merge. Review 4 should have caught both.

## Rework 1 required fixes

- Breaks (a) to (g): landed. Each one is recorded against e266f9c, names the assertion it fails, and gives the before and after values. `test_failed_read_sends_no_patch` now checks `patches() == []` before the tuple (`test_pr.py:197`).
- Header text: landed verbatim at `scripts/pr.sh:31-33`. All three facts survive: every failure prints one `failed: <why>` line, read and check failures send no PATCH, and the guarantee covers the failed read.
- The delta f8d7923..e266f9c touches only those two places.

## Blocking findings

1. `tests/acceptance/test_pr.py:175` - test - The core regression assertion, `self.assertEqual(self.sent_body(), TEXT + FOOTER)` in `test_keeps_the_text_above_the_marker_and_replaces_the_block`, has no failing break of its own in any implementer report.
   - The recorded "base's behavior" break is "`pr.sh` splice writes footer only". The record says it also fails `test_failed_patch_is_reported`. That can only happen if the prefix check at `pr.sh:155` fired: with the check skipped, the PATCH fails with `patch boom`, and that test would pass. So under this break `test_keeps...` exits 1 with `failed: new body does not begin ...` and fails the `(returncode, stdout)` tuple at line 173. Line 175 never runs.
   - No other recorded break changes the bytes this test sends while leaving the exit at 0. Breaks (a) and (b) leave the body intact. `rfind`, `re.search` and the no-marker `at = 0` change nothing for a body with one plain marker. The newline strip only affects bytes after the marker.
   - Why it matters: this is the assertion the Bug is about (the text above the marker survives), and nothing shows it can fail (common.md, Tests; review.md Contract). Review 4 counted it as covered by mistake.
   - Direction: record this break, a working reproduction of the base's behavior. At `scripts/pr.sh:148`, replace `at = old.find(marker.encode())` with `at = 0`. Then `keep` is 0, `((keep > 0))` at line 155 skips the prefix check, and the PATCH sends the footer alone. The precondition holds: the stored body has `TEXT` above the marker, so the expected value is not the footer alone. The exit stays 0 with `footer #57 rewritten`, so line 173 passes, and `sent_body()` goes from `TEXT + FOOTER` to `FOOTER`, so line 175 fails. Add the before and after values to the implementer report. This break also shows the prefix check does not catch a zero splice position (review 4 note 1). That note stays non-blocking.

2. `tests/acceptance/test_pr.py:181-189,209-214` - convention - `test_no_marker_appends_the_footer`, `test_marker_twice_replaces_from_the_first` and `test_marker_is_plain_text_not_a_pattern` are three added blocks that differ only in input and expected value. Each one sets a body (and, in the third, a marker and footer), calls `footer_run`, asserts `returncode == 0`, and compares `sent_body()` to an expected string. The review Bar makes three or more such blocks blocking (common.md, Tests: "Cases that differ only in input and expected value are rows in one table").
   - Direction: fold them into one test, for example `test_splice_cases`. It loops over rows `(case, marker, footer, body, expected)` inside `with self.subTest(case=case):`, which is the `subTest` style `test_bad_footer_file_is_a_usage_error_without_gh` already uses at `test_pr.py:217-221`. Each row does `self.write_footer(footer)`, `self.gh_pr(body)`, asserts `self.footer_run(marker).returncode == 0`, then asserts `self.sent_body() == expected`. Name the rows after the criteria: "no marker appends", "marker twice replaces from the first", "marker is plain text".
   - Each row then needs its own break in the new implementer report. The existing breaks map one to a row. The no-marker `at = 0` break and the newline-strip break cover "no marker". `rfind` covers "twice". `re.search` covers "plain text". Break (f), the inverted check, covers `returncode == 0` on every row. Re-run them against the table, since the test changed after they were recorded.
   - `test_keeps...` and `test_empty_body_read_sends_the_footer_alone` carry extra assertions (call arguments, PATCH count) and stay separate.

## Spec gaps

None.

## Acceptance criteria

| Criterion | Verdict | Evidence |
|---|---|---|
| Regression test fails at base; PATCHed body keeps text above the marker, new footer below | fail (finding 1) | The code is right (`pr.sh:148-151` keeps `old[:at]`). The base failure is recorded in implementer-3 (`(2, '') != (0, 'footer #57 rewritten')`). But the `sent_body()` assertion has no break of its own. |
| No marker: footer appended, original unchanged above | pass | `at = len(old)` when `find < 0`. Test at line 181 (to become a table row, finding 2). Breaks: no-marker `at = 0`, newline strip, (f). |
| Marker twice: replaced from the first | pass | `bytes.find`. The `rfind` break is recorded. |
| Failed read: no PATCH, `failed:` line, non-zero exit | pass | `pr.sh:136-139` exits 1 before the PATCH. Breaks c1 (`patches()` 0 -> 1) and c2 (stdout) are recorded. |
| Empty successful read gives the footer alone, distinct from a failed read | pass | `test_empty_body_read_sends_the_footer_alone`. Breaks d (exit 0 -> 1), e (PATCH count 1 -> 0) and newline strip are recorded. |
| Empty or marker-less footer file exits 2 with no gh call | pass | `pr.sh:68` `grep -qF` runs before any gh call. "Grep dropped" fails each row; (g) fails the final `gh_calls() == []`. |
| Marker with regex or glob characters matched as plain text | pass | `cf.*[stack]` with a decoy; the `re.search` break is recorded. |
| `rebase.md` step 2 calls `pr.sh footer`, with no hand splice or `gh api` PATCH | pass | `agents/rebase.md:76-83`; `docs/guide.md:150`. |
| Existing tests pinning `pr.sh` usage or allow coverage keep their assertions | pass | No test that predates the branch was edited. The only reordered assertion (`test_failed_read_sends_no_patch`) was added on this branch, and Rework 1 required the reorder. |
| No INVARIANTS.md regressions | pass | See below. |

Invariants touched:
- **Rules agree across agents** holds. `rebase.md` step 2 matches the `pr.sh footer` contract. `tech-lead.md:141-175` (whole-body footer, "from here to the end") agrees with it. The rebase report's "footer updated" column is unchanged (`rebase.md:89`).
- **Merging stays gated** holds. The diff adds no `gh pr create`, `ready` or `merge` call; the only gh write is a `pulls/<n>` PATCH of `body`.
- **Plugin paths stay portable** holds: `${CLAUDE_PLUGIN_ROOT}/scripts/pr.sh`.
- Not touched: State upgrades, No owner answer lost, Refunds.

Spec-checklist: every applicable item holds. No Key surface changed, nothing out of scope is implemented, no open question is answered with an invented constant, and no new create, ready or merge call was added.

LESSONS:
- Destructive step fails closed: mktemp, the read, the splice and the check each exit 1 before the PATCH.
- Script contract stated: header lists the stdout forms, the exit codes and the caller handling; the allow group is `--with-prs`.
- CHANGELOG: reread the whole entry against the whole diff; it matches.
- Git-version tests: none.

Doc claims: I checked the header sentence (`pr.sh:26-33`), the exit-code paragraph (`pr.sh:35-39`), `rebase.md:78-83`, the `docs/guide.md:150` `pr.sh` description and the CHANGELOG entry against the code. Each is true.

## Lint

`commands.lint` in the scratch: exit 0, no output (shellcheck present and clean).

## Review bot

Skipped: `REPO.md` has no `reviewBot` block.

## Bot reconciliation

None.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- `pr.sh:155`: the prefix check is computed from the same `at` as the splice, so it cannot catch a wrong splice position of 0. The finding 1 break shows this. Review 4 note 1 already covers it.
- `pr.sh:35-39`: the exit-1 list leaves out a failed `mktemp` and a failed splice, though both print `failed:` and exit 1. The list says less than the code does, not more.
- `rebase.md:80`: `<stackMarker>` is unquoted. A marker with spaces would split into several arguments and exit 2, which fails safe.

## Coverage

Reviewed:
- `scripts/pr.sh` (the whole `footer` path and the header)
- `tests/acceptance/test_pr.py` (whole file)
- `agents/rebase.md` (frontmatter, Bookkeeping, Report back)
- `docs/guide.md:150`
- the `CHANGELOG.md` entry
- `agents/tech-lead.md` footer statements

I grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` and `scripts/` for footer-repair statements and found no others. Mutation records read: `ENG-166-implementer-3.md` and `-5.md`. I ran no tests and no mutations. REPO.md Review checklist: the Every diff, Scripts and Engine prompts sections were applied and hold. No LSP was used.
