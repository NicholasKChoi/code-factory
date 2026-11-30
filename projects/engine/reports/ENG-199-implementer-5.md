# ENG-199 implementer report 5

Ticket ENG-199, branch `eng-199-ticket-stage-file-overlap-depends-on`, tip `0355f78e1b117b327897b2c1db7cf8a6176f5c62` (two commits over main `bb628173`: the earlier run's feature commit a3f39a7e, and this pass's commit dropping the precondition assertion `assertNotEqual(BEFORE, FULL)` from the hubFiles migration test).
Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-199-ticket-stage-file-overlap-depends-on`

## Files touched (vs main)
- `scripts/ticket-deps.py`: new; adds open rows sharing a Scope or PR file to the ticket's `Depends on`.
- `scripts/ticket-lint.py`: `read_critical_paths(path, field="criticalPaths")` generalized.
- `scripts/allow.sh`: allow rule and header mention.
- `templates/REPO.md`: `hubFiles: []` and `stateVersion: 13`.
- `migrations/013-hub-files.sh`: adds `hubFiles: []` to REPO.md.
- `pipelines/standalone.md`, `pipelines/docs.md`: `## ticket` Depends on bullet runs the script, `dependsOn` from the ticket file, hub exception.
- `commands/init.md`: `hubFiles` reader line and allow list. `commands/upgrade.md`: Permissions cost list.
- `docs/guide.md`: SA row.
- `tests/acceptance/test_ticket_deps.py`, `tests/acceptance/test_hub_files_migration.py`: new.
- `tests/acceptance/test_pass_driver_migration.py`: stateVersion pin becomes the highest-migration rule.

## Tests
- Full `python3 -m unittest discover -s tests/acceptance`: 970 tests, OK. `commands.unit` (bot tests) not run: untouched by this change.
- test_ticket_deps (9 tests) encodes: Scope-share adds the row; a PR-only file adds the PR's row; hubFiles skip on Scope and PR sides, with empty hubFiles adding them; block-list hubFiles read fully, not criticalPaths; finished and own rows add nothing; reached rows not re-added; `none` replaced and ids appended without duplicates; failed gh gives `unavailable` and Scope fallback, exit 0; unreadable graph or ticket exits 1.
- Acceptance spec files added: `tests/acceptance/test_ticket_deps.py` and `test_hub_files_migration.py`; command `python3 -m unittest discover -s tests/acceptance -p <file> -k <name>`, passes. `test_allow_coverage.py` passes, and fails with `python3 ticket-deps.py: no allow.sh rule matches and the script is not exempt` when the allow.sh rule is deleted (checked in the scratch).

## Pre-existing tests edited
- `test_pass_driver_migration.py:test_listing_headers_and_template`: `stateVersion: 12` literal pin replaced by "equals highest migration number" (ticket Scope allows it); the listing assertion slices `[1:2]` since 013 now also lists once the version is set to 11.

## Doc claims
- `scripts/ticket-deps.py` header: contract text; each sentence matches `main`, `pr_files`, `add_dependency`.
- Pipelines and guide prose: "adds to the ticket file's `Depends on` every row not yet integrated/superseded/discarded ... shares a file ... hub files skipped" is made true by `main` in `scripts/ticket-deps.py` (DONE filter, `scope -= hubs`, `theirs - hubs`). One narrowing worth knowing: the script also skips a row that already depends on the ticket (cycle guard).

## Pinned outputs
None.

## Bug regression
Regression test: `tests/acceptance/test_ticket_deps.py` (all cases). At base `bb628173` (main) `scripts/ticket-deps.py` does not exist, so every case fails at its first assertion `self.assertEqual(done.returncode, 0, ...)` (line 69; python exits 2: cannot open file). I did not run the test in a separate regress scratch; the failure follows from the script's absence at base (`git ls-tree bb628173 scripts/ticket-deps.py` is empty by the diff stat).

