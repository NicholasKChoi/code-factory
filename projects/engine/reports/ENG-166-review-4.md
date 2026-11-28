# ENG-166 review 4

Branch `eng-166-rebase-footer-keeps-pr-body`, tip `f8d7923fca8947b0fc4ce983555becbea0108ebc`, base `origin/main` (35350a6). Full review (first review of the branch). Scratch `review-eng-166-rebase-footer-keeps-pr-body`.

**Verdict: REQUEST CHANGES**

The code is correct against the ticket. Two things block it. The mutation record leaves several assertions in the new `FooterTest` without a break of their own. One sentence in the `pr.sh` header says more than the code does.

## Blocking findings

1. `tests/acceptance/test_pr.py:171-202,209-224` - test - Several assertions the diff adds have no failing break in `ENG-166-implementer-3.md`. Each recorded break either fails a different assertion first or fails only at the base. These are the uncovered items:
   - `test_keeps_the_text_above_the_marker_and_replaces_the_block`: `call[:6] == [... "repos/owner/repo/pulls/57"]` and `self.args()[0][:5] == ["pr", "view", "57", "--repo", REPO]`. Every recorded break for this test fails the `sent_body()` assertion before these two run.
   - `test_failed_read_sends_no_patch`: `self.patches() == []`. The "failed read ignored" break makes the script exit 0 and fails the `(returncode, stdout)` tuple first. The no-PATCH assertion, the one the criterion is about ("a test fails if the footer is sent as the whole body on a failed read"), never runs under any recorded break.
   - `test_empty_body_read_sends_the_footer_alone`: `returncode == 0` and `len(self.patches()) == 1`. The only recorded break here, "no newline strip", fails the `sent_body()` assertion. Common.md requires a mutation for the rejected alternative this criterion names ("distinct from the failed read"). That alternative is treating an empty successful read as a failure, and the record has no such break.
   - `returncode == 0` in `test_no_marker_appends_the_footer`, `test_marker_twice_replaces_from_the_first`, and `test_marker_is_plain_text_not_a_pattern`. Every recorded break leaves the exit at 0 and fails on the body.
   - `test_bad_footer_file_is_a_usage_error_without_gh`: the final `self.gh_calls() == []`. Under the "grep dropped" break, the missing-file call exits 1 (the splice cannot open the file), so the test stops on `returncode == 2` before this assertion runs.

   Why it matters: an assertion with no break of its own is not shown to be able to fail (common.md, Tests).

   Direction: run and record one break per item, resetting the file between breaks, or delete the assertion. Breaks to use, all in `scripts/pr.sh` `footer`:
   - (a) `pr.sh:158`: change `"repos/$slug/pulls/$pr"` to `"repos/$repo/pulls/$pr"`. The asserted path goes from `repos/owner/repo/pulls/57` to `repos/github.com/owner/repo/pulls/57`, and `call[:6]` fails.
   - (b) `pr.sh:135`: drop `--repo "$repo"`. `args()[0][:5]` goes from `[pr, view, 57, --repo, REPO]` to `[pr, view, 57, --json, body]` and fails.
   - (c) For `test_failed_read_sends_no_patch`, first swap its two assertions so `self.patches() == []` comes before the tuple. The "failed read ignored" break then fails it: patches go from `[]` to one PATCH. Then record a break for the tuple: at `pr.sh:136`, print `failed: gh pr view` without the stderr line. Stdout goes from `failed: gh pr view: view boom` to `failed: gh pr view`.
   - (d) After the read at `pr.sh:138`, add `[[ -n $(<"$tmp/old") ]] || { echo "failed: empty body"; exit 1; }`. This treats an empty read as failed, the rejected alternative. The exit goes from 0 to 1 in the empty-body test.
   - (e) In the same place, add `[[ -n $(<"$tmp/old") ]] || { echo "footer #$pr rewritten"; exit 0; }`. The exit stays 0, the PATCH count goes from 1 to 0, and `len(self.patches()) == 1` fails.
   - (f) `pr.sh:154`: invert the check to `if ((keep > 0)) && head -c "$keep" "$tmp/old" | cmp -s -n "$keep" - "$tmp/new"; then`. The exit goes from 0 to 1 in the no-marker, twice, and plain-text tests, since each has text above the marker.
   - (g) Move the footer-file `grep` check (`pr.sh:67`) to just after the `gh pr view` read, as a working "validate after reading" order. Every row still exits 2, but `gh_calls()` goes from `[]` to one `pr view` call per run, and the final assertion fails.

2. `scripts/pr.sh:31-32` (the sentence ends on line 32) - contract (text) - The header sentence "A failed read, a failed check, or a failed PATCH prints one line `failed: <why>`, and the first two send no PATCH, so a footer is never sent as the whole body." is not true as written. A successful read of an empty body, or of a body that begins with the marker, sends the footer alone as the whole body. The same paragraph says so ("an empty body gives the footer alone"), so the header contradicts itself.

   Direction: replace that sentence with exactly this:

   "A failed read, a failed check, or a failed PATCH prints one line `failed: <why>`, and the first two send no PATCH, so a failed read never sends the footer as the whole body."

   Facts that must survive the edit:
   - all three failures print one `failed: <why>` line;
   - a read or check failure sends no PATCH;
   - the guarantee is about the failed read.

