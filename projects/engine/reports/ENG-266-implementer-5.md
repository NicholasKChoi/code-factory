# ENG-266 implementer (report 5)

- Ticket: ENG-266 (Feature, risk high), drive-loop ends with plugin-updated, resolves guard hooks and lock calls per use.
- Branch: `eng-266-drive-loop-plugin-updated`, tip `8b8b008e42ffd0722602a1e5308a54467461ff91`, base `origin/main` `fc5887b` (ENG-265 integrated).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-266-drive-loop-plugin-updated` (created fresh by `checkout.sh task`, so no own-commit check applied).
- Commits: `0171b1c` feat, `81e3d92` test, `8b8b008` fix (resolver tracebacks off stderr; tests tightened).

## Files touched

- `scripts/drive-loop.sh`: `plugin_files`/`guards`/`plugin_resolved` lists, `plugin_missing` check, `new_log` (the log-naming block moved into a function, unchanged), preflight stop before `code-repo.sh`, `lock_cmd` (all lock calls via `plugin.py exec lock`), `session_settings` built in `run_claude` per session, `plugin_updated` at loop start and at each iteration top, end path tolerating a failed release on a plugin-updated end, restart resolved through `script_cmd` with a failure branch, header text.
- `scripts/drive-end.py`: `UPDATED` pattern classified as `yield`; docstring `class` and `notify` lines.
- `bot/run.py`: module docstring sentence on the drive-stopped post.
- `docs/guide.md`: Drives, **Stops** and **Messages you** bullets.
- `tests/acceptance/test_drive_loop.py`: new `PluginUpdateTest` (9 tests) and its helpers. The claude stub gets `remove`, `write`, `pause`, and `lock_status` step keys. `DriveLoopTest.start` gets `cwd` and `script` parameters. `plugin_copy` is split out of `driver_plugin`.
- `tests/acceptance/test_drive_end.py`: `UPDATED` fixture line, plus rows in the classify, notify, and footer tables.

## Tests run

- `PluginUpdateTest`: 9 tests (they expand to 73 subtests), all pass. Here is what each one encodes:
  - Preflight (criterion 1): each of the 10 names, when missing before start, gives exit 1 and exactly one stderr line naming it. No claude session runs, discovery included, with a scanner due. No flock file is created, so no lock is taken, and no drive request is left. `drive-end classify` reads the log as `stop`, `notify: yes`, with the name in `reason`.
  - Removed during pass 1 (criteria 2, 4, 6): each of the 7 literal names ends the loop with exit 0 and no pass 2. The log ends with exactly one plugin-updated line, then only `total cost:` and `ended`. classify gives `yield`, the line's text as `reason`, and `notify: no`. The request holds `source=drive-loop`. At the moment the request is written, the flock is free and the manager lock is free (held for `plugin.py`, whose release cannot run).
  - Removed during the debounce (criterion 2, second sentence): all 11 names, `--from-answer`, scanner due. No session runs at all, the loop ends plugin-updated, and a request is left.
  - Either form (criterion 3): lock and each guard, with only `.sh`, only `.py` (2 passes, no plugin-updated), or neither from pass 1 on (plugin-updated).
  - Lease lapse (criterion 5): lock or plugin.py removed in pass 1. Exit 0, a request is left, and at the write the flock is free while the manager lock is still held. After `CODE_FACTORY_LOCK_LEASE` (2 s, set by the test) another owner's acquire succeeds. For the lock row, a `lock.py` lands after the end, so a live renewer would renew. No process runs the copy's `drive-loop.sh`.
  - Per-call lock resolution (criterion 7): `lock.sh` is swapped for a recording `lock.py` in pass 1, and the renewer ticks every 0.2 s through a `sleep` shim. The `phase`, `yield-requested`, and `release` calls after the swap run the stub with their usual arguments. After a pause longer than the lease, pass 2's `lock.sh status` still shows the loop's owner. 3 passes, no plugin-updated.
  - Restart (criteria 8, 9): with a `drive-loop.py` stub, the restart runs it with `[--lean] <project>`. With neither form present, the loop exits 1, its whole stderr is the one restart-failure line, and a request is left (`lean=yes` for `--lean`).
  - Relative start (criterion 10): the loop is started as `bash scripts/drive-loop.sh` from the plugin copy. Both loops run a pass, no log holds plugin-updated, and the restart line is printed. FLOCK_STUB queues the rerun only once, which is the recursion guard (spec-gate note).
  - Hooks per session (criterion 11): `agent-foreground-guard.sh` is swapped for `.py` during pass 1, or during the discovery session. The session that ran the swap carries the `.sh` commands and the next one carries `python3 <...>.py`, in order, with the matcher.
- `test_drive_loop.py` in full: 78 tests pass. `test_drive_end.py` in full: 45 pass.
- Full acceptance suite (`scripts/test-parallel.sh`) at the tip: 97/97 modules pass.
- `commands.unit` (`bot/tests`): 163 run, OK. 66 skipped because `discord.py` is missing (REPO.md Tooling gaps).
- No acceptance spec added beyond the `tests/acceptance` cases the harness owns. These are the ticket's own test files, run with `cd tests/acceptance && timeout 590 python3 -m unittest test_drive_loop.PluginUpdateTest` and `... test_drive_end`, under no `acceptanceSetup` (empty). Result: OK.

## Pre-existing tests edited

- `tests/acceptance/test_drive_loop.py:STUB`: added step keys `remove`, `write`, `pause`, `lock_status`. Setup only, and no existing step uses them. The ticket's Tests paragraph allows this: a test changes only its setup.
- `tests/acceptance/test_drive_loop.py:DriveLoopTest.start`: new optional `cwd` and `script` arguments, defaulting to the old values. Setup only.
- `tests/acceptance/test_drive_loop.py:driver_plugin`: now calls the new `plugin_copy` for the copytree lines. Same result.
- `tests/acceptance/test_drive_end.py:ClassifyTest.test_class_and_reason_come_from_the_matching_line`, `NotifyTest.test_notify_table`, `FooterTest.test_other_classes_and_a_running_log_are_not_stopped`: one added row each. Existing rows and assertions are unchanged (criterion 6).
- No pre-existing assertion changed. `session_hooks` and the `WATCH_LOCK_SH` tests pass unchanged.

## Doc claims

- drive-loop.sh header: "(each hook command names the guard's .py or .sh as plugin.py resolves it at that session's start)". Backed by `drive-loop.sh:run_claude`, which calls `session_settings` (`plugin.printed`) at each call.
- Header: "starts the loop again: the loop resolves drive-loop (.py or .sh, through plugin.py) by its absolute path and execs it with the same --lean flag and project; with neither form present it prints a stderr line naming drive-loop, leaves a drive request, and exits 1". Backed by the end block at `drive-loop.sh:893-910`.
- Header "Plugin check" paragraph:
  - The check covers the files in `plugin_files` and the names in `plugin_resolved`: `plugin_missing` at `drive-loop.sh:161`.
  - The preflight stop runs before `code-repo.sh` and any lock (`drive-loop.sh:203-211`) and writes the `stopped:` line, `total cost: 0`, and `ended`.
  - The start check (`:715`) and the iteration-top check (`:727`) feed the end path: release, then `leave_request` (`:884-892`).
  - When lock or plugin.py is missing, the release fails and the end goes on (`:888`).
- Header: "at a yield or plugin-updated stop, the manager lock (a plugin-updated stop that cannot release it goes on)". Backed by `:887-892`.
- Comment `drive-loop.sh:157`: "The scripts this loop calls by literal path, and those it reaches through plugin.py's script_cmd (either form serves). A port that changes a call line edits these lists with it." Backed by the lists at `:154-156`.
- Comment on `plugin_missing`: "The literal files, plugin.py among them, are checked before plugin.py resolves the rest; a resolver that fails for another reason prints plugin.py". Backed by `:163-181`.
- Comment on `lock_cmd`: "resolved to lock.py or lock.sh at each call". Backed by `plugin.py exec` (`scripts/plugin.py:_main`).
- Comment in `run_claude`: "A guard gone since the last check: no unguarded session; the failed pass's retry hits the check." Backed by `:382-385` (rc=1, no session). The retry `continue` returns to the iteration-top check at `:727`.
- Comment at the end path: "With lock itself gone the release fails; the stopped renewer lets the lease lapse instead." Backed by `:884-888` and the lease test.
- Comment at the restart: "Resolved before the exec, so a missing drive-loop takes this branch instead of ending the shell." Backed by `:896-910`.
- drive-end.py docstring: "yield is a stop for a waiting interactive session or a `plugin-updated:` line ...", and notify "never for an ended yield, a plugin update included". Backed by `drive-end.py:classify` (`UPDATED` maps to `yield`) and `owner_needed`.
- bot/run.py docstring: "(other than to yield to an interactive session, or to restart on a plugin update, which it does from its drive request)". The bot posts per `drive-end.py notify`, which is `no` for the yield class, and the loop leaves the request (`leave_request`).
- docs/guide.md:
  - "When a plugin update removes a script it calls, it stops between passes and leaves a drive request, from which the bot starts it again on the updated scripts; if the script is still missing at that start, the drive stops for good and messages you." Backed by the iteration-top check and preflight in `drive-loop.sh`: the preflight leaves no request and its log is classified `stop`, `notify: yes`.
  - "Messages you when it stops for anything but an interactive session or a plugin update ...". Backed by `drive-end.py owner_needed`.

## Pinned outputs

None. The ticket pins no engine-returned value.

## Mutation checks

The table was built from: `at 8b8b008e42ffd0722602a1e5308a54467461ff91 cb453abc7ac2b9b5`

Breaks are in `scripts/drive-loop.sh` (DL) unless marked `drive-end.py` (DE). Every row's run failed on the cited line, which is the first failing assertion of that subtest. Helper assertions (1993, 2066-2077) are cited with the call line that reached them.

| item | break | alternative | failing assertion |
|---|---|---|---|
| tests/acceptance/test_drive_loop.py:1993 | DE:295 `classify` returns 1 | | test_drive_loop.py:1993 (via 2098) |
| tests/acceptance/test_drive_loop.py:2066 | DL:707 `plugin-updated:` written as `plugin update:` | | test_drive_loop.py:2066 (via 2111) |
| tests/acceptance/test_drive_loop.py:2068 | DL:707 line drops `from <dir>/scripts` | | test_drive_loop.py:2068 (via 2111) |
| tests/acceptance/test_drive_loop.py:2071 | DL:877 `total cost:` skipped when updated | | test_drive_loop.py:2071 (via 2111) |
| tests/acceptance/test_drive_loop.py:2072 | DL:878 `ended` skipped when updated | | test_drive_loop.py:2072 (via 2111) |
| tests/acceptance/test_drive_loop.py:2075 | DL:710 `yielded=1` dropped (no request) | | test_drive_loop.py:2075 (via 2115) |
| tests/acceptance/test_drive_loop.py:2077 | DL:254 request written without `source=drive-loop` | | test_drive_loop.py:2077 (via 2115) |
| tests/acceptance/test_drive_loop.py:2085 | DL:203 preflight off (`if false`) | | test_drive_loop.py:2091 |
| claim tests/acceptance/test_drive_loop.py:2085 "a script missing at start ... stops the loop" | DL:203 preflight off | | test_drive_loop.py:2091 |
| claim tests/acceptance/test_drive_loop.py:2085 "loudly" | DL:209 stderr line removed | | test_drive_loop.py:2092 |
| tests/acceptance/test_drive_loop.py:2087 | DL:154/156 drop the row's name from `plugin_files`/`plugin_resolved` (plugin.py: also DL:181 fail-open), one run per name | | test_drive_loop.py:2091 (code-repo.sh, usage-cap.py), 2092 (next.sh, discovery.sh, run-pass.py, plugin.py, lock, the 3 guards) |
| tests/acceptance/test_drive_loop.py:2091 | DL:203 preflight off | | test_drive_loop.py:2091 |
| tests/acceptance/test_drive_loop.py:2092 | DL:209 stderr line removed | | test_drive_loop.py:2092 |
| tests/acceptance/test_drive_loop.py:2095 | DL:203 off, DL:715 start check off, loud check after `discover_at_start` (DL:723) | a single check after discovery | test_drive_loop.py:2095 (next.sh, run-pass.py rows) |
| tests/acceptance/test_drive_loop.py:2096 | DL:203 off, loud check after the debounce (DL:306) | the check after the locks | test_drive_loop.py:2096 |
| tests/acceptance/test_drive_loop.py:2097 | DL:210 preflight writes a drive request before exit 1 | | test_drive_loop.py:2097 |
| tests/acceptance/test_drive_loop.py:2099 | DL:205 stop line written as `plugin-updated:` | the yield-classed line at start | test_drive_loop.py:2099 |
| tests/acceptance/test_drive_loop.py:2100 | DL:205 stop line without name and dir | | test_drive_loop.py:2100 |
| tests/acceptance/test_drive_loop.py:2102 | DL:727 iteration-top check removed | | test_drive_loop.py:2110 |
| claim tests/acceptance/test_drive_loop.py:2102 "ends the loop" | DL:727 removed | | test_drive_loop.py:2110 |
| claim tests/acceptance/test_drive_loop.py:2102 "with a request" | DL:710 `yielded=1` dropped | | test_drive_loop.py:2075 (via 2115) |
| tests/acceptance/test_drive_loop.py:2104 | DL:154 drop the row's name (plugin.py: also DL:181), one run per name | | test_drive_loop.py:2110 (6 rows), 2109 (plugin.py) |
| tests/acceptance/test_drive_loop.py:2109 | DL:709 `status=1` set on the plugin-updated end | | test_drive_loop.py:2109 |
| tests/acceptance/test_drive_loop.py:2110 | DL:727 removed | | test_drive_loop.py:2110 |
| tests/acceptance/test_drive_loop.py:2111 | DL:707 `plugin update:` prefix | | test_drive_loop.py:2066 (via 2111) |
| tests/acceptance/test_drive_loop.py:2113 | DE:162 `UPDATED` classed `stop` | plugin-updated as a stop | test_drive_loop.py:2113 |
| tests/acceptance/test_drive_loop.py:2115 | DL:710 `yielded=1` dropped | | test_drive_loop.py:2075 (via 2115) |
| tests/acceptance/test_drive_loop.py:2118 | DL:887 release moved after `leave_request` (DL:892) | release after the write | test_drive_loop.py:2118 |
| tests/acceptance/test_drive_loop.py:2120 | DL:715 start check off | | test_drive_loop.py:2129 |
| claim tests/acceptance/test_drive_loop.py:2120 "removed during the debounce" | DL:306 debounce sleep removed | | test_drive_loop.py:2127 |
| claim tests/acceptance/test_drive_loop.py:2120 "runs no session" | DL:715 start check off | check only at the iteration top | test_drive_loop.py:2129 |
| tests/acceptance/test_drive_loop.py:2122 | DL:154/156 drop the row's name (plugin.py: also DL:181), one run per name | | test_drive_loop.py:2128 (all 11 rows) |
| tests/acceptance/test_drive_loop.py:2127 | DL:306 debounce sleep removed | | test_drive_loop.py:2127 |
| tests/acceptance/test_drive_loop.py:2128 | DL:716 start check's end sets `status=1` | a loud stop at loop start | test_drive_loop.py:2128 |
| tests/acceptance/test_drive_loop.py:2129 | DL:715 start check off | | test_drive_loop.py:2129 |
| tests/acceptance/test_drive_loop.py:2130 | DL:707 `plugin update:` prefix | | test_drive_loop.py:2066 (via 2130) |
| tests/acceptance/test_drive_loop.py:2131 | DL:710 `yielded=1` dropped | | test_drive_loop.py:2075 (via 2131) |
| tests/acceptance/test_drive_loop.py:2133 | DL:172 only `.sh` counts | one-form `.sh` check | test_drive_loop.py:2147 |
| claim tests/acceptance/test_drive_loop.py:2133 "serve in either form" (.sh) | DL:172 only `.py` counts | one-form `.py` check | test_drive_loop.py:2147 (sh rows) |
| claim tests/acceptance/test_drive_loop.py:2133 "serve in either form" (.py) | DL:172 only `.sh` counts | one-form `.sh` check | test_drive_loop.py:2147 (py rows) |
| tests/acceptance/test_drive_loop.py:2136 | sh rows: DL:172 `.py` only; py rows: DL:172 `.sh` only; neither rows: DL:156 drop the name | | test_drive_loop.py:2147 (all 12 rows) |
| tests/acceptance/test_drive_loop.py:2147 | DL:172 only `.sh` counts | | test_drive_loop.py:2147 |
| tests/acceptance/test_drive_loop.py:2149 | DL:707 `plugin update:` prefix | | test_drive_loop.py:2066 (via 2149) |
| tests/acceptance/test_drive_loop.py:2151 | DL:727 `&&` flipped to `\|\|` | | test_drive_loop.py:2151 |
| tests/acceptance/test_drive_loop.py:2152 | DL:706 a plugin-updated line logged before the check | | test_drive_loop.py:2152 |
| tests/acceptance/test_drive_loop.py:2154 | DL:888 `\|\| updated` dropped | | test_drive_loop.py:2166 |
| claim tests/acceptance/test_drive_loop.py:2154 "an end without lock or plugin.py" | DL:888 `\|\| updated` dropped | a failed release stops the end | test_drive_loop.py:2166 |
| claim tests/acceptance/test_drive_loop.py:2154 "lets the lease lapse" | DL:884 renewer not killed | | test_drive_loop.py:2173 (lock row) |
| tests/acceptance/test_drive_loop.py:2157 | DL:884 renewer not killed | | test_drive_loop.py:2173 (lock), 2174 (plugin.py) |
| tests/acceptance/test_drive_loop.py:2166 | DL:888 `\|\| updated` dropped | | test_drive_loop.py:2166 |
| tests/acceptance/test_drive_loop.py:2167 | DL:707 `plugin update:` prefix | | test_drive_loop.py:2066 (via 2167) |
| tests/acceptance/test_drive_loop.py:2168 | DL:710 `yielded=1` dropped | | test_drive_loop.py:2075 (via 2168) |
| tests/acceptance/test_drive_loop.py:2169 | DL:890 `exec 9>&-` moved after `leave_request` | | test_drive_loop.py:2169 |
| tests/acceptance/test_drive_loop.py:2173 | DL:884 renewer not killed | | test_drive_loop.py:2173 |
| tests/acceptance/test_drive_loop.py:2174 | DL:884 renewer not killed | | test_drive_loop.py:2174 (plugin.py row) |
| tests/acceptance/test_drive_loop.py:2176 | DL:304 phase via literal `lock.sh` | | test_drive_loop.py:2188 |
| claim tests/acceptance/test_drive_loop.py:2176 "lock calls resolve at each call" (phase) | DL:304 literal `lock.sh` | path bound at start | test_drive_loop.py:2188 |
| claim tests/acceptance/test_drive_loop.py:2176 (yield-requested) | DL:728 literal `lock.sh` | path bound at start | test_drive_loop.py:2188 |
| claim tests/acceptance/test_drive_loop.py:2176 (release) | DL:887 literal `lock.sh` | path bound at start | test_drive_loop.py:2188 |
| claim tests/acceptance/test_drive_loop.py:2176 (renew) | DL:301 literal `lock.sh` (base renewer) | path bound at start | test_drive_loop.py:2191 |
| tests/acceptance/test_drive_loop.py:2184 | DL:727 `&&` flipped to `\|\|` | | test_drive_loop.py:2184 |
| tests/acceptance/test_drive_loop.py:2188 | DL:728 literal `lock.sh` yield-requested | | test_drive_loop.py:2188 |
| tests/acceptance/test_drive_loop.py:2191 | DL:301 literal `lock.sh` renew | | test_drive_loop.py:2191 |
| tests/acceptance/test_drive_loop.py:2192 | DL:913 `exit 3` | | test_drive_loop.py:2192 |
| tests/acceptance/test_drive_loop.py:2193 | DL:706 a plugin-updated line logged before the check | | test_drive_loop.py:2193 |
| tests/acceptance/test_drive_loop.py:2195 | DL:910 base `exec bash "${BASH_SOURCE[0]}"` | the base restart | test_drive_loop.py:2213 |
| claim tests/acceptance/test_drive_loop.py:2195 "the restart resolves drive-loop" (.py) | DL:910 base exec | | test_drive_loop.py:2213 |
| claim tests/acceptance/test_drive_loop.py:2195 (neither) | DL:908 `exit 0` | | test_drive_loop.py:2217 |
| tests/acceptance/test_drive_loop.py:2198 | py (): DL:910 base exec; py lean: DL:897 `--lean` dropped; neither rows: DL:908 `exit 0` | | test_drive_loop.py:2213, 2215, 2217 |
| tests/acceptance/test_drive_loop.py:2211 | DL:894 restart line removed | | test_drive_loop.py:2211 |
| tests/acceptance/test_drive_loop.py:2213 | DL:910 base exec | | test_drive_loop.py:2213 |
| tests/acceptance/test_drive_loop.py:2215 | DL:897 `${lean:+--lean}` dropped | | test_drive_loop.py:2215 |
| tests/acceptance/test_drive_loop.py:2217 | DL:908 `exit 0` | | test_drive_loop.py:2217 |
| tests/acceptance/test_drive_loop.py:2218 | DL:905-906 message removed; separately DL:897 `2>/dev/null` removed (traceback) | | test_drive_loop.py:2218 |
| tests/acceptance/test_drive_loop.py:2221 | DL:907 `leave_request` removed | | test_drive_loop.py:2075 (via 2221) |
| tests/acceptance/test_drive_loop.py:2223 | DL:910 base exec | | test_drive_loop.py:2232 |
| claim tests/acceptance/test_drive_loop.py:2223 "started by a relative path" (own-file check) | DL:163 own file checked as `${BASH_SOURCE[0]}` | relative path after `cd` | test_drive_loop.py:2233 |
| claim tests/acceptance/test_drive_loop.py:2223 "restarts" | DL:910 base exec | | test_drive_loop.py:2232 |
| tests/acceptance/test_drive_loop.py:2232 | DL:910 base exec | | test_drive_loop.py:2232 |
| tests/acceptance/test_drive_loop.py:2233 | DL:163 own file checked as `${BASH_SOURCE[0]}` | | test_drive_loop.py:2233 |
| tests/acceptance/test_drive_loop.py:2236 | DL:706 a plugin-updated line logged before the check | | test_drive_loop.py:2236 |
| tests/acceptance/test_drive_loop.py:2237 | DL:894 restart line removed | | test_drive_loop.py:2237 |
| tests/acceptance/test_drive_loop.py:2239 | DL:382 settings built once and reused | built at start (base) | test_drive_loop.py:2259 |
| claim tests/acceptance/test_drive_loop.py:2239 "guard hooks are built per session" | DL:382 built once | built at start | test_drive_loop.py:2259 |
| tests/acceptance/test_drive_loop.py:2250 | DL:382 built once | | test_drive_loop.py:2259 (both rows) |
| tests/acceptance/test_drive_loop.py:2256 | DL:913 `exit 3` | | test_drive_loop.py:2256 |
| tests/acceptance/test_drive_loop.py:2257 | DL:172 only `.sh` counts | | test_drive_loop.py:2257 |
| tests/acceptance/test_drive_loop.py:2259 | DL:382 built once | | test_drive_loop.py:2259 |

The drive-end rows are not printed by `mutation-items.sh`. They were still broken: DE:162 classes `UPDATED` as `stop`, which failed `test_drive_end.py` ClassifyTest's "plugin update is a yield" row, the NotifyTest yield rows at line 367, and the FooterTest row.

How the checks ran:
- They ran in the `mutate-ENG-266` scratch (`checkout.sh scratch ... mutate-ENG-266 eng-266-... eng-266-...`). The task tree was committed and clean, so there was nothing uncommitted to copy.
- The test file and `drive-loop.sh` changed twice during the work. Each time, the committed task files were copied into the scratch and committed there. The table comes from the final run, made after the last sync at the tip above.
- No provisioning: stdlib Python and bash, no lockfile, no codegen.
- Each break was applied by `/tmp/claude/implementer-ENG-266/mutate.py`, then the file was reset with `git checkout -- <file>` and `git diff --exit-code`.
- `tree-record.sh` gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing, both before the scratch was created and after it was removed. The two match.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (the full `commands.lint`) at the tip: passes. It covers `bash -n`, `py_compile`, `shellcheck -S warning` (installed), `test_allow_coverage.py`, `test_load_budget.py`, and `migration-check.sh`.
- No stage was skipped, and no spec is blocked.

## Invariant check

- Merging stays gated: upheld. No gh call was added.
- No owner answer is lost: upheld. Every new end path writes a drive request: plugin-updated, the failed restart, and the lock-or-plugin.py end whose release fails. The preflight stop leaves none and pings the owner (class `stop`), as the ticket says. The answer stays in QUESTIONS.md.
- Rules agree across agents, and plugin paths stay portable: no prompt file was touched.

## Unverified assumptions

None added. The new resolution relies on bash `wait $!` after a process substitution, which the tests run for real rather than fake. The ticket already lists the deleted-script inode behavior, which the tests fake by deleting files.

## Defects fixed in code this ticket adds

- `scripts/drive-loop.sh` restart resolver (and `plugin_missing`): with no drive-loop script left, Python's `FileNotFoundError` traceback reached the loop's stderr ahead of the one failure line. Fixed with `2>/dev/null` on both resolver calls. `test_the_restart_resolves_drive_loop` and `test_a_script_missing_at_start_stops_the_loop_loudly` now pin the whole stderr. The S-traceback break fails at line 2218.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 8b8b008e42ffd0722602a1e5308a54467461ff91
