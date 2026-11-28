# ENG-166 review 8

Branch `eng-166-rebase-footer-keeps-pr-body`, tip `6f592f29907c447c9fd6b4b6344039429414b09b`, base `origin/main` (35350a6). Full review, as the manager asked. Previous review: review 6 at e266f9c (REQUEST CHANGES, this gate). Scratch `review-eng-166-rebase-footer-keeps-pr-body`.

**Verdict: APPROVE**

## Rework 2 required fixes

- Break `at = 0` at `scripts/pr.sh:148`: landed. It is recorded in `ENG-166-implementer-7.md`, run against 6f592f2. The tuple at `test_pr.py:174` still passes, and `sent_body()` at line 175 goes from `TEXT + FOOTER` to FOOTER alone. That is the core regression assertion, and the break reproduces the base's behavior.
- Table fold: landed. `test_splice_cases` (`test_pr.py:182-197`) has rows "no marker appends", "marker twice replaces from the first" and "marker is plain text". It loops over them with `subTest`, in the style of `test_bad_footer_file_is_a_usage_error_without_gh`. Each row's `sent_body()` assertion has its own break, re-recorded against the table:
  - "no marker appends": no-marker `at = 0`, and the newline strip removed.
  - "marker twice replaces from the first": `rfind`.
  - "marker is plain text": `re.search`, a working regex implementation and the rejected alternative.
  - `returncode == 0` on every row: success echo followed by `exit 1`.
- Delta e266f9c..6f592f2 touches only `tests/acceptance/test_pr.py` (16+/16-). `scripts/pr.sh` is unchanged.

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

| Criterion | Verdict | Evidence |
|---|---|---|
| Regression test fails at base; PATCHed body keeps the text above the marker and gets the new footer below | pass | `pr.sh:148-151` keeps `old[:at]`. Base failure recorded in implementer-3 (`(2, '') != (0, 'footer #57 rewritten')`, no `footer` subcommand at the base). Base-behavior break `at = 0` fails `sent_body()` at line 175 (implementer-7). |
| No marker: footer appended, original text unchanged above it | pass | `at = len(old)` when `find < 0`. Table row "no marker appends". Breaks: no-marker `at = 0`, newline strip. |
| Marker twice: replaced from the first occurrence | pass | `bytes.find`. Row "marker twice". Break: `rfind`. |
| Failed read: no PATCH, `failed:` line, non-zero exit | pass | `pr.sh:136-139` exits 1 before the splice. `test_failed_read_sends_no_patch` checks `patches() == []` first. Breaks c1 and c2 (implementer-5). |
| Empty successful read gives the footer alone, distinct from a failed read | pass | `test_empty_body_read_sends_the_footer_alone`. Breaks d, e (implementer-5) and newline strip (implementer-7). |
| Empty or marker-less footer file exits 2 with no `gh` call | pass | `pr.sh:68` `grep -qF` runs during argument parsing, before any gh call. The "grep dropped" break fails each row (implementer-3). Break g fails the final `gh_calls() == []`. |
| Marker with regex or glob characters matched as plain text | pass | Marker `cf.*[stack]` with decoy `<!-- cfX stack -->`, which `re.search` would match first. Python `bytes.find` and `grep -F` treat the marker as plain text. Break: `re.search`. |
| `rebase.md` step 2 calls `pr.sh footer`, with no hand splice or `gh api` PATCH | pass (review-checked prose) | `agents/rebase.md:76-83`, `docs/guide.md:150`. |
| Existing tests that pin `pr.sh` usage or allow coverage keep their assertions | pass | `git diff origin/main...HEAD -- tests/` adds only lines after line 124. No pre-existing test was edited. The allow rule `Bash(bash $scripts/pr.sh *)` (`allow.sh:85`) is unchanged. `test_allow_coverage.py` is recorded passing (19 OK) in implementer-7. |
| No INVARIANTS.md regressions | pass | See below. |