## Mutation checks
`mutation-items.sh` line: `at a3f39a7efdaf335c2a5be51f5deedfea4c491152 eb82c7dca811e640`; the final tip gives `at 0355f78e1b117b327897b2c1db7cf8a6176f5c62 90a39e02d0bee123`: the hash differs because the migration test lost one line (every hub row below is one line lower than the table's `hub:` numbers after line 48; no other item text changed, and I reran the hub breaks for the shifted test file after the edit: count check now fails at hub:63 under a doubled FIELD, existing-field check at hub:70). Ran in scratch `mutate-ENG-199` (no dependency install needed: stdlib only, codegen empty). `tree-record.sh` of the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing both times, identical.

Failing lines are in the item's own test file (`td` = test_ticket_deps.py, `hub` = test_hub_files_migration.py, `pd` = test_pass_driver_migration.py).

| Item | Break (production line) | Failed at |
|------|------|------|
| td:69 | covered by every row (exit code) | every row |
| td:78 | ticket-scope set emptied (`from_ticket`) | td:78 |
| td:79 | output wording `depends on` -> `needs` | td:79 |
| td:86 | `from_pr` made empty (Scope-only alternative) | td:86 |
| td:87 | `PR %s` -> `pr %s` | td:87 |
| td:89 | gh `--repo` slug replaced | td:89 |
| td:96 | hub subtraction removes only `src/first.py` | td:96 |
| td:98 | hub set read as empty (`hubFiles` ignored) | td:98 |
| td:103 / 104 / 105 | hub set minus first entry / minus last entry (trailing comment) / plus criticalPaths entries | td:103 / td:104 / td:105 |
| td:111 | each of integrated, superseded, discarded dropped from DONE; own-row skip and reflexive reach check both removed | td:111 (four breaks) |
| td:116 | reach check removed | td:116 |
| td:118 | direct-only reach (rejected alternative to transitive) | td:118 |
| td:124 | `none` kept | td:124 |
| td:125 | existing ids replaced instead of appended | td:125 |
| td:127 | duplicate guard bypassed for ENG-1 | td:127 |
| td:135 | failed-gh row skipped (no Scope fallback) | td:135 |
| td:136 | `unavailable:` -> `unavail:` | td:136 |
| td:137 | origin text `ticket` -> `file` | td:137 |
| td:146 / td:147 | exit 1 -> 0 / message prefix changed | td:146 / td:147 |
| hub:44 | covered by every migrate() call | all hub rows |
| hub:48, 50, 51 | `after criticalPaths` insertion shifted one line up; wording changed | hub:51 / hub:50 (hub:48 is a precondition on the template: it fails if template lacks hubFiles block, not by a break) |
| hub:55, 56, 57, 58 | end-of-front-matter message; inserted before the closing marker; inserted at line 1; extra line appended | hub:55 / hub:56 / hub:56 / hub:58 |
| hub:64, 66, 71 | existing-field guard disabled | hub:66 |
| hub:75, 79 | missing REPO.md writes a file; no-front-matter appends field | hub:75 / hub:79 |
| hub:83-87 | exit 2 -> 1; usage text changed | hub:86 / hub:87 |
| hub:92, 93 | `required: no` -> yes; `unattended: yes` -> no | hub:92 / hub:93 |
| pd:118 | 012 header `required: no` -> yes (listing shows required) | pd:118 |
| pd:126 | template stateVersion 13 -> 12 | pd:126 |

Gaps resolved: the hub filter on the PR side and row-Scope side is redundant with the filter on the ticket's own Scope, so td:98 is failed by ignoring hubFiles entirely. The former hub:48 (precondition assertion) had no failing break and was deleted; the former hub:64 and hub:71 now fail on their own breaks (doubled FIELD at the new line 63; guard that only recognizes `hubFiles: []` at the new line 70).

## Codegen, build, lint
codegen and build not set. Lint: `bash -n` over scripts and migrations, `py_compile` over scripts and tests, `shellcheck -S warning`: all exit 0. No stray changes in `git status`.

## Invariant check
Rules agree across agents: pipelines, guide, init, upgrade all state the call and hub exception. Merging stays gated: only read-only `gh pr view`. State upgrades: migration 013 plus template bump. Plugin paths: prompts use `${CLAUDE_PLUGIN_ROOT}`.

## Unverified assumptions
No additions beyond the ticket's `gh pr view --json files` assumption; the fake `gh` in `test_ticket_deps.py` stands in for it.

## Out-of-scope findings
None. Mechanical: the factory's own `hubFiles` is set through the ticket's `On merge` (docs/guide.md, commands/manage.md), not done here.

## Verdict
verdict: needs_review
tip: 0355f78e1b117b327897b2c1db7cf8a6176f5c62