## Spec gaps

None.

## Acceptance criteria

| Criterion | Verdict | Evidence |
|---|---|---|
| Regression test fails at base; PATCHed body keeps the text above the marker, new footer below | pass (record gaps in finding 1) | `test_keeps_the_text_above_the_marker_and_replaces_the_block`. The base failure is recorded (`(2, '') != (0, 'footer #57 rewritten')`, no subcommand). The base-behavior break (footer sent alone) fails `sent_body()`. |
| No marker: footer appended, original unchanged above it | pass | `test_no_marker_appends_the_footer`; `pr.sh` splice `at = len(old)` |
| Marker twice: replaced from the first | pass | `test_marker_twice_replaces_from_the_first`; `bytes.find`; the `rfind` break is recorded |
| Failed read: no PATCH, `failed:` line, non-zero exit | pass (code); no-PATCH assertion lacks its own break (finding 1) | `pr.sh:135-138` exits 1 before the PATCH |
| Empty successful read gives the footer alone, distinct from a failed read | pass (code); rc and PATCH-count assertions lack breaks (finding 1) | `test_empty_body_read_sends_the_footer_alone` |
| Empty or marker-less footer file exits 2 with no gh call | pass | `pr.sh:67` (`grep -qF`, runs before any gh call); rows cover empty, no marker, near-miss, missing file |
| Marker with regex or glob characters matched as plain text | pass | `test_marker_is_plain_text_not_a_pattern` (`cf.*[stack]`, with a decoy that the regex matches); `re.search` break recorded; `grep -F` and `bytes.find` |
| rebase.md step 2 calls `pr.sh footer`, with no hand splice or `gh api` PATCH | pass | `agents/rebase.md:76-83`; `docs/guide.md` PR row updated |
| Existing tests pinning `pr.sh` usage or allow coverage keep their assertions | pass | No pre-existing test edited. `test_allow.py:112` and `test_checkout.py:2086` pin only the `pr.sh *` rule, which is unchanged (`allow.sh:85`). |
| No INVARIANTS.md regressions | pass | see below |

Invariants touched:
- **Rules agree across agents** holds. `rebase.md` matches the script contract. `tech-lead.md` steps 5-6 write whole bodies with `pr.sh body` and are unaffected. The rebase report's "footer updated" column is unchanged.
- **Merging stays gated** holds. The diff adds no `gh pr create`, `ready`, or `merge` call; the only call added is a `pulls/<n>` PATCH of `body`.
- **Plugin paths stay portable** holds. `rebase.md` uses `${CLAUDE_PLUGIN_ROOT}/scripts/pr.sh`.
- Not touched: State upgrades (no REPO.md field or state format change), No owner answer lost (no `bot/`), Refunds (not this repo).

Spec-checklist: every item holds. No Key surface is renamed, nothing out of scope is implemented, the project has no open question, and there is no new `pr create`/`ready`/`merge` call. LESSONS:
- Destructive step fails closed: the read, the splice (`keep=$(...) ||`), the check, and `mktemp` each stop on failure.
- Script contract stated: stdout forms, exit codes, the caller's handling ("record it in the report and go on"), and the allow group (`--with-prs`) are all present.
- CHANGELOG entry matches the whole diff.
- Git-version-dependent tests: none.

## Lint

`commands.lint` passes with exit 0 and no output, so shellcheck ran clean.

## Review bot

Skipped: `REPO.md` has no `reviewBot` block.

## Bot reconciliation

None.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- `pr.sh:154` prefix check: the same Python that writes `new` computes `keep`. A wrong `at` (for example 0) passes the check trivially, so the check guards the write but not the splice position, which is the failure mode it was meant for. An independent check would locate the marker a second way (for example `grep -bF`) and compare the result with `keep`. The implementer reports that no test reaches this check.
- `rebase.md:80` passes `<stackMarker>` unquoted. The current value `cf-stack` has no spaces; a marker with spaces would split into separate arguments and hit exit 2 (usage), which fails safe.
- On failure, `footer` prints `failed: ...` with no `footer #<pr>` prefix, unlike `body #<pr> failed:`. This matches `create`'s form and is acceptable.

## Coverage

Reviewed:
- `scripts/pr.sh` (whole file)
- `tests/acceptance/test_pr.py` (whole file)
- `agents/rebase.md` (Bookkeeping, frontmatter, Report back)
- `docs/guide.md` (PR and rebase rows)
- `CHANGELOG.md` entry
- `agents/tech-lead.md` footer statements
- `scripts/allow.sh` `pr.sh` rule
- tests that pin `pr.sh`

Searched `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and `scripts/` for footer statements; none other describe the repair. Ran no tests (acceptance files are acceptance-test's) and no mutations. REPO.md Review checklist: Every diff and Scripts sections applied; the Engine prompts sections also apply (`agents/rebase.md` changed) and hold, since the step runs inside the rebase agent's existing launch and inputs. No LSP was used.
