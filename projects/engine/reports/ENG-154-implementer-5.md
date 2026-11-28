# ENG-154 implementer report

- Ticket: ENG-154 (drive-loop.sh runs the pass driver under `passDriver: script`)
- Branch: `eng-154-drive-loop-runs-pass-driver`, base `origin/main` (0793c9f)
- Tip: `cc39ba8fb63c7010838ab2dfeabc81bb63c16588` (one commit)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-154-drive-loop-runs-pass-driver`

## Deviation from the ticket text: migration 012, stateVersion 12

The ticket (Scope 6, criteria 12 and 13) and design/M4.md name `migrations/011-pass-driver.sh`, `stateVersion: 11`, and "a REPO.md at stateVersion 10 lists 011". When this ticket was specced, 011 was free. It is not free now: `migrations/011-design-questions.sh` is already on `origin/main`, and the template is already at `stateVersion: 11`. `state-version.sh` keys on the number, and `test_task_clones_migration.py` asserts the template's stateVersion equals the highest migration number, so 012 is the only number that works. I shipped `migrations/012-pass-driver.sh` and template `stateVersion: 12`. The test checks that a REPO.md at stateVersion 11 lists 012 as `optional`. Everything else in Scope 6 is as written. Criteria 12 and 13 (and design "REPO.md field") should be read with 011→012, 11→12, 10→11; the manager may want to update the ticket text.

## Files touched

- `scripts/drive-loop.sh`: header (pass driver paragraph; no longer says every pass is a session); `passDriver` read once at loop start; shared `mcp_args`; `driver_args` JSON; `run_driver`, `summarize_driver`; driver branch in the pass loop; stream checks and limit reset gated for driver passes.
- `migrations/012-pass-driver.sh` (new): inserts `passDriver: session` with the template comment lines at an anchor: upgrade block, else worktreeRoot, else closing `---`.
- `templates/REPO.md`: `passDriver: session` field after the `upgrade:` block; `stateVersion: 12`.
- `scripts/allow.sh`: always-allowed `Bash(python3 $scripts/run-pass.py *)`; header list names `run-pass`.
- `commands/upgrade.md`: always-looked-up list, no-flag list, and what-a-missing-rule-costs sentence name `run-pass.py`.
- `commands/init.md`: base permission group names `run-pass.py`.
- `tests/acceptance/test_drive_loop.py`: new `PassDriverTest` (14 tests), `DRIVER_STUB`, `SLEEP_SHIM`, plugin-root fixture `driver_plugin`; shared-helper edits listed below.
- `tests/acceptance/test_pass_driver_migration.py` (new): migration, listing, header and template tests.
- `tests/acceptance/test_allow.py`: new `RunPassAllowTest`.

## Tests run

All of these were run from the task checkout:
- `python3 -m unittest test_drive_loop test_pass_driver_migration test_allow test_task_clones_migration` (in tests/acceptance): 104 tests, 0 failures.
- `test_state_version`, `test_allow_coverage`, `test_init_state`, `test_upgrade_plan`: all pass (run file by file earlier).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests OK, 36 skipped (discord.py is not installed locally, as REPO.md Tooling gaps says).

Every spec file I added or edited was run on its own (single-file invocation `cd tests/acceptance && python3 -m unittest <module>`, the module form of `commands.acceptance`). `acceptanceSetup` is empty:
- `test_drive_loop`: 55 tests OK (all 41 pre-existing tests plus the 14 new ones).
- `test_pass_driver_migration`: 6 tests OK.
- `test_allow`: OK.

Invariants the tests encode:
- A `run` pick under `script` without `--lean` runs only the driver, with the project dir as its argument and the code repo as its cwd. Its `agent:` lines come first, in order and verbatim. Then comes a `session=driver` pass line with the driver's cost and headline. Totals include the driver's cost.
- `changed=` comes from the fingerprint, never from the driver's `changed:` line.
- Exit 10 logs a `driver:` line with the reason and cost, then runs one `drive once` session as the same pass number. Its `changed=` is judged against the fingerprint taken before the driver ran.
- `reason: usage-limit` logs the `agent:` lines and an `error=` pass line before the wait. It redoes the pass without counting it toward the cap, and allows at most 3 waits in a row. The wait is the `limit:` epoch when that is in the future (capped by `CODE_FACTORY_DRIVE_LIMIT_WAIT`); otherwise it is about an hour.
- Any other failure (an exit with or without a reason, a signal) is a failed pass: retried once, then the loop stops with exit 1 and the rerun marker set. Its agent lines and cost are kept.
- The driver's env holds exactly the session flags as a JSON array, and sessions never get that array. The driver holds no descriptor on the loop lock.
- A cap marker left by an earlier session does not cap a driver pass.
- The driver is never called under session, a missing field, an unknown value, a missing REPO.md, `--lean`, a non-`run` pick, or for discovery.
- The field is read once per loop.
- Migration anchors, idempotence, byte identity, and a missing file or no front matter are each tested.

## Pre-existing tests edited

Only shared helpers changed, as the ticket's Scope 8 allows ("none is edited except to share helpers"). No pre-existing assertion or expected value changed.
- `test_drive_loop.py:STUB`: also records `claude_args_env` (the session's `CODE_FACTORY_DRIVE_CLAUDE_ARGS`) as a new top-level key. The `env` dict the existing `SessionLaunchTest` compares is unchanged.
- `test_drive_loop.py:DriveLoopTest.drive` / `DriveLoopTest.start`: new `plugin=PLUGIN_ROOT` parameter, so the loop can run from a plugin copy. The default keeps every existing call as it was.

## Doc claims

- `scripts/drive-loop.sh` header, first lines: "A pass is a fresh headless session, or the pass driver (below)." This is the pass loop's `driven` branch.
- `scripts/drive-loop.sh` header, "Pass driver:" paragraph. Each claim was checked against the code:
  - The field is read once by the `pass_driver=$(awk ...)` read before the loop, with the comment and whitespace stripped and front matter only.
  - Only `script` turns the driver on, and only for a non-lean `run` pick (`$pass_driver == script && -z $lean && $pick_line == run`). Discovery stays on `run_claude` in `discover_at_start`.
  - Cwd is the repo (`cd "$repo"` comes before the loop). `9>&-`, the env, and `CODE_FACTORY_DRIVE_CLAUDE_ARGS="$driver_args"` are set in `run_driver` only.
  - `agent:` lines are logged and `add_cost` runs before any branch. The `driver: needs-manager (...)` line format matches the code. The exit-10 session runs with the earlier `before`. The pass-line tail format matches `summarize_driver`'s print.
  - The stream checks are skipped through `driven` (peak `-`, extras and refused empty, the unfinished and cap_hit calls gated).
  - The usage-limit reset rule is `summarize_driver`'s `reset`. The 3-wait limit and the cap come from the existing limit block.
- `scripts/drive-loop.sh` `run_driver` / `summarize_driver` comments: both describe the functions directly below them.
- `templates/REPO.md` and `migrations/012-pass-driver.sh` field comment: "session (default): every drive-loop pass is a `drive once` session; script: a drive loop without --lean runs scripts/run-pass.py for `run` passes, and a session when the driver hands off". This matches the `drive-loop.sh` pass branch (exit 10 falls back to `run_claude`).
- `migrations/012-pass-driver.sh` header: each statement matches the script body (`insert_at`, the existing-key check, the missing and no-front-matter exits, `(( $# != 1 ))`).
- `scripts/allow.sh` header: "run-pass" is added to the Always allowed list, and the rule is in the unconditional `rules` array.
- `commands/upgrade.md`: `run-pass.py` is added to the always-looked-up and no-flag lists. Also: "without the `run-pass.py` rule an interactive call of the pass driver stops for the owner's approval". That holds because the drive loop calls it directly, not through a Bash tool call.
- `commands/init.md`: base group lists `run-pass.py` (allow.sh grants it without a flag).

## Pinned outputs

None. The ticket pins no engine output.

## Mutation checks

The checks ran in the `mutate-ENG-154` scratch, created with `checkout.sh scratch ... mutate-ENG-154 eng-154-drive-loop-runs-pass-driver eng-154-drive-loop-runs-pass-driver`. No provisioning was needed: everything is stdlib, `codegen` and `acceptanceSetup` are empty, and REPO.md Tooling gaps names nothing these tests need.

`tree-record.sh` on the task checkout gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, with an empty status listing, both before the scratch was created and after it was removed. The two records match. One caveat: mid-run I committed one test edit to the task branch (amend). I made the env test set `ENABLE_CLAUDEAI_MCP_SERVERS=true` for the loop, because break B45 survived: my shell exports `false`, so the loop inherited it. I copied that edit into the scratch and committed it there. I then reran every break whose items sit at or after the shifted lines (B1, B41-B59, B18-B20) against the synced file. Both records are of a clean tree, so they would match even if the task checkout had changed between them. The amend shows in the reflog.

Each break was made by text replacement in the scratch, then the named test was run. The file was reset (`git checkout --`, `git diff --exit-code`) before the next break. "Failed at" is the test-file line of the first failing assertion.

| Item | Break (file: change) | Failed at |
|---|---|---|
| test_allow.py:117 test, :120 assertion | allow.sh rules array: drop `run-pass.py` rule (A1); rejected alternative: rule only under `--with-run` (A2) | test_allow.py:120 (both) |
| test_drive_loop.py:1309 test, :1313 | drive-loop.sh `discover_at_start`: run_driver for discovery under script (B2) | 1313 |
| :1315 | run_driver argv `"$factory"` instead of `"$project"` (B3) | 1315 |
| :1317 | driver branch: agent printf → `:` (B4) | 1317 |
| :1319; claim "logs its agents before the pass line" | agent lines printed after the pass line instead (B5) | 1319 |
| :1320 | summarize_driver `session=driver` → `session=None` (B6) | 1320 |
| :1322 | final `total cost:` printf prints `x` (B7) | 1322 |
| :1323 | final `exit "$status"` → `exit 7` (B1) | 1323 |
| :1325 test, :1333 rows (both) | rejected alternative: `changed=` from the driver's `changed:` line (B8) | 1336 for row "changed: yes with the state left alone" and row "changed: no with the graph changed" |
| :1336 | B8 | 1336 |
| :1337 | B1 | 1337 |
| :1339 test, :1344 | handoff branch disabled (`if false`) (B9) | 1344 |
| :1346 | agent lines dropped on handoff (B10) | 1346 |
| :1348 | handoff `driver:` printf → `:` (B15) | 1348 |
| :1349 | handoff line prints `no reason` regardless (B11) | 1349 |
| :1350 | handoff line prints cost `-` (B12) | 1350 |
| :1352 | handoff also prints a driver pass line (B13) | 1352 |
| :1353; claim "as the same pass" | rejected alternative: session runs as the next pass number (`n=$((n + 1))` on handoff) (B14) | 1353 |
| :1354 | agent lines printed after the handoff line (B16) | 1354 |
| :1355 | handoff line printed after the pass line (B17) | 1355 |
| :1356 | B7 | 1356 |
| :1357 | B1 | 1357 |
| :1359 test, :1367 rows; claim "judged against the state before the driver" | rejected alternative: fingerprint retaken after the driver (B18): rows graph, ticket. Tickets dropped from fingerprint (B19): row ticket. Handoff counted as a change (B20): row nothing changed | 1370 for each row |
| :1370 | B18 | 1370 |
| :1371 | B1 | 1371 |
| :1373 test, :1383 rows | future epoch ignored, always an hour (B21): row future epoch. Limit cap line → `:` (B22): row past the cap. Unknown/past/missing → now, zero wait (B23): rows unknown, past epoch, no limit line. Rejected alternative: limit_reset's add-a-day for a past epoch (B24): row past epoch. Missing `limit:` treated as no reset (B25): row no limit line | 1391 (future, cap, past/B24); 1390 (unknown, past, missing/B23; missing/B25) |
| :1389 | limit sleep split into two calls (`sleep 1; sleep "$wait_s"`) (B60) | 1389 |
| :1390 | B23 | 1390 |
| :1391 | B21 | 1391 |
| :1393; claim "redoes the pass" | rejected alternative: the limit pass counts toward the cap (drop `n=$((n - 1))`) (B27) | 1393 |
| :1394 | summarize_driver `why = ""` (B26) | 1394 |
| :1399 | B5 | 1399 |
| :1400 | limit line logged before the pass line (B28) | 1400 |
| :1401 | B7 | 1401 |
| :1402 | B1 | 1402 |
| :1404 test, :1408; claim "at most three" | `limit_waits < 3` → `< 4` (B29) | 1408 |
| :1410 | retry `sleep "$retry_wait"` → `:` (B30) | 1410 |
| :1411 | B23 | 1411 |
| :1412 | retry sleep → `sleep 5` (B31) | 1412 |
| :1413 | failed-pass `touch "$rerun"` → `:` (B32) | 1413 |
| :1414 | B1 | 1414 |
| :1416 test, :1426 rows | reason ignored (B33): row exit 1 with a reason. Missing reason shown as `error` (B34): rows exit 2, exit 1 no stdout, signal | 1435 for each row |
| :1429 | rejected alternative: a failed driver falls back to a session like exit 10 (B35) | 1429 |
| :1430; claim "retried once then stops" | `$failed -ge 2` → `-ge 3` (B36) | 1430 |
| :1432 | driver error pass line not printed (B37) | 1432 |
| :1434 | B6 | 1434 |
| :1435 | B33/B34 (also B26) | 1435 |
| :1436 | B32 | 1436 |
| :1438 | agent lines dropped on error (B38) | 1438 |
| :1439 | driver cost not added on error (B39) | 1439 |
| :1440 | B1 | 1440 |
| :1442 test, :1445; claim "then an ok one goes on" | `$failed -ge 2` → `-ge 1` (no retry) (B40) | 1445 |
| :1447 | B1 | 1447 |
| :1449 test, :1451 rows | settings dropped from driver_args (B41): rows foreign disabled, no install. Plugin args dropped (B42): rows no install, list fails, non-JSON. MCP args dropped (B43): all five rows including "no enabled foreign plugin" | 1469 for each row |
| :1457 | B1 | 1457 |
| :1460 | `CODE_FACTORY_DRIVE_PASS=1` dropped from run_driver (B44) | 1460 |
| :1461 | `ENABLE_CLAUDEAI_MCP_SERVERS=false` dropped from run_driver (B45, after the test fix) | 1461 |
| :1462 | run_driver `CODE_FACTORY_LOCK_OWNER=` empty (B46) | 1462 |
| :1463 | run_driver `CODE_FACTORY_LOCK_OWNER=drive-other` (B47) | 1463 |
| :1469 | B41/B42/B43 | 1469 |
| :1474 | run_claude gets an extra `--x` flag (B48) | 1474 |
| :1475 | run_claude exports `CODE_FACTORY_DRIVE_CLAUDE_ARGS` (B49) | 1475 |
| :1477 test, :1485 | run_driver without `9>&-` (B50) | 1485 |
| :1480 | B1 | 1480 |
| :1489 test, :1494 | driver pass removes the marker (B53b) | 1494 |
| :1495 | cap_hit and unfinished gate removed for driver passes (B51) | 1495 |
| :1496 | cap branch's `changed=yes` dropped (B52) | 1496 |
| :1497; claim "does not cap a driver pass" (count) | driver pass silently sets `hit` before the capped counter (B53) | 1497 |
| :1498 | B1 | 1498 |
| :1500 test, :1511 rows | any non-empty value turns it on (B54): rows session, unrecognized. Missing value defaults to script (B55): rows no field, no REPO.md. `-z $lean` dropped (B56): row --lean. `$pick_line == run` dropped (B57): row other pick | 1514 for each row |
| :1514 | B54-B57 | 1514 |
| :1515 | session prompt loses `${lean:+ $lean}` (B58) | 1515 |
| :1516 | B1 | 1516 |
| :1518 test, :1522; claim "read once per loop" | rejected alternative: field reread at the start of every pass (B59) | 1522 |
| :1523 | B1 | 1523 |
| test_pass_driver_migration.py:61 | migration `exit 1` after the python block (M1) | 61 |
| :64 test, :77 rows | upgrade anchor off (M2): row upgrade. worktreeRoot anchor off (M3): row worktreeRoot. `end - 1` (M4): row closing `---`. Rejected alternative: field lands inside the upgrade block, before its continuation (M5): row upgrade | 80 for each row |
| :70 | templates/REPO.md: upgrade continuation comment removed (M6) | 70 |
| :80 | M2-M5 | 80 |
| :81 | upgrade anchor reports "after worktreeRoot" (M7) | 81 |
| :83 test, :87 | FIELD inserted twice (M10) | 87 |
| :89 | existing-key check off (M8) | 89 |
| :94 | rejected alternative: only `passDriver: session` counts as existing (M9) | 94 |
| :96 test, :98 | missing REPO.md gets created (M11) | 98 |
| :102 | no front matter: one is added and the field inserted (M12) | 102 |
| :104 test, :106 rows | `$# != 1` → `> 1` (M13): row []. `$# != 1` → `< 1` (M14): row [dir, x] | 109 |
| :109 | M13/M14 | 109 |
| :110 | usage text changed (M15) | 110 |
| :112 test, :116 | rejected alternative: migration numbered 011 (file renamed to `011-pass-driver.sh`, done by hand in the scratch) (M16) | 116 |
| :117 | `# required: yes` (M17) | 117 |
| :120 | `# required: no` line removed (M18) | 120 |
| :121 | `# unattended: yes` line removed (M19) | 121 |
| :124 | template `stateVersion: 11` (M20) | 124 |
| :125 | template `passDriver: script` (M21) | 125 |

## Codegen, build, lint

- Codegen: not set. Build: not set.
- Lint (`commands.lint`, through run.sh): bash -n, py_compile, and `shellcheck -S warning` all pass with zero issues.
- Every stage was reproduced. No acceptance spec was left unrun.

## Invariant check

- **State upgrades are never skipped:** upheld. There is a new template field, migration 012, and template stateVersion 12 (number deviation above).
- **Merging stays gated:** upheld. The loop starts `run-pass.py`, and it opens, readies and merges nothing itself.
- **Rules agree across agents:** upheld. `run-pass.py` is named in every no-flag rule statement: allow.sh header and rules, upgrade.md lookup, no-flag and cost lists, init.md base group. A grep of `agents/ commands/ pipelines/ references/ docs/` found no other list of the always-allowed scripts.
- **Plugin paths stay portable:** upheld. The commands edits add script names only, with no paths.
- LESSONS:
  - The new script contract (stdout forms, exits, caller behavior, allow rule) is stated in the ticket and in the drive-loop header.
  - The tests rest on no git-version behavior.
  - The new state (stream file, lock) stays under the per-user state dir.
  - No destructive step was added.

## Unverified assumptions added

None. The driver stub stands in for `run-pass.py`. Its stdout and exit contract is the ticket's (ENG-152's end state, already on main), not a new external behavior. The `sleep` shim only observes the loop's own waits.

## Out-of-scope findings

- `docs/guide.md` and `commands/manage.md` still describe every drive pass as a session. With the default `session` that stays true, and the opt-in text is ENG-155's (Scope 9).
- The design doc `design/M4.md` "REPO.md field" says "Migration 011 ... stateVersion goes to 11", and ENG-155's ticket says "ENG-154 moves it to 11". Both are now stale (012/12, see above).

## Verdict
verdict: needs_review
tip: cc39ba8fb63c7010838ab2dfeabc81bb63c16588
