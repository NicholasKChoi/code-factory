# ENG-199 review 8 (delta, rework 1)

Branch `eng-199-ticket-stage-file-overlap-depends-on`, tip `c07131d555ee0210af18ffdc51379c86b226b63f`, base `origin/main` (`bb628173`). Delta from the tip I bounced in review 6 (`0355f78e`). Scratch: `worktrees/review-eng-199-ticket-stage-file-overlap-depends-on`.

Review 6 was my bounce, so this review checks that each Required fix landed and that the change touches nothing else. `git diff 0355f78e..HEAD` changes `docs/guide.md` only, one line (146).

## Blocking findings

None.

## Required fixes check

1. `docs/guide.md:146` (text): landed verbatim. The middle cell now reads "every row not `integrated`, `superseded`, or `discarded`". Every other fact in the cell is unchanged: the ticket agent writes the ticket, the manager runs `ticket-deps.py`, the sources are the ticket Scope or the open PR's files, the `hubFiles` exception, hub conflicts go to the rebase agent, and `dependsOn` is that field. The tools column is unchanged. The cell now matches `scripts/ticket-deps.py`, which skips every status in `lint.DONE`.
2. `tests/acceptance/test_hub_files_migration.py:56`: landed. Implementer-7 records the dictated break (`migrations/013-hub-files.sh:53` set to `["hubFiles: none\n"] + FIELD[1:]`), and it fails at hub:56. The `hub:` rows are restated at the current numbering. Rows 44, 49, 50, 54-57, 63, 65, 70, 74, 78, 85, 86, 91 and 92 each fail on their own line. `hub:82` (the `subTest` row loop) has no row of its own. Review 6 counts row items as covered through their assertions' rows, and the usage-exit break at hub:85 fails both subtests. So I count it as covered (see notes).
3. `tests/acceptance/test_ticket_deps.py:78`: landed. The base run at `bb628173`, with the branch test copied in, is recorded. It fails at td:69 because the script does not exist at the base, and the base can give no other failure. The base-behavior mutation (`main` returns 0 at once) is recorded failing at td:78 (`none` != `ENG-1`), on the assertion that names the bug.

## Mutation record check

`mutation-items.sh <scratch> origin/main` prints `at c07131d555ee0210af18ffdc51379c86b226b63f 90a39e02d0bee123`. That equals the hash quoted in implementer-7, and in implementer-5 for the earlier tip. No acceptance-test report of this ticket exists, so there is no stale record. The test files did not change after `0355f78e`, so the td and pd rows that review 6 accepted from implementer-5 still stand.

## Acceptance criteria

1. Scope overlap adds the row and prints row and path: pass (td:78, td:79). The base record and the base-behavior mutation are now present.
2. PR-only file adds the PR's row: pass (unchanged since review 6).
3. `hubFiles` skips both sides, and empty `hubFiles` adds them: pass (unchanged).
4. (respec 1) `hubFiles` parsed like `criticalPaths`: pass (unchanged).
5. Finished, own, and reached rows add nothing: pass (unchanged).
6. `none` replaced, ids kept, no duplicates: pass (unchanged).
7. A failed `gh` call gives `unavailable`, exit 0, and the Scope fallback: pass (unchanged).
8. (respec 1) Pipeline stages, guide agreement, allow rule: pass. The guide's status wording now matches the script.
9. (respec 1) Missing `hubFiles`, migration, version rule: pass (unchanged).
10. No INVARIANTS.md regressions: pass.

## Invariants touched

- Rules agree across agents: holds. The guide now agrees with the script and with both pipelines.
- Merging stays gated, State upgrades are never skipped, Plugin paths stay portable: hold. The delta does not touch them.

## Lint

`commands.lint` (`bash -n`, `py_compile`, `shellcheck -S warning`): exit 0, no issues.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `test_hub_files_migration.py:82`: the subTest loop has no restated row. Its two rows (no args, two args) both fail on the hub:85 break. A break that fails only one of them (accepting two args) would show each row is live on its own. Both rows can fail, so this is not a dead row.
- Review 6's non-blocking notes stand (the cycle-guard break, tracebacks on unreadable sibling tickets, no exit-1 handling in the pipelines, `none (reason)`, dead `stub_gh` data at td:131).

## Coverage

Delta `0355f78e..c07131d5`: `docs/guide.md` only. I checked implementer-7's Mutation checks and base-run record against `mutation-items.sh` output. Test files are identical across the delta, so the branch-wide test Bar check from review 6 still holds. I ran no acceptance tests. There was no UI inspection: `commands.preview` is empty and the change has no browser UI. The LSP tool was not available.

## Verdict
verdict: APPROVE
tip: c07131d555ee0210af18ffdc51379c86b226b63f