Mutation coverage, checked against implementer-3, -5 and -7 (every item of the implementer's tests):
- `test_keeps...`:
  - tuple: base run and break f.
  - `sent_body`: `at = 0`.
  - `call[:6]`: break a.
  - `args()[0][:5]`: break b.
- `test_splice_cases`: each row's `returncode` and `sent_body` are matched, as listed above.
- `test_failed_read...`: breaks c1 and c2.
- `test_empty_body...`: breaks d and e, and the newline strip.
- `test_failed_patch_is_reported`: "PATCH failure ignored" (implementer-3). The test and the PATCH code are unchanged since that run.
- `test_bad_footer...`: "grep dropped" for each row and the missing file, and break g.

No item lacks a break.

Invariants touched:
- **Rules agree across agents** holds:
  - `rebase.md` step 2 matches the `pr.sh footer` contract.
  - `tech-lead.md:141-175` (the whole-body footer, "from here to the end") agrees with it.
  - The report's "footer updated" column is unchanged (`rebase.md:89`).
  - `docs/guide.md:286` (the rebase row) still holds.
- **Merging stays gated** holds. The diff adds no `gh pr create`, `ready` or `merge` call; its only gh write is a `pulls/<n>` body PATCH.
- **Plugin paths stay portable** holds: `${CLAUDE_PLUGIN_ROOT}/scripts/pr.sh`.
- Not touched: State upgrades, No owner answer lost.

Spec-checklist: every applicable item holds.
- No Key surface changed.
- Nothing out of scope is implemented.
- No open questions.
- No new create, ready or merge call.
- The plugin path form is used.

LESSONS:
- Destructive step fails closed: mktemp, the read, the splice and the check each exit 1 before the PATCH. No `|| true` sits on the decision path.
- Script contract stated: header usage, stdout forms, exit codes, the caller's handling (`rebase.md:82-83`), and allow group `--with-prs`.
- CHANGELOG: I reread the whole entry against the whole branch diff. Each clause holds.
- Git-version tests: none. TMPDIR state: only a per-process `mktemp -d`.

Bug type:
- The base regression record is in implementer-3.
- The fix lands at the cause the ticket names: the prose splice in `rebase.md` step 2 moves into a tested script.

Doc claims: implementer-7 adds none. Earlier claims were re-read against the code and each holds:
- `pr.sh:26-39` (footer paragraph, exit codes)
- `rebase.md:78-83`
- `docs/guide.md:150`
- the CHANGELOG entry

## Lint

`commands.lint` in the scratch: exit 0, no output. shellcheck is present and clean.

## Review bot

Skipped: `REPO.md` has no `reviewBot` block.

## Bot reconciliation

None.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- `test_pr.py:193-197`: `self.sent` persists across table rows, and rows 1 and 2 expect the same body. Suppose a break made row 2 exit 0 without sending a PATCH. Row 2 would then read row 1's file and pass. The `rfind` break still fails the row, so no item is dead. Removing `self.sent` at the top of each row would close this.
- `pr.sh:155`: the prefix check uses the same `at` as the splice, so it cannot catch a splice position of 0. Reviews 4 and 6 already noted this.
- `pr.sh:2` and `allow.sh:13`: these headers still name only the tech-lead gate as `pr.sh`'s user. Neither claims exclusivity, so neither is false, but each could add rebase's footer repair.
- `pr.sh:35-39`: the exit-1 list leaves out a failed `mktemp` and a failed splice. Both do print `failed:` and exit 1.
- `rebase.md:80`: `<stackMarker>` is unquoted. A marker with spaces fails safe (exit 2).

## Coverage

Reviewed:
- `scripts/pr.sh`, whole file
- `tests/acceptance/test_pr.py`, whole file
- `agents/rebase.md`: frontmatter, Bookkeeping, Report back
- `docs/guide.md:150,286`
- `CHANGELOG.md` entry
- `agents/tech-lead.md` footer statements
- `scripts/allow.sh` pr.sh rule

Grep of `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` and `scripts/` for footer-repair statements: no others found.

Mutation records read: implementer-3, -5 and -7. I ran no tests and no mutations. REPO.md Review checklist applied: Every diff, Scripts, Engine prompts (Bot, Hook and Shared code are not touched). No LSP was used.
