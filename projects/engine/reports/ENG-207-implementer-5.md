# ENG-207 implementer report

- Ticket: ENG-207, Recover a dead bot's taken drive request even when the OS reused its pid (Bug, Risk high)
- Branch: eng-207-taken-leftover-pid-reuse, base origin/main (dfb625c0)
- Tip: 857827bc8cde17c30be029d1982acfd6d9209d3d
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-207-taken-leftover-pid-reuse

This pass picked up the existing branch. A previous pass had committed e5543405 but wrote no report. I checked that commit against every acceptance criterion and found it covers all eight. I then added one commit (857827bc). It pins `LC_ALL=C` and `TZ=UTC0` for the `ps -o lstart` read, because lstart prints local time. Without the pin, two bots with different time zones would read different identities for one process and recover a live take. A new acceptance case covers it.

Own-commit check: skipped. The checkout had no `origin/eng-207-taken-leftover-pid-reuse` ref before the call. `checkout.sh task` reused the checkout at e5543405.

## Files touched

- bot/run.py: adds `proc_start` (`/proc/<pid>/stat` parsed after the last `)`), `ps_start` (`ps -o lstart=` with locale and time zone pinned), `start_identity` (hex encoding to one alphanumeric segment), and an identity argument to `pid_running`. `leftovers` now parses `<pid>[.<identity>]`. `take_request` builds `<request>.<pid>.<identity>.taken`, or the pid-only form when its own identity cannot be read. The module, `leftovers`, `take_request` and `request_loop` docstrings are updated.
- bot/tests/test_discord.py: `RequestLoopTest`. Adds the `running` and `identities` helpers, gives `leftover` an identity argument, and adds 5 cases.
- tests/acceptance/test_take_request.py: `TakeRequestCase`. Adds the `IDENTITIES` driver, `sleeper` and `identities` helpers, gives `leftover` an identity argument, and adds 3 cases: real lookup on both sources, ps time-zone independence, and two-real-process recovery.

## Tests

