# ENG-266 implementer (report 11, Rework 1)

- Ticket: ENG-266. Branch `eng-266-drive-loop-plugin-updated`. Tip `4b44447f9f98656976c180d20a32102bb7d8b110`, one commit on top of `8786ffd`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-266-drive-loop-plugin-updated`. Base `origin/main` (`fc5887b`).
- Own-commit check: skipped. The checkout had no `origin/eng-266-drive-loop-plugin-updated` ref before the call. `checkout.sh task` reused the checkout at `8786ffd`, so the tip did not change.
- Rework 1 Required fixes: the one item is done and ticked in the ticket.

## Files touched

- `scripts/drive-loop.sh` (`plugin_missing`): the inline resolver now ends with `break` after it prints a missing name, and exits 0 with no output when every name resolves. Any non-zero rc prints `plugin.py`. Only rc 0 with empty output returns 1 ("none missing"), and rc 0 with output echoes that output.
- `tests/acceptance/test_drive_loop.py`:
  - `test_a_script_missing_at_start_stops_the_loop_loudly` gains the row `("plugin.py", broken=True)`.
  - The new helper `PluginUpdateTest.make_missing` (at the end of the class) either removes the script or keeps `plugin.py` and overwrites it with `def script_cmd(:`, a syntax error.
  - I put the helper at the end of the class so the table keeps its four lines. That way no later test's lines shift.

## Tests

- Before the fix: `test_drive_loop.py` (PluginUpdateTest) passed 10/10 at `bc2c38e`.
- At `bc2c38e`, which has the same `drive-loop.sh` as the final tip (the test file was only reshaped after it):
  - `scripts/test-parallel.sh`: 97/97 modules passed.
  - `commands.unit`: 163 tests OK, 66 skipped (discord.py is absent, a Tooling gap).
- At the final tip `4b44447`: the whole `test_drive_loop.py` module passed, 79 tests OK.
- Invariant the new row encodes: a `plugin.py` that is present but cannot import counts as missing at the preflight. The loop then exits 1, prints the install-incomplete line naming `plugin.py` on stderr, runs no claude session, takes no lock, and leaves no request. Its log classifies as `stop`/`yes` with `plugin.py` in `reason`.
- No acceptance spec file was added. I edited the existing spec `tests/acceptance/test_drive_loop.py` and ran it alone: `python3 -m unittest discover -s tests/acceptance -p test_drive_loop.py` gave OK (79). `commands.acceptanceSetup` is empty.

## Pre-existing tests edited

- `tests/acceptance/test_drive_loop.py:test_a_script_missing_at_start_stops_the_loop_loudly`:
  - Added the broken-`plugin.py` row.
  - The row loop now unpacks `(name, broken)`, and the subTest gains `broken=`.
  - The removal goes through `make_missing`.
  - No assertion changed.
  - The rule that allows it: the Rework 1 fix ("Add a row to `test_a_script_missing_at_start_stops_the_loop_loudly`").

## Doc claims

- No doc or comment sentence was added or changed.
- The existing comment `drive-loop.sh:160-162`, "a resolver that fails for another reason prints plugin.py", is now true: `plugin_missing` prints `plugin.py` on every non-zero rc from the heredoc, and an uncaught exception gives a non-zero rc.
- Docstring of the new test helper: "Removes a script from the copy, or keeps it (broken) and makes it fail to import." This is true of `make_missing`.

## Mutation checks

at 4b44447f9f98656976c180d20a32102bb7d8b110 4ee3392bf6e4027f

- What this table covers: rework rows only, for the items whose line or text changed in this pass. The other items keep their rows in ENG-266-implementer-5.md and ENG-266-implementer-9.md. Their lines and text did not change: the table kept its four lines and the helper sits after the last test.
- DL means `scripts/drive-loop.sh`.

| Item | Break | Alternative | Failing assertion |
|------|-------|-------------|-------------------|
| tests/acceptance/test_drive_loop.py:2087 | DL:204 preflight `if missing=$(plugin_missing)` -> `if false` (P-off) | | test_drive_loop.py:2093 (literal rows and guard rows), 2094 (plugin.py, lock, broken plugin.py) |
| claim tests/acceptance/test_drive_loop.py:2087 "a script missing at start stops the loop" | P-off | | test_drive_loop.py:2093 |
| claim tests/acceptance/test_drive_loop.py:2087 "loudly" | DL:210 stderr line removed (P-noerr) | | test_drive_loop.py:2094 (all 11 rows) |
| tests/acceptance/test_drive_loop.py:2089 | Per row, drop the row's name from DL:155 `plugin_files` / DL:157 `guards` / DL:158 `plugin_resolved`. For the plugin.py row, also restore the fail-open `sys.exit(1)` / `rc == 1` mapping. For the broken plugin.py row, the mapping restore alone (B1). | B1: the base's exit-1-means-resolved mapping | test_drive_loop.py:2093 (code-repo.sh, usage-cap.py), 2094 (next.sh, discovery.sh, run-pass.py, plugin.py, lock, 3 guards, broken plugin.py) |
| tests/acceptance/test_drive_loop.py:2290 | `plugin_copy` (test_drive_loop.py:1661) also ignores `plugin.py`, so the copy lacks the file the broken row needs | | test_drive_loop.py:2290 (broken plugin.py row, in `make_missing`) |

- B1 detail:
  - Under B1 the broken row fails at 2094. The stderr there is the traceback plus "a manager is already running for test:", which is the bug the review found.
  - Every other row passes under B1.
- Where the checks ran: the `mutate-ENG-266` scratch (`checkout.sh scratch ... mutate-ENG-266 eng-266-drive-loop-plugin-updated eng-266-drive-loop-plugin-updated`) at `4b44447`.
  - The task tree was clean, so nothing was copied in and nothing was committed in the scratch.
  - No provisioning was needed: the tests use only the stdlib and the system shellcheck.
  - Each break was reset with `git checkout -- <file>`, then `git diff --exit-code`.
  - The per-row breaks ran through `/tmp/implementer-ENG-266/rows.sh`.
  - The scratch was then removed.
- `tree-record.sh` on the task checkout:
  - Before: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
  - After: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
  - The two match.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- `commands.lint` passed in full at `bc2c38e` (bash -n, py_compile, shellcheck -S warning, allow coverage 19 OK, load budget 8 OK, migration-check). The script has not changed since then.
- At the final tip I re-ran `bash -n`, `shellcheck -S warning` on `drive-loop.sh`, and `py_compile` on the test file. All passed.

## Invariant check

- Merging stays gated: holds. No gh call was touched.
- No owner answer is lost: holds, and is now closer to the ticket. A broken `plugin.py` no longer reaches `lock_cmd acquire` and the `--from-answer` "already running" exit 0, which dropped a request silently. The preflight now stops the loop loudly and pings the owner.

## Unverified assumptions added

none

## Defects fixed in code this ticket changes

- `scripts/drive-loop.sh` `plugin_missing`: a `plugin.py` that failed to import passed the check, because rc 1 was read as "every name resolves". Covered by the broken-`plugin.py` row of `test_a_script_missing_at_start_stops_the_loop_loudly`.

## Out-of-scope findings

none

## Verdict
verdict: needs_review
tip: 4b44447f9f98656976c180d20a32102bb7d8b110
