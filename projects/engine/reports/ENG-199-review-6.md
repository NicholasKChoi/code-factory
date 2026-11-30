# ENG-199 review 6

Branch `eng-199-ticket-stage-file-overlap-depends-on`, tip `0355f78e1b117b327897b2c1db7cf8a6176f5c62`, base `origin/main` (`bb628173`). Full review of both commits. Scratch: `worktrees/review-eng-199-ticket-stage-file-overlap-depends-on`.

## Blocking findings

1. `docs/guide.md:146` - contract (text) - the `SA` row says the script adds "every non-integrated row", but `scripts/ticket-deps.py:109` skips every status in `lint.DONE` (integrated, superseded, discarded). By the guide's wording a superseded or discarded row that shares a file gets added, and the code never adds one. Direction: replace the cell's text with exactly:
   "`pipelines/standalone.md` and `pipelines/docs.md`: `agents/ticket.md` writes the ticket; the manager then runs `ticket-deps.py`, which adds to its `Depends on` every row not `integrated`, `superseded`, or `discarded` (ticket Scope, or the open PR's files) that shares a file with it, except `REPO.md` `hubFiles`, whose conflicts are left to the rebase agent; the row's `dependsOn` is that field"
   Facts the replacement keeps: the ticket agent writes the ticket; the manager then runs `ticket-deps.py`; it adds to `Depends on`; the sources are the ticket Scope or the open PR's files; the row shares a file; the `hubFiles` exception; hub conflicts are left to the rebase agent; the row's `dependsOn` is that field. The tools column (`ticket-lint.py`, `ticket-deps.py`, `checkout.sh`, `gh pr view` (read-only)) stays unchanged.

2. `tests/acceptance/test_hub_files_migration.py:56` - test - the mutation record has no break that fails on this assertion (`self.read()[2].startswith("hubFiles: []")`). The record still uses the line numbers from before the line was removed in `0355f78e`. Its row "hub:55, 56, 57, 58" covers what are now items 54-57, and lists failures at old 55 / 56 / 56 / 58. The item at old 57 (now 56) only fails at old 56, which is the `read()[:2]` assertion, not its own line. The item can fail by itself: insert a wrong first field line in the end-of-front-matter branch only, and lines 54, 55 and 57 still pass. Direction: in the `mutate-ENG-199` scratch, change `migrations/013-hub-files.sh:53` (`lines[end:end] = FIELD`) to `lines[end:end] = ["hubFiles: none\n"] + FIELD[1:]`. Before the break, line 2 of the migrated file starts with `hubFiles: []`. After it, line 2 starts with `hubFiles: none`, and the test fails at hub:56. Record that row. Restate every `hub:` row of the table at the current line numbers that `mutation-items.sh` prints (44, 49, 50, 54-57, 63, 65, 70, 74, 78, 82, 85, 86, 91, 92), with each failing `file:line` at the current numbering.

3. `tests/acceptance/test_ticket_deps.py:78` - test - Bug regression record. The implementer's report says the test was not run at the base. The only failure it claims there is the exit-code assertion at td:69 (the script is missing, exit 2), which is a setup failure, not the assertion that names the bug (no `Depends on` set). Direction: run `test_a_row_whose_ticket_scope_shares_a_file_is_added` at base `bb628173`, with the branch's test file copied into a scratch, and record the failing line. Then add the base-behavior mutation that common.md Tests requires for a Bug: replace the body of `scripts/ticket-deps.py` `main` (line 84) with `return 0`, so the script exits 0 and leaves the ticket alone, which is what the base does (nothing sets the dependency). Record its failure at td:78. Before the break the field is `ENG-1`; after it, the field is `none`.

## Acceptance criteria

1. Scope overlap adds the row and prints row and path: pass in the code (td:78, td:79; `main` lines 113-125). The base-run record is missing (finding 3).
2. PR-only file adds the PR's row (fake `gh`): pass (td:86, td:87, td:89. The Scope-only alternative fails at td:86 per the record).
3. `hubFiles` skips Scope and PR sides, and an empty `hubFiles` adds them: pass (td:96, td:98).
4. (respec 1) `hubFiles` parsed like `criticalPaths`: pass. `read_critical_paths(path, field)` is generalized in place (`ticket-lint.py:206`) and its `criticalPaths` default is unchanged. td:103-105 cover every block entry, the trailing comment, and not reading `criticalPaths`. `test_ticket_lint_spec.py` is not in the diff.
5. Finished rows, own row, and reached rows (direct and transitive) add nothing: pass (td:111, td:116, td:118).
6. `none` replaced, existing ids kept, no duplicates: pass (td:124, td:125, td:127; `add_dependency`).
7. A failed `gh` call exits 0, prints `unavailable`, and falls back to Scope: pass (td:135-137; `pr_files` and `main` lines 118-120).
8. (respec 1) Ticket stages call the script before adding the row, take `dependsOn` from the file, and state the hub exception: pass for `pipelines/standalone.md:47-54` and `pipelines/docs.md:43-50`, read against the script. `docs/guide.md` agrees except on the status set: **fail** (finding 1). `test_allow_coverage.py` with the rule present and removed: pass on the implementer's record. I ran no acceptance tests. The rule `Bash(python3 $scripts/ticket-deps.py *)` matches the prompt call form.
9. (respec 1) A REPO.md without `hubFiles` gives an empty list (`read_critical_paths` never enters the block, so it returns `[]`). Migration 013 and the `stateVersion: 13` bump are present, and `test_hub_files_migration.py` follows the pass-driver test. pd:126 asserts the template version equals the highest migration number. pass.
10. No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Rules agree across agents: holds. The standalone and docs pipelines agree with each other. `agents/ticket.md:21-25` (the agent sets sibling `Depends on`, and `sibling-overlap` is the backstop) stays consistent. `manage.md` has no conflicting statement of the SA `dependsOn` source. The one disagreement is the guide's status wording (finding 1).
- Merging stays gated: holds. The script calls only `gh pr view --json files`.
- State upgrades are never skipped: holds. `migrations/013-hub-files.sh` is added and `templates/REPO.md` is at `stateVersion: 13`.
- Plugin paths stay portable: holds (`${CLAUDE_PLUGIN_ROOT}/scripts/ticket-deps.py` in both pipelines).

