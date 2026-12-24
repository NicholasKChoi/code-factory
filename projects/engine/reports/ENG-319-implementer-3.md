# ENG-319 implementer report

- Ticket ENG-319, branch `eng-319-serve-port-validation`, tip `f2228576ba6f545107475aa3a1193cbb4cc10a63`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-319-serve-port-validation` (base origin/main 753efc82).

## Files touched
- `scripts/serve.py`: `bad_port` helper (fullmatch `[1-9][0-9]{0,4}` and <= 65535; prints `serve.py: invalid port '<value>': expected a TCP port number from 1 to 65535` on stderr); called in `start` after the arg-count check, and in `main` for `stop`/`status` after their count check, before any path is joined; header notes the rule.
- `references/common.md`: Processes sentence adds the `<port>` rule.
- `tests/acceptance/test_serve.py`: new `ServePortTest` (4 tests).

## Tests run
- `test_serve.py` + `test_serve_model.py`: 66 tests OK (existing assertions unchanged). `ServePortTest`: 4 OK.
- Lint pieces of `commands.lint` (bash -n, py_compile, test_allow_coverage 20 OK, test_load_budget 8 OK, migration-check) pass; shellcheck not re-run separately (no .sh touched). `commands.unit`: 163 tests OK (66 skipped, no discord.py). Codegen/build unset.
- Invariants encoded: any non-canonical port exits 2 with the value in stderr and empty stdout for start/stop/status; a pid file outside the state dir (hit by `../x`) and its process survive `stop`; no file appears outside or inside the state dir after `start ../x`; 1 and 65535 accepted, 0 and 65536 rejected; arg count checked before the port.

## Pre-existing tests edited
None.

## Doc claims
- `references/common.md` Processes: "`<port>` must be a TCP port number (1 to 65535); anything else exits 2." True per `serve.py:bad_port` and its callers (all three subcommands return 2).
- `scripts/serve.py` header: "<port> must be a canonical TCP port, 1 to 65535 in decimal digits; any other value exits 2." Same code.
- `bad_port` docstring: "True, after printing the reason, when port is not a canonical TCP port (1-65535, no sign or leading zero)."

## Pinned outputs
None.

## Bug regression
- Test: `tests/acceptance/test_serve.py` `ServePortTest` (copied into a scratch at base 753efc82f44712d4a6ebfd2b27b90754c20f6ac0). Command: `cd tests/acceptance && python3 -m unittest test_serve.ServePortTest`.
- Failed at base on: `test_serve.py:221` `assertEqual(self.run_sub("stop", "../x").returncode, 2)` (`0 != 2`: stop acted on the outside pid file), plus `:209` (`0 != 2` / `1 != 2` for the bad ports) and `:241` (0 and 65536 accepted). Scratch removed.

## Mutation checks
Line: `at f2228576ba6f545107475aa3a1193cbb4cc10a63 b3d650f2efbdfab9`
Run in scratch `mutate-319` (branch tip, no uncommitted state to copy), via `/tmp/implementer-ENG-319/mut.py`, which applied each break to `scripts/serve.py`, ran `python3 -m unittest test_serve.ServePortTest` from the scratch's `tests/acceptance`, and reset. No provisioning needed (stdlib only). `tree-record.py` of the task checkout before and after: clean listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match). Scratch removed.

Rejected alternative for the "canonical, not just numeric" choice: `leading zero allowed` (`[0-9]{1,5}`), and `substring match` (`re.match`); the "parsed" alternative `int()`-based acceptance is covered by the `+80`/` 80`/`080`/Arabic-digit rows.

| item | break (serve.py) | failing line |
|---|---|---|
| tests/acceptance/test_serve.py:204 | bad_port accepts `../x` / `a/b` / `` / `abc` / `+80` / `-1` / ` 80` / `80 ` / `80\n` / `0` / `65536` / `080` / `٣٣` (one break per value, each a separate row below) | tests/acceptance/test_serve.py:209 |
| tests/acceptance/test_serve.py:207 | each of the 13 values exempted in bad_port in turn (`if port == V: return False`), also leading zero allowed (`[0-9]{1,5}`), substring `re.match`, drop upper bound | test_serve.py:209 (each value fails only its own subTests; verified per value) |
| tests/acceptance/test_serve.py:209 | no check in start / in status / in stop+status | tests/acceptance/test_serve.py:209 |
| tests/acceptance/test_serve.py:210 | message to stdout; message omits the value | tests/acceptance/test_serve.py:210 |
| tests/acceptance/test_serve.py:211 | message also printed on stdout | tests/acceptance/test_serve.py:211 |
| tests/acceptance/test_serve.py:213 | exemption of `../x` in bad_port (stop acts on outside file) | tests/acceptance/test_serve.py:221 |
| tests/acceptance/test_serve.py:221 | no check in stop+status | tests/acceptance/test_serve.py:221 |
| tests/acceptance/test_serve.py:222 | status skips the check (`if sub == 'stop' and bad_port(...)`) | tests/acceptance/test_serve.py:222 |
| tests/acceptance/test_serve.py:223 | `stop(state, port)` run before returning 2 on reject (kills victim group) | tests/acceptance/test_serve.py:223 |
| tests/acceptance/test_serve.py:224 | remove the outside pid file before returning 2 | tests/acceptance/test_serve.py:224 |
| tests/acceptance/test_serve.py:226 | no check in start | tests/acceptance/test_serve.py:226 |
| tests/acceptance/test_serve.py:228 | `start` creates `<port>.log` (outside state dir) before the check | tests/acceptance/test_serve.py:228 |
| tests/acceptance/test_serve.py:229 | `start` creates `junk` inside state dir before the check | tests/acceptance/test_serve.py:229 |
| tests/acceptance/test_serve.py:237 | claim "range ends accepted": single digit rejected (`{1,4}`); upper bound exclusive (`< 65535`) | tests/acceptance/test_serve.py:241 |
| tests/acceptance/test_serve.py:239 | `0` exempted; `65536` exempted; `1` rejected; `65535` rejected | tests/acceptance/test_serve.py:241 |
| tests/acceptance/test_serve.py:241 | as above; status valid exits 1 | tests/acceptance/test_serve.py:241 |
| tests/acceptance/test_serve.py:243 | status prints `running` always | tests/acceptance/test_serve.py:243 |
| tests/acceptance/test_serve.py:245 | port check before arg count (`len(args) > 2 and bad_port(args[2])`) | tests/acceptance/test_serve.py:250 |
| tests/acceptance/test_serve.py:247 | same break (row `["../x","../x"]`); usage exit 1 hits all rows | test_serve.py:250 / :249 |
| tests/acceptance/test_serve.py:249 | usage exit code 1 | tests/acceptance/test_serve.py:249 |
| tests/acceptance/test_serve.py:250 | usage text changed; port check first | tests/acceptance/test_serve.py:250 |
| tests/acceptance/test_serve.py:251 | `start` prints the invalid-port message before the count check but still returns usage | tests/acceptance/test_serve.py:251 |
| claim tests/acceptance/test_serve.py:204 "exits 2" | no check in any subcommand | tests/acceptance/test_serve.py:209 |
| claim tests/acceptance/test_serve.py:204 "naming it" | message omits value | tests/acceptance/test_serve.py:210 |
| claim tests/acceptance/test_serve.py:204 "for every subcommand" | no check in start / in status | tests/acceptance/test_serve.py:209 |
| claim tests/acceptance/test_serve.py:213 "touches nothing outside the state dir" | stop-after-reject; remove-after-reject; log outside before reject | test_serve.py:223 / :224 / :228 |
| claim tests/acceptance/test_serve.py:237 "range ends accepted" | `{1,4}` and `< 65535` | tests/acceptance/test_serve.py:241 |
| claim tests/acceptance/test_serve.py:237 "just past them not" | drop upper bound; `0` exempted | tests/acceptance/test_serve.py:241 |
| claim tests/acceptance/test_serve.py:245 "count checked before the port" | port check before count | tests/acceptance/test_serve.py:250 |

Breaks `status skips check` and `warn before count` were run after the first batch (same scratch method; tree-record hash again `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, scratch removed).

## Build / lint
Build, codegen unset. Lint pieces pass as listed. Acceptance spec files edited: `tests/acceptance/test_serve.py` (a unit-style acceptance file), single-file command `python3 -m unittest discover -s tests/acceptance -p test_serve.py`: 14 tests OK at the first commit, 66 with the model file OK at tip.

## Invariant check
Merging stays gated: no `gh pr` step, upheld. Plugin paths: common.md edit keeps `${CLAUDE_PLUGIN_ROOT}` call line. Rules agree: the sentence matches `bad_port`.

## Unverified assumptions added
None.

## Defects / out of scope
None found.

## Verdict
verdict: needs_review
tip: f2228576ba6f545107475aa3a1193cbb4cc10a63
