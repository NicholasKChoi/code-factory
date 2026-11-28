# ENG-154 review 6

- Branch `eng-154-drive-loop-runs-pass-driver`, tip `cc39ba8fb63c7010838ab2dfeabc81bb63c16588`, base `origin/main` (0793c9f). Full review (first review of this branch).
- Scratch: `worktrees/review-eng-154-drive-loop-runs-pass-driver` (removed after this report).

## Blocking findings

None in the code. The one gap is in the spec (below), and it is why the verdict is NEEDS_SPEC.

- tickets/ENG-154 Acceptance criteria 12 and 13, Scope 6 and 8 - contract (spec) - the ticket requires `migrations/011-pass-driver.sh`, template `stateVersion: 11`, and "a REPO.md at stateVersion 10 lists 011". On `origin/main`, `migrations/011-design-questions.sh` already exists and `templates/REPO.md` is already at `stateVersion: 11`. So criterion 13's "templates/REPO.md has stateVersion: 11" holds at the base, and the change must break it. A second 011 would also break Scope 8's `test_task_clones_migration.py` premise and commands/upgrade.md "Writing a migration" ("numbered one above the last"). The branch ships `migrations/012-pass-driver.sh` and `stateVersion: 12`, and its test lists 012 as `optional` at stateVersion 11. That is the only numbering that works, and the code is right under it. But criteria 12 and 13 fail as written, so the ticket must be renumbered before they can pass. Direction: re-spec the ticket text only. No code change is expected.

## Acceptance criteria

1. Driver runs for `run`, no session, agent lines before the `session=driver` pass line, totals: **pass**. drive-loop.sh:524-538 and 562. test_drive_loop.py:1309-1323 asserts `prompts == [DISCOVER]` (no pass session), the order, the verbatim pass line, and the final total.
2. `changed=` from the fingerprint, not `changed:`: **pass**. drive-loop.sh:547-549. Both rows are in the table at test_drive_loop.py:1325-1337, and the rejected alternative B8 fails both.
3. Exit 10 runs the session as the same pass, with the non-pass line, one pass line, and both costs: **pass**. drive-loop.sh:532-545. Test at 1339-1357, total 0.55. B14 (next pass number) fails at 1353.
4. (respec 1) The exit-10 `changed=` baseline is the pre-driver fingerprint: **pass**. `before` is taken once at :511 and not retaken. The graph, ticket, and nothing rows are at 1359-1371, and B18 fails them.
5. (respec 1) Usage limit: **pass**. The pass line comes before the wait (:562 then :579). The cost is added at :531. `n - 1` keeps the pass off the cap. The 3-wait cap is reused. The reset is chosen in `summarize_driver` (:260-263): a future epoch is used, and anything else is now+3600. Tests at 1373-1402 (rows for future, capped, unknown, past, and missing) and 1404-1414 (three in a row, then the failed-pass path).
6. (respec 1) Other non-zero exits are failed passes, with agent lines, cost, `error=` reason or exit/signal, retry once, then exit 1 with the rerun marker: **pass**. Code at :264-265 and :591-607. Tests at 1416-1447.
7. Driver env and CLAUDE_ARGS equal to the session flags for each plugin-list case, and sessions have no CLAUDE_ARGS: **pass**. `driver_args` (:208-210) is built from the same `plugin_args`/`mcp_args`/`settings_args` that `run_claude` uses. The test at 1449-1475 compares against the session's actual argv with `-p`, `--model`, `--output-format`, and `--verbose` removed. The loop's `ENABLE_CLAUDEAI_MCP_SERVERS=true` makes the `false` assertion able to fail.
8. No lock descriptor reaches the driver: **pass**. `9>&-` at :235. Test at 1477-1487: `lock_fds == 0`, and a lingering child plus a non-blocking flock after the loop.
9. (respec 1) An earlier cap marker does not cap a driver pass: **pass**. `cap_hit` and `unfinished_agents` are gated on `driven` (:552-561). Test at 1489-1498 asserts first that the marker is still present.
10. Driver never called for session, missing field, unrecognized value, missing REPO.md, `--lean`, a non-`run` pick, or discovery: **pass**. Table at 1500-1516. Discovery is covered at 1313 (`discover_at_start` still calls `run_claude`).
11. Read once per loop: **pass**. The `awk` at :109-111 runs before the loop. Test at 1518-1523, and B59 (reread per pass) fails it.
12. (respec 1) `migrations/011-pass-driver.sh` behavior: **fail as written**. The behavior is delivered by `migrations/012-pass-driver.sh` and tested in test_pass_driver_migration.py:64-102: all three anchors with whole-file comparison, a second run unchanged, an existing value kept byte-identical, missing file and no front matter. The file name the criterion states cannot exist (spec gap).
13. (respec 1) Listing at stateVersion 10 lists 011, and the template is at `stateVersion: 11`: **fail as written**. Delivered as a listing at 11 that lists 012, with the headers and `stateVersion: 12` (test_pass_driver_migration.py:112-125). Template at 11 is the base state (spec gap).
14. (respec 1) `allow.sh` with no flags adds the `run-pass.py` rule: **pass**. allow.sh:78, test_allow.py:116-120.
15. (respec 1) upgrade.md lists and init.md base group name `run-pass.py`: **pass**. upgrade.md:38, 47, and 67; init.md:178.
16. Existing tests keep their assertions, and the default `session` runs sessions: **pass**. The only pre-existing edits are the helpers Scope 8 allows (`STUB` records one new key, and `drive`/`start` take a `plugin` parameter). No assertion or expected value changed.
17. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- **State upgrades are never skipped**: holds. There is a new template field, a migration, and a stateVersion bump to 12 (numbering per the spec gap).
- **Merging stays gated**: holds. The loop only starts `run-pass.py`, and no gh call is added in scripts/.
- **Rules agree across agents**: holds. I grepped every list of no-flag scripts (allow.sh header and rules, upgrade.md lookup, no-flag, and cost lists, init.md base group); all name `run-pass.py`. No other list exists in agents/, commands/, pipelines/, references/, or docs/.
- **Plugin paths stay portable**: holds. The commands edits add bare script names.

