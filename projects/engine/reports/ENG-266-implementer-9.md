# ENG-266 implementer (report 9)

- Ticket: ENG-266 (Feature, risk high), relaunched after Re-spec 2. Delta implemented: a
  `plugin-updated` end whose `release` fails waits `CODE_FACTORY_LOCK_LEASE` seconds before it
  writes the drive request; the criterion-5 test now requires `manager=free` at the write.
- Branch: `eng-266-drive-loop-plugin-updated`, tip `8786ffd8c9966bc2a3403873c32f5e9009a946c8`, base
  `origin/main` `fc5887b` (ENG-265 integrated). Prior tip `8b8b008` kept; one commit on top.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-266-drive-loop-plugin-updated`
  (reused by `checkout.sh task`; the checkout held no `origin/<branch>` ref, so the own-commit check
  was skipped per common.md; the tip did not move).

## Files touched (this pass)

- `scripts/drive-loop.sh`: end path. When `release` fails (only reachable on a plugin-updated end),
  the loop reads `CODE_FACTORY_LOCK_LEASE` (a positive integer of at most 18 digits, else 60) and
  sleeps that long before `trap - EXIT`, the flock drop, and `leave_request`. An end whose release
  succeeds does not wait. The header's plugin-check and drive-request paragraphs are updated.
- `tests/acceptance/test_drive_loop.py`: `FAST_SLEEP` shim records and skips a wait of
  `CODE_FACTORY_LOCK_LEASE` seconds when `LEASE_SLEEPS` is set. The lease test is renamed
  `test_an_end_without_lock_or_plugin_py_writes_its_request_once_the_lease_lapsed` and asserts
  `manager=free` at the write. New `test_only_an_end_whose_release_fails_waits_for_the_lease`. The
  pass-1, debounce, and either-form tests now pass a 2 s lease with `FAST_RENEW`, so their
  failed-release rows wait 2 s instead of 60 s. All of these tests were added on this branch, not
  pre-existing.

Earlier pass (report 5, still on the branch): `scripts/drive-end.py`, `bot/run.py` docstring,
`docs/guide.md` Drives bullets, `tests/acceptance/test_drive_end.py`, plus the rest of the
`drive-loop.sh` and `test_drive_loop.py` work.

## Tests run

- `PluginUpdateTest` (10 tests): OK. The invariants they encode are those in report 5, plus:
  - Criterion 5: for `lock` and `plugin.py` removed in pass 1, the loop exits 0. When the request is
    written, the flock is free and the manager lock is free (`lock.sh status` is empty, so the stale
    lease has lapsed). Another owner's `acquire` then succeeds, and no loop or renewer process is
    left.
  - Only a failed release waits: the `plugin.py` row records one lease wait (`60`), and the
    `next.sh` row (release succeeds) records none.
  - Criterion 4: the pass-1 rows now all show `flock=free manager=free` at the write, `plugin.py`
    included.
- Full acceptance suite at the tip, `scripts/test-parallel.sh`: 97/97 modules passed (247 s).
- `commands.unit` (`bot/tests`): 163 run, OK, 66 skipped. `discord.py` is not installed (REPO.md
  Tooling gaps).
- No acceptance spec beyond the ticket's own `tests/acceptance` cases. Run:
  `cd tests/acceptance && timeout 590 python3 -m unittest test_drive_loop.PluginUpdateTest`. Result: OK.
  `acceptanceSetup` is empty.

## Pre-existing tests edited

None in this pass. The tests edited are this branch's own (listed above). Report 5 lists the
pre-existing setup-only edits, and they are unchanged.

## Doc claims

- Header: "When the missing script is lock or plugin.py, the release fails. A plugin-updated end whose
  release fails goes on: with its renewer stopped, it waits CODE_FACTORY_LOCK_LEASE seconds (a
  positive integer, else 60) before it writes the request, so the lease has lapsed by then; an end
  whose release succeeds writes it at once."
  - Backed by `drive-loop.sh` end block: `kill "$renewer"`, then `(( release_rc == 0 || updated ))`,
    then `if (( release_rc != 0 ))` with the lease parse and `sleep "$lease"`, before
    `leave_request`.
  - `updated` is set only by `plugin_updated`, so only a plugin-updated end reaches the wait.
  - Tests: t5 (`manager=free`) and t10 (the wait count).
- Header: "(a plugin-updated stop that cannot release it waits out the lease instead), so no start
  after the write finds this loop's flock or manager lock held." Backed by the same block. The flock
  is dropped (`exec 9>&-`) and the lease has lapsed or been released before `leave_request`.
- Comment at the wait: "With lock itself gone the release fails, so the stopped renewer's lease must
  lapse before the request exists: a start from it that met this loop's stale lease would drop it as
  routed."
  - Backed by `drive-loop.sh` `acquire` handling: a `--from-answer` start that gets `HELD drive ...`
    prints "a manager is already running" and exits 0 with no request.

## Pinned outputs

None.

## Mutation checks

The table was built from: `at 8786ffd8c9966bc2a3403873c32f5e9009a946c8 cf1040ed97fcad81`

- Breaks are in `scripts/drive-loop.sh` (DL) unless marked DE (`scripts/drive-end.py`). They are
  named by the driver's keys in `/tmp/claude/implementer-ENG-266/mutate2.py`.
- Every cited line is the first failing assertion of that subtest. A helper assertion is cited with
  the item's call line that reached it.
- Every item was re-run at this tip, because the test lines shifted.

New breaks for this pass:
- W-nowait: the lease `sleep` becomes `:`.
- W-always: the wait runs on every end (`if true`).
- W-afterwrite: the wait is moved after `leave_request`.

| item | break | alternative | failing assertion |
|---|---|---|---|
| tests/acceptance/test_drive_loop.py:1995 | DE `summarize` path returns 1 (DE-fail) | | test_drive_loop.py:1995 (via 2100) |
| tests/acceptance/test_drive_loop.py:2068 | DL `plugin-updated:` written `plugin update:` (U-noprefix) | | test_drive_loop.py:2068 (via 2115) |
| tests/acceptance/test_drive_loop.py:2070 | DL plugin-updated line drops `from <dir>/scripts` (U-nodir) | | test_drive_loop.py:2070 (via 2115) |
| tests/acceptance/test_drive_loop.py:2073 | DL `total cost:` skipped when updated (U-nototal) | | test_drive_loop.py:2073 (via 2115) |
| tests/acceptance/test_drive_loop.py:2074 | DL `ended` skipped when updated (U-noended) | | test_drive_loop.py:2074 (via 2115) |
| tests/acceptance/test_drive_loop.py:2077 | DL `plugin_updated` does not set `yielded` (U-notyield) | | test_drive_loop.py:2077 (via 2119) |
| tests/acceptance/test_drive_loop.py:2079 | DL request written without `source=drive-loop` (R-request) | | test_drive_loop.py:2079 (via 2119) |
| tests/acceptance/test_drive_loop.py:2087 | DL preflight `if false` (P-off) | | test_drive_loop.py:2093 |
| claim tests/acceptance/test_drive_loop.py:2087 "a script missing at start stops the loop" | P-off | | test_drive_loop.py:2093 |
| claim tests/acceptance/test_drive_loop.py:2087 "loudly" | DL preflight stderr line removed (P-noerr) | | test_drive_loop.py:2094 |
| tests/acceptance/test_drive_loop.py:2089 | DL drop the row's name from `plugin_files`/`plugin_resolved` (plugin.py: also fail-open), one run per name | | test_drive_loop.py:2093 (code-repo.sh, usage-cap.py), 2094 (next.sh, discovery.sh, run-pass.py, plugin.py, lock, 3 guards) |
| tests/acceptance/test_drive_loop.py:2093 | P-off | | test_drive_loop.py:2093 |
| tests/acceptance/test_drive_loop.py:2094 | P-noerr | | test_drive_loop.py:2094 |
| tests/acceptance/test_drive_loop.py:2097 | DL preflight and start check off, loud check after `discover_at_start` (P-after-discovery) | a single check after discovery | test_drive_loop.py:2097 (next.sh, run-pass.py rows) |
| tests/acceptance/test_drive_loop.py:2098 | DL preflight off, loud check after the debounce (P-after-locks) | the check after the locks | test_drive_loop.py:2098 |
| tests/acceptance/test_drive_loop.py:2099 | DL preflight writes a drive request before exit 1 (P-request) | | test_drive_loop.py:2099 |
| tests/acceptance/test_drive_loop.py:2101 | DL stop line written as `plugin-updated:` (P-yieldline) | the yield-classed line at start | test_drive_loop.py:2101 |
| tests/acceptance/test_drive_loop.py:2102 | DL stop line without name and dir (P-noname) | | test_drive_loop.py:2102 |
| tests/acceptance/test_drive_loop.py:2104 | DL iteration-top check removed (U-notop) | | test_drive_loop.py:2114 |
| claim tests/acceptance/test_drive_loop.py:2104 "a script removed during pass 1 ends the loop" | U-notop | | test_drive_loop.py:2114 |
| claim tests/acceptance/test_drive_loop.py:2104 "with a request" | U-notyield | | test_drive_loop.py:2077 (via 2119) |
| tests/acceptance/test_drive_loop.py:2106 | DL drop the row's name, one run per name | | test_drive_loop.py:2114 (6 rows), 2113 (plugin.py) |
| tests/acceptance/test_drive_loop.py:2113 | DL `status=1` on the plugin-updated end (U-status1) | | test_drive_loop.py:2113 |
| tests/acceptance/test_drive_loop.py:2114 | U-notop | | test_drive_loop.py:2114 |
| tests/acceptance/test_drive_loop.py:2115 | U-noprefix | | test_drive_loop.py:2068 (via 2115) |
| tests/acceptance/test_drive_loop.py:2117 | DE `UPDATED` classed `stop` (DE-stop) | plugin-updated as a stop | test_drive_loop.py:2117 |
| tests/acceptance/test_drive_loop.py:2119 | U-notyield | | test_drive_loop.py:2077 (via 2119) |
| tests/acceptance/test_drive_loop.py:2120 | DL `exec 9>&-` moved after `leave_request` (U-flockafter); separately W-nowait (plugin.py row); separately release moved after the write (U-releaseafter) | request written without the lease wait (W-nowait) | test_drive_loop.py:2120 |
| tests/acceptance/test_drive_loop.py:2122 | DL start check off (D-nostartcheck) | | test_drive_loop.py:2132 |
| claim tests/acceptance/test_drive_loop.py:2122 "removed during the debounce" | DL debounce sleep removed (D-nosleep) | | test_drive_loop.py:2130 |
| claim tests/acceptance/test_drive_loop.py:2122 "runs no session" | D-nostartcheck | check only at the iteration top | test_drive_loop.py:2132 |
| tests/acceptance/test_drive_loop.py:2124 | DL drop the row's name, one run per name | | test_drive_loop.py:2131 (all 11 rows) |
| tests/acceptance/test_drive_loop.py:2130 | D-nosleep | | test_drive_loop.py:2130 |
| tests/acceptance/test_drive_loop.py:2131 | DL start check's end sets `status=1` (D-startstatus) | a loud stop at loop start | test_drive_loop.py:2131 |
| tests/acceptance/test_drive_loop.py:2132 | D-nostartcheck | | test_drive_loop.py:2132 |
| tests/acceptance/test_drive_loop.py:2133 | U-noprefix | | test_drive_loop.py:2068 (via 2133) |
| tests/acceptance/test_drive_loop.py:2134 | U-notyield | | test_drive_loop.py:2077 (via 2134) |
| tests/acceptance/test_drive_loop.py:2136 | DL resolver counts only `.sh` (F-shonly) | one-form `.sh` check | test_drive_loop.py:2151 |
| claim tests/acceptance/test_drive_loop.py:2136 "serve in either form" (.sh) | DL resolver counts only `.py` (F-pyonly) | one-form `.py` check | test_drive_loop.py:2151 (sh rows) |
| claim tests/acceptance/test_drive_loop.py:2136 "serve in either form" (.py) | F-shonly | one-form `.sh` check | test_drive_loop.py:2151 (py rows) |
| tests/acceptance/test_drive_loop.py:2139 | sh rows F-pyonly; py rows F-shonly; neither rows drop the name | | test_drive_loop.py:2151 (all 12 rows) |
| tests/acceptance/test_drive_loop.py:2151 | F-shonly | | test_drive_loop.py:2151 |
| tests/acceptance/test_drive_loop.py:2153 | DL iteration-top `&&` flipped to `\|\|` (F-invert) | | test_drive_loop.py:2068 (via 2153, neither rows) |
| tests/acceptance/test_drive_loop.py:2155 | F-invert | | test_drive_loop.py:2155 |
| tests/acceptance/test_drive_loop.py:2156 | DL a plugin-updated line logged before the check (F-alwayslog) | | test_drive_loop.py:2156 |
| tests/acceptance/test_drive_loop.py:2158 | W-nowait | | test_drive_loop.py:2174 |
| claim tests/acceptance/test_drive_loop.py:2158 "an end without lock or plugin.py writes its request" | U-notyield | | test_drive_loop.py:2077 (via 2172) |
| claim tests/acceptance/test_drive_loop.py:2158 "once the lease lapsed" | W-afterwrite | wait after the write | test_drive_loop.py:2174 |
| tests/acceptance/test_drive_loop.py:2161 | W-nowait | | test_drive_loop.py:2174 (lock, plugin.py rows) |
| tests/acceptance/test_drive_loop.py:2170 | DL `\|\| updated` dropped (K-tolerate) | a failed release stops the end | test_drive_loop.py:2170 |
| tests/acceptance/test_drive_loop.py:2171 | U-noprefix | | test_drive_loop.py:2068 (via 2171) |
| tests/acceptance/test_drive_loop.py:2172 | U-notyield | | test_drive_loop.py:2077 (via 2172) |
| tests/acceptance/test_drive_loop.py:2174 | W-nowait; separately W-afterwrite | request written without waiting | test_drive_loop.py:2174 |
| tests/acceptance/test_drive_loop.py:2178 | DL renewer not killed (K-nokill) | | test_drive_loop.py:2178 (lock row) |
| tests/acceptance/test_drive_loop.py:2179 | K-nokill | | test_drive_loop.py:2179 (plugin.py row) |
| tests/acceptance/test_drive_loop.py:2181 | W-always | | test_drive_loop.py:2198 |
| claim tests/acceptance/test_drive_loop.py:2181 "only an end whose release fails" | W-always | wait at every plugin-updated end | test_drive_loop.py:2198 (next.sh row) |
| claim tests/acceptance/test_drive_loop.py:2181 "waits for the lease" | W-nowait | | test_drive_loop.py:2198 (plugin.py row) |
| tests/acceptance/test_drive_loop.py:2184 | plugin.py row W-nowait; next.sh row W-always | | test_drive_loop.py:2198 |
| tests/acceptance/test_drive_loop.py:2191 | U-status1 | | test_drive_loop.py:2191 |
| tests/acceptance/test_drive_loop.py:2192 | U-noprefix | | test_drive_loop.py:2068 (via 2192) |
| tests/acceptance/test_drive_loop.py:2193 | U-notyield | | test_drive_loop.py:2077 (via 2193) |
| tests/acceptance/test_drive_loop.py:2198 | W-nowait | | test_drive_loop.py:2198 |
| tests/acceptance/test_drive_loop.py:2200 | DL `phase` via literal `lock.sh` (L-phaselit) | | test_drive_loop.py:2212 |
| claim tests/acceptance/test_drive_loop.py:2200 "lock calls resolve at each call" (phase) | L-phaselit | path bound at start | test_drive_loop.py:2212 |
| claim tests/acceptance/test_drive_loop.py:2200 (yield-requested) | DL literal `lock.sh` yield-requested (L-yieldlit) | path bound at start | test_drive_loop.py:2212 |
| claim tests/acceptance/test_drive_loop.py:2200 (release) | DL literal `lock.sh` release (L-releaselit) | path bound at start | test_drive_loop.py:2212 |
| claim tests/acceptance/test_drive_loop.py:2200 (renew) | DL literal `lock.sh` renew (L-renewlit) | path bound at start | test_drive_loop.py:2215 |
| tests/acceptance/test_drive_loop.py:2208 | F-invert | | test_drive_loop.py:2208 |
| tests/acceptance/test_drive_loop.py:2212 | L-yieldlit | | test_drive_loop.py:2212 |
| tests/acceptance/test_drive_loop.py:2215 | L-renewlit | | test_drive_loop.py:2215 |
| tests/acceptance/test_drive_loop.py:2216 | DL final `exit 3` (G-exit3) | | test_drive_loop.py:2216 |
| tests/acceptance/test_drive_loop.py:2217 | F-alwayslog | | test_drive_loop.py:2217 |
| tests/acceptance/test_drive_loop.py:2219 | DL base `exec bash "${BASH_SOURCE[0]}"` (S-base) | the base restart | test_drive_loop.py:2237 |
| claim tests/acceptance/test_drive_loop.py:2219 "the restart resolves drive-loop" (.py) | S-base | | test_drive_loop.py:2237 |
| claim tests/acceptance/test_drive_loop.py:2219 (neither) | DL failure branch `exit 0` (S-exit0) | | test_drive_loop.py:2241 |
| tests/acceptance/test_drive_loop.py:2222 | py (): S-base; py lean: `--lean` dropped (S-nolean); neither rows: S-exit0 | | test_drive_loop.py:2237, 2239, 2241 |
| tests/acceptance/test_drive_loop.py:2235 | DL restart line removed (S-noecho) | | test_drive_loop.py:2235 |
| tests/acceptance/test_drive_loop.py:2237 | S-base | | test_drive_loop.py:2237 |
| tests/acceptance/test_drive_loop.py:2239 | S-nolean | | test_drive_loop.py:2239 |
| tests/acceptance/test_drive_loop.py:2241 | S-exit0 | | test_drive_loop.py:2241 |
| tests/acceptance/test_drive_loop.py:2242 | DL failure message removed (S-nomsg); separately resolver `2>/dev/null` removed (S-traceback) | | test_drive_loop.py:2242 |
| tests/acceptance/test_drive_loop.py:2245 | DL failure branch `leave_request` removed (S-norequest) | | test_drive_loop.py:2077 (via 2245) |
| tests/acceptance/test_drive_loop.py:2247 | S-base | | test_drive_loop.py:2256 |
| claim tests/acceptance/test_drive_loop.py:2247 "started by a relative path" (own-file check) | DL own file checked as `${BASH_SOURCE[0]}` (O-relown) | relative path after `cd` | test_drive_loop.py:2257 |
| claim tests/acceptance/test_drive_loop.py:2247 "restarts" | S-base | | test_drive_loop.py:2256 |
| tests/acceptance/test_drive_loop.py:2256 | S-base | | test_drive_loop.py:2256 |
| tests/acceptance/test_drive_loop.py:2257 | O-relown | | test_drive_loop.py:2257 |
| tests/acceptance/test_drive_loop.py:2260 | F-alwayslog | | test_drive_loop.py:2260 |
| tests/acceptance/test_drive_loop.py:2261 | S-noecho | | test_drive_loop.py:2261 |
| tests/acceptance/test_drive_loop.py:2263 | DL settings built once and reused (H-cache) | built at start (base) | test_drive_loop.py:2283 |
| claim tests/acceptance/test_drive_loop.py:2263 "guard hooks are built per session" | H-cache | built at start | test_drive_loop.py:2283 |
| tests/acceptance/test_drive_loop.py:2274 | H-cache | | test_drive_loop.py:2283 (both rows) |
| tests/acceptance/test_drive_loop.py:2280 | G-exit3 | | test_drive_loop.py:2280 |
| tests/acceptance/test_drive_loop.py:2281 | F-shonly | | test_drive_loop.py:2281 |
| tests/acceptance/test_drive_loop.py:2283 | H-cache | | test_drive_loop.py:2283 |

How the checks ran:
- They ran in the `mutate-ENG-266` scratch, created with
  `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-266 eng-266-drive-loop-plugin-updated eng-266-drive-loop-plugin-updated`
  at `8786ffd`. The task tree was committed and clean, so there was nothing to copy in.
- No provisioning: stdlib Python and bash, no lockfile, no codegen.
- Each break was applied and reset by `mutate2.py`, with `git checkout -- <file>`, then
  `git diff --exit-code`. The scratch was clean after the last break.
- The DE-stop break also failed the `test_drive_end.py` classify, notify (yield rows), and footer rows.
- `tree-record.sh` on the task checkout gave the same output before the scratch was created and
  after it was removed: an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
  The two match.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (the full `commands.lint`): passes at the tip. It covers `bash -n`, `py_compile`,
  `shellcheck -S warning` (installed), allow coverage, load budget, and migration-check.
  `shellcheck -S warning scripts/drive-loop.sh` is clean.
- No stage was skipped, and no spec is blocked.

## Spec-gate notes

- Lease read like `lock`: a positive integer, else 60. Done, with an extra cap of 18 digits against
  bash overflow. A value `lock.sh` rejects (non-integer, 0) also breaks `lock.sh`'s own lease
  checks, so no test covers the fallback branch.
- The preflight checks `plugin.py` before resolving: `plugin_missing` tests the literal files,
  `plugin.py` among them, before it runs the resolver.
- Restart recursion guard in the criterion-10 test: `FLOCK_STUB` queues the rerun only once, so the
  restarted loop ends without restarting again (`test_a_loop_started_by_a_relative_path_restarts`).

## Invariant check

- Merging stays gated: upheld. No gh call was added.
- No owner answer is lost: upheld.
  - The failed-release end now writes its request only after the stale lease has lapsed, so the
    bot's restart no longer meets `HELD drive` and drops the request. This closes review 6's
    blocking finding.
  - Every end path still writes a request or pings the owner.
- Rules agree across agents, plugin paths portable: no prompt file was touched.

## Unverified assumptions

None added.

## Defects fixed in code this ticket adds

- `scripts/drive-loop.sh`, plugin-updated end with a failed `release`: the request was written while
  the stale lease was live (review 6, Re-spec 2). Covered by
  `test_an_end_without_lock_or_plugin_py_writes_its_request_once_the_lease_lapsed` and
  `test_only_an_end_whose_release_fails_waits_for_the_lease`.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 8786ffd8c9966bc2a3403873c32f5e9009a946c8