## Pre-existing tests edited

`test_pass_driver_migration.py:118` changes `[1:]` to `[1:2]`, and `:126` changes the literal pin to the highest-migration rule. Both are in the test the ticket's Scope names for rewriting (`test_listing_headers_and_template`), and both make the same pin survive later migrations. They are allowed by the ticket's rule.

## Mutation record check

`mutation-items.sh <checkout> origin/main` prints `at 0355f78e1b117b327897b2c1db7cf8a6176f5c62 90a39e02d0bee123`, the same for the task checkout and the scratch. That equals the final-tip hash quoted in ENG-199-implementer-5.md, and no acceptance-test report of this ticket exists, so there is no stale-record finding. Row by row: every td and pd assertion has a row that fails on its own line. On the hub side, 63 and 70 are covered by the re-run breaks the Gaps paragraph describes. Item hub:56 has no row of its own (finding 2). I counted `test` and `row` items as covered through their assertions' rows.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Lint

`commands.lint` (`bash -n`, `py_compile`, `shellcheck -S warning` at `/usr/bin/shellcheck`): exit 0, no issues.

## Non-blocking notes

- `scripts/ticket-deps.py:111`: the cycle guard (`lint.reaches(deps, rid, mine)`) is stated in the header, but no test breaks it. Removing it fails no case. The ticket does not require the guard.
- `scripts/ticket-deps.py:105,113`: `depends_on` and `read_scope` on other rows' ticket files run outside the `try`. An unreadable or non-UTF-8 sibling ticket exits 1 with a traceback instead of a `ticket-deps.py:` message. The exit code is still non-zero.
- Neither pipeline bullet says what the manager does when the script exits 1 (LESSONS.md, script-contract entry). The ticket does not state it either. The case is unlikely, because the ticket file was just written.
- `add_dependency`: a field like `none (reason)` is not recognized as `none`, so it becomes `none (reason), ENG-1`.
- `test_ticket_deps.py:131`: `stub_gh({8: ...})` sets up a PR that no row references. It is dead data.
- The script reads dependencies from ticket files' `Depends on`, not the graph's `dependsOn` column, as ENG-194's `sibling_overlap` does. The two can differ if someone edits only one.
- The ticket agent writes the ticket against `origin/<base>`. A dependency the script adds afterwards means the ticket was not written against that task's tip. This follows from the design, not from a defect in the code.

## Coverage

Reviewed every file in `git diff origin/main...HEAD`: `commands/init.md`, `commands/upgrade.md`, `docs/guide.md`, `migrations/013-hub-files.sh`, `pipelines/docs.md`, `pipelines/standalone.md`, `scripts/allow.sh`, `scripts/ticket-deps.py`, `scripts/ticket-lint.py`, `templates/REPO.md`, and the three test files. I compared them with the ENG-194 helpers in `scripts/ticket-lint.py:82-227`, `migrations/012-pass-driver.sh`, and `tests/acceptance/test_pass_driver_migration.py`. I grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/` and `README.md` for `dependsOn`, `Depends on`, `hubFiles`, `ticket-deps` and `criticalPaths` readers. I did not run the acceptance tests (the review gate runs none). There was no UI inspection: `commands.preview` is empty and there is no browser UI. REPO.md Review checklist sections used: Every diff, Engine prompts, Scripts, Shared code. The LSP tool was not available.

## Required fixes

- [ ] docs/guide.md:146 - (text) Replace the `SA` row's middle cell with exactly: "`pipelines/standalone.md` and `pipelines/docs.md`: `agents/ticket.md` writes the ticket; the manager then runs `ticket-deps.py`, which adds to its `Depends on` every row not `integrated`, `superseded`, or `discarded` (ticket Scope, or the open PR's files) that shares a file with it, except `REPO.md` `hubFiles`, whose conflicts are left to the rebase agent; the row's `dependsOn` is that field". Leave the tools column as it is.
- [ ] tests/acceptance/test_hub_files_migration.py:56 - In the `mutate-ENG-199` scratch, change `migrations/013-hub-files.sh:53` to `lines[end:end] = ["hubFiles: none\n"] + FIELD[1:]` and record the failure at hub:56 (line 2 changes from `hubFiles: []` to `hubFiles: none`). Restate every `hub:` row of the Mutation checks table at the current line numbers (44, 49, 50, 54-57, 63, 65, 70, 74, 78, 82, 85, 86, 91, 92), each with a failing `file:line` on its own item.
- [ ] tests/acceptance/test_ticket_deps.py:78 - Run `test_a_row_whose_ticket_scope_shares_a_file_is_added` at base `bb628173` (the branch's test file copied into a scratch) and record the result. Add the base-behavior mutation: `scripts/ticket-deps.py` `main` (line 84) returns 0 at once, leaving the ticket untouched. Record that it fails at td:78 (field `ENG-1` before, `none` after).

## Verdict
verdict: REQUEST_CHANGES
tip: 0355f78e1b117b327897b2c1db7cf8a6176f5c62
text-only: no