## Contract checks

- The run-pass.py contract matches what the loop consumes. Its header (run-pass.py:11-60) and `main` (:1612-1623) print `agent:` lines, then result/changed/cost/headline/reason/limit, and exit with 0, 10, 2, or 1. It reads `CODE_FACTORY_DRIVE_CLAUDE_ARGS` as a JSON array (:712-716). Its stderr run-log lines are `HH:MM`-stamped, so the loop's start-anchored prefix match cannot confuse them with stdout fields. The first test feeds such stderr lines to prove it.
- drive-cost.py already treats `agent:` lines and `session=driver` pass lines (drive-cost.py:10-17).
- spec-checklist: names match Key surfaces (the `passDriver` field is in REPO.md frontmatter), nothing out of scope is implemented, no invented constants (the hour fallback is the ticket's), and no `gh pr` calls. Plugin-path and engine-prompt items hold.
- Scope: `--lean` and non-`run` drivers, the docs and guide, and drive-cost changes are all left out, as the ticket's Out of scope says.

## Mutation record

`mutation-items.sh <scratch> origin/main` printed 109 items. Each has a row in ENG-154-implementer-5.md Mutation checks. Every row's failing line is the item's own assertion, or, for a row item, the row's assertion. I found no empty rows and no failures from setup or another assertion. An amend partway through the run changed only the env test (around :1449-1475), and the implementer reran every break at or after it (B1, B18-B20, B41-B59) against the synced file. No item's test or code changed after its row was recorded.

## Linter

`commands.lint` through run.sh: bash -n, py_compile, and shellcheck -S warning (shellcheck present) report zero issues.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## Conventions

- `migrations/012-pass-driver.sh` follows the `migrations/010-question-bot-mode.sh` shape: header, `(( $# != 1 ))` usage with exit 2, a python heredoc with `FIELD`, `key`, and `insert_at`, and a tmp file with `os.replace`. Its additions (`newline=""`, `copymode`) keep bytes and mode.
- `test_pass_driver_migration.py` follows `test_question_bot_mode_migration.py` (`template_lines`, `BEFORE`/`FIELD`, a temp state dir, subTest tables).
- `PassDriverTest` reuses `DriveLoopTest.drive`, `prompts`, `calls`, `changed_values`, `cap_lines`, `lines_with`, `state_file`, and `PLUGIN_LIST_CASES`. Its cases are tables and helpers (`driver_out`, `limit_step`, `scratch`, `drive`), not copied blocks.
- `run_driver` and `summarize_driver` sit beside `run_claude` and `summarize`, with the same comment, heredoc, and `rc` style.

## Correctness

- Exit-code mapping, the signal display (`rc > 128`), the reset choice, the shared `failed` and `limit_waits` counters, and the cap and unfinished gating were traced through the pass loop. No inverted condition was found. The `limit_reset` call for sessions moved before the result check, but it is only consumed when `result != ok`, so it is equivalent to the old code.
- Variables `agents` and `capped_at` are read only under the conditions that set them, so `set -u` is safe.

## Non-blocking notes

- drive-loop.sh:263: `limit.isdigit()` accepts non-ASCII digits (such as `²`), and `int()` then raises. `summarize_driver` would print nothing, and the `read` under `set -e` would end the loop with no log line. run-pass.py never prints such a value, but `re.fullmatch(r"[0-9]+", limit)` would close it.
- drive-loop.sh:128 (not edited): the `stream` comment "the current pass's stream-json output" now also covers the driver's text output.
- drive-loop.sh:77 header: `error=<reason>` prints `no reason` when the driver gave none. The exit code or signal still follows, so the ticket's rule holds, but the header could say `<reason|no reason>`.
- test_drive_loop.py:1518: the read-once test does not first assert that the stub actually rewrote REPO.md to `session`. B59 shows the test can fail today, but an assertion on the file after the loop would make a stub regression fail loudly.
- Stale elsewhere (for the re-spec): design/M4.md "REPO.md field" ("Migration 011 ... stateVersion goes to 11"), the Modules row `migrations/011-*`, the Criteria map M4.4, and ENG-155 ticket lines 121 and 147 ("ENG-154 moves it to 11", "migration 011").

## Coverage

- Reviewed: every file in the diff (commands/init.md, commands/upgrade.md, migrations/012-pass-driver.sh, scripts/allow.sh, scripts/drive-loop.sh in full, templates/REPO.md, tests/acceptance/test_allow.py, test_drive_loop.py additions and helper edits, test_pass_driver_migration.py). I also read the scripts/run-pass.py header and main, plus drive-cost.py's line contract, for the interface.
- REPO.md Review checklist: Every diff steps applied (field readers, migration and bump, plugin paths, rule agreement). Scripts section applied (usage header against parsing, no git commands added, PATH matches existing `python3` use, no staging, no destructive step). The Engine prompts section applies to the commands edits, which add list names only.
- UI inspection did not run: `commands.preview` is empty, and there is no browser UI.
- I ran no acceptance tests, per my role. Test coverage was judged by reading the tests and the implementer's run and mutation record.

## Spec gaps

- ENG-154 Scope 6, Scope 8, the Invariants line, and Acceptance criteria 12 and 13 name `migrations/011-pass-driver.sh`, template `stateVersion: 11`, and a listing at stateVersion 10. On main, 011 is taken by `011-design-questions.sh` and the template is already at 11. The spec must renumber to `migrations/012-pass-driver.sh`, `stateVersion: 12`, and a listing at stateVersion 11 (the branch already does this). The ticket agent should make that change, and design/M4.md "REPO.md field", the Modules row, and ENG-155 lines 121 and 147 should get the same renumbering [mechanical]

## Verdict
verdict: NEEDS_SPEC
tip: cc39ba8fb63c7010838ab2dfeabc81bb63c16588