- Unit `RequestLoopTest`, run with a stub `discord` package on PYTHONPATH (discord.py is not installed and there is no pip; REPO.md Tooling gaps): 30 run, 30 pass. That covers the existing ENG-191 cases (criterion 8) and the 5 new ones.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`), run as REPO.md defines it: 152 run, OK, 61 skipped. The skipped tests are the discord-dependent ones, a REPO.md tooling gap; CI installs discord.py.
- The full suite with the MagicMock stub has 4 failures and 20 errors, all in `DiscordTest`, `SlashTest` and `ProxyTest`, which need the real discord API. This change does not touch those classes, and `RequestLoopTest` passes 30 of 30 under the same stub.
- Acceptance spec file, edited: `tests/acceptance/test_take_request.py`. Command: `bash run.sh <checkout> "timeout 500 python3 -m unittest discover -s tests/acceptance -p test_take_request.py"` (acceptanceSetup is empty). Result: 14 run, OK, no skips.

Invariants the new tests encode:
- A leftover is live while the process that took it, the same pid with the same identity, still runs.
- A leftover whose pid is held by a process with another identity is recovered once.
- An unreadable identity never makes a leftover dead.
- A pid-only name is dead only when its pid is not running.
- The bot's own take carries its identity, or the pid-only form with no placeholder, and is never recovered by another bot while the taker runs.
- A malformed identity part is skipped and logged without stopping the sweep.
- The real lookup is stable within one process, differs between processes, parses after the last `)`, emits only `[A-Za-z0-9]+`, and the ps source does not depend on the reader's time zone.

Pre-existing tests edited: none of their assertions changed. `RequestLoopTest.leftover` and `TakeRequestCase.leftover` gained an optional `identity` argument. Its default keeps the pid-only name, so existing setups are unchanged (ticket Scope: "its setup follows the name shape only where it must").

## Doc claims

- bot/run.py module docstring: "A request is renamed to <request>.<pid>.<identity>.taken while it is read, identity encoding the bot process's start time (<request>.<pid>.taken when the bot cannot read it). A later sweep takes such a file again once no process holds its pid, or once the process holding the pid has a different start time than the name records." Backed by `take_request` (the `taken` f-string), `leftovers` and `pid_running`.
- `proc_start`: "It is the 20th field after the last ")": the comm field before it may itself hold spaces and ")"." Backed by `rpartition(b")")` and `fields[19]`.
- `ps_start`: "The process's start time as ps -o lstart prints it (one-second resolution), or None. The locale and time zone are pinned: lstart prints local time, so two bots with different ones would read different identities for one process." Backed by `env=dict(os.environ, LC_ALL="C", TZ="UTC0")`. The test `test_the_ps_identity_of_a_process_is_the_same_whatever_the_readers_time_zone` showed different output for TZ=UTC0 and TZ=JST-9 once the pin was removed (mutation a313).
- `start_identity`: "hex-encoded so it is one ASCII alphanumeric name segment; None when unreadable. It differs between a process and a later one given the same pid." Backed by `raw.encode().hex()`. The "differs" sentence rests on the ticket's Unverified assumption about the source; the real-lookup test exercises it on Linux.
- `pid_running`: "Given the identity of the process that took a file, a process now holding pid whose identity reads different reused the pid, so it does not count; an identity that cannot be read counts as running." Backed by `return now is None or now == identity`.
- `leftovers`: "A file named <request>.<pid>.<identity>.taken is gone once no process holds pid or the one holding it has another identity; one named <request>.<pid>.taken once no process holds pid. Any other name is skipped and logged." Backed by the parse and `log.warning` in `leftovers`.
- `take_request`: "each taken file of it whose taker is gone (leftovers)". Backed by `dead = leftovers(path)`.
- `request_loop`: "A request a bot took but did not remove before it died is taken with it once leftovers finds its taker gone". Backed by `take_request`.
- Code comment: "A leftover is renamed to this process's name too, so two bots recovering it cannot both read it." Backed by `recover(leftover, taken)`, which uses the same `taken`.
- `docs/guide.md` was not changed. It holds no `.taken` or pid text, as the ticket's search note says.

Pinned outputs: none.

## Bug regression at base

Base SHA: dfb625c0574280eea71938de136ae92b546a516a. Run in the scratch checkout `regress-ENG-207` (now removed) with the branch's two test files copied in.

- Unit command: `PYTHONPATH=<stub> python3 -m unittest -k reused_pid -k unreadable_identity -k takers_identity -k malformed_identity -k recoverers_own test_discord.RequestLoopTest` (cwd bot/tests).
  - `test_a_malformed_identity_part_is_skipped_and_another_projects_leftover_is_recovered` failed at test_discord.py:1262 in both rows, `AssertionError: Lists differ: [] != [(<good project>, ...)]`. At the base, the well-formed `<pid>.abc123` leftover is skipped, which is the bug.
  - `test_a_recoverers_own_claim_...` failed at :1277 in both rows (`1 != 2`): at the base the take carries no identity.
  - The reused-pid, unreadable-identity and takers-identity tests error with `AttributeError: module 'run' has no attribute 'start_identity'`, because the base has no identity lookup to call. They are not assertion failures at the base. The assertion-level failure of the base parse for each of them is shown by the "base" mutation rows below: u1210, u1222, u1246 row True, u1262 and a324.
- Acceptance command: `python3 -m unittest -k reused_pid -k real_identity -k time_zone test_take_request` (cwd tests/acceptance). All 3 tests error at the base, in their `identities` helper, on the missing `run.start_identity`.

## Mutation checks

The table was built from this `mutation-items.sh` run: `at 857827bc8cde17c30be029d1982acfd6d9209d3d 0fa6c04332fe6ebb`. The tip has not changed since, so that is also the final run.

Every break was applied to bot/run.py in the `mutate-ENG-207` scratch. Each one was run on its own test and reset with `git checkout -- bot/run.py` plus `git diff --exit-code` before the next.

| item | break (bot/run.py) | rejected alternative | failed assertion |
|---|---|---|---|
| test_discord.py:1200 test, :1204 | :250 start_identity returns None | | test_discord.py:1204 |
| test_discord.py:1205 | :250 returns constant `'ab'` | | test_discord.py:1205 |
| test_discord.py:1210 | :283 `dot and not IDENTITY.fullmatch(identity)` -> `dot` (base: identity names skipped) | base behavior | test_discord.py:1210 |
| test_discord.py:1211 | :267 `return False` | every leftover dead | test_discord.py:1211 |
| test_discord.py:1213 test, :1222 | :283 -> `dot` (base) | base behavior | test_discord.py:1222 |
| test_discord.py:1223 (unreadable-identity case) | :267 `return now == identity` | unreadable counts dead | test_discord.py:1223 |
| test_discord.py:1223 (pid-only case) | :264-265 identity None -> `return False` | pid-only dead while running | test_discord.py:1223 |
| test_discord.py:1225 test, :1232 | :250 returns None | | test_discord.py:1232 |
| test_discord.py:1227 row readable=True, :1246 | :345 identity part dropped (base name) | base behavior | test_discord.py:1246 |
| test_discord.py:1227 row readable=False | :345 `'.' + str(own)` (writes `.None`) | placeholder identity | test_discord.py:1246 |
| test_discord.py:1247 | :267 `now != identity` | live take read as dead | test_discord.py:1247 |
| test_discord.py:1248 | :357 `if covered or not own:` | unreadable take fails | test_discord.py:1248 |
| test_discord.py:1249 | :298 `os.remove(taken)` -> `pass` | | test_discord.py:1249 |
| test_discord.py:1251 test, :1253 row "a.b", :1258 | :211 IDENTITY `[A-Za-z0-9.]+` | dot accepted | test_discord.py:1258 |
| test_discord.py:1253 row "" | :283 `dot and identity and not ...` | empty part accepted | test_discord.py:1258 |
| test_discord.py:1261 | :284 warning without the name | | test_discord.py:1261 |
| test_discord.py:1262 | :283 -> `dot` (base) | base behavior | test_discord.py:1262 |
| test_discord.py:1265 test, :1268 row reused=True, :1288 | :264 `if True: return True` (pid-only rule for every name) | identity ignored | test_discord.py:1288 |
| test_discord.py:1268 row reused=False, :1291 | :267 `return False` | every leftover dead | test_discord.py:1291 |
| test_discord.py:1274 | :295 `os.rename` -> `os.link` | | test_discord.py:1274 |
| test_discord.py:1277 | :345 identity part dropped | base behavior | test_discord.py:1277 |
| test_discord.py:1289 | :298 `os.remove(taken)` -> `pass` | | test_discord.py:1289 |
| test_take_request.py:293 test, :297 row proc_start, :306 | :220 `rpartition` -> `partition` | first `)` not last | test_take_request.py:306 |
| test_take_request.py:297 row ps_start | :234 `lstart=` -> `ppid=` | | test_take_request.py:305 |
| test_take_request.py:303 | :250 raw value, not hex-encoded | unencoded identity | test_take_request.py:303 |
| test_take_request.py:304 | :250 appends `os.urandom(2).hex()` | | test_take_request.py:304 |
| test_take_request.py:305 | :224-226 `fields[19]` -> `fields[18]` | | test_take_request.py:305 |
| test_take_request.py:308 test, :312 | :239 ps_start returns None | | test_take_request.py:312 |
| test_take_request.py:313 | :235 TZ pin dropped | local-time read | test_take_request.py:313 |
| test_take_request.py:315 test, :319 | :250 returns None | | test_take_request.py:319 |
| test_take_request.py:320 | :250 returns constant | | test_take_request.py:320 |
| test_take_request.py:324 | :283 -> `dot` (base) | base behavior | test_take_request.py:324 |
| test_take_request.py:325 | :267 `return False` | every leftover dead | test_take_request.py:325 |

Mutation setup:
- Scratch: `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-207 eng-207-taken-leftover-pid-reuse eng-207-taken-leftover-pid-reuse`. ENG-198 is not stacked and is not in the base.
- The task checkout was clean, so nothing was copied in.
- Provisioning: none needed (stdlib only). The unit runs used the scratchpad stub `discord` package on PYTHONPATH, outside every checkout.
- Before any break, the unbroken `RequestLoopTest` and `test_take_request.py` both passed in the scratch.
- `tree-record.sh` on the task checkout gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing, both before the scratch was created and after it was removed. The two match.

## Codegen, build, lint

- codegen: not set.
- build: not set.
- lint (`commands.lint`, via run.sh): pass. Covers `bash -n`, `py_compile`, and `shellcheck -S warning`.
- `git diff --stat origin/main`: only the three files the ticket names. No tool artifacts.
- Acceptance specs I could not run: none.

## Invariant check

- No owner answer is lost: upheld.
  - A request is never left waiting on an unrelated process: a reused pid is detected through its start identity.
  - A live take is never read as dead: an unreadable identity and a pid-only name are both treated as live while their pid runs, and the ps read is pinned to one locale and time zone.
  - Atomic rename-claim, `covered`, the hold check and precedence are unchanged. All ENG-191 cases still pass.
- Rules agree across agents: no prompt edited.
- Merging stays gated: no PR step added.
- Plugin paths stay portable: no prompt edited.

## Unverified assumptions added

None. The ticket already lists the start-identity source assumption. The time-zone behavior of `ps -o lstart` is tested for real, not faked.

## Out-of-scope findings

- The `ps` source on macOS and BSD is untested by any test (the ticket already says so). Each sweep runs one `ps` per leftover that carries an identity, up to a 5 s timeout each. That is bounded, but a slow `ps` would slow the sweep.

## Verdict

verdict: needs_review
tip: 857827bc8cde17c30be029d1982acfd6d9209d3d
