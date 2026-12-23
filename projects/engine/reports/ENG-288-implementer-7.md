# ENG-288 implementer report 7

- Ticket ENG-288, branch `eng-288-port-serve`, tip `86372b83a9447981b9cd82042e29bfb6cb1c1554`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-288-port-serve`. One commit on `origin/main` 912c806 (the model's `origin.commit`).

## Files touched
- `scripts/serve.py` (new): the port; docstring is the old header with `.sh` -> `.py`; starts the server through `plugin.script_cmd("run", ...)` with `start_new_session`, stdin `/dev/null`, stdout and stderr to the log; `child.poll()` for the exited check; `os.killpg` in `stop`.
- `scripts/serve.sh`: deleted.
- `tests/acceptance/models/serve.json` (new): 4 states (idle, running, foreign, stale), 11 inputs, 26 transitions; exits 0, 1, 2.
- `tests/acceptance/test_serve_model.py` (new): `ModelCase` with per-case free port and scratch state dir, a teardown that kills every recorded group and fails when a group or the port survives. Imports only `free_port` from `test_serve`, so discover runs no case twice.
- `tests/acceptance/test_serve.py`: runs `serve.py` via `sys.executable`; new `ServeProcessTest` (script_cmd and no `.sh`, group kill with a child process, fast exit, captured pipes).
- `tests/acceptance/test_allow_coverage.py`: serve cases moved to `python3`/`serve.py`.
- `agents/review.md`, `references/common.md`, `commands/init.md`, `commands/manage.md`: call lines and mentions now `serve.py`.
- `$FACTORY_DIR/BACKLOG.md`: one `[follow-up ENG-288]` item (quirk below). Not part of the branch commit (state dir).
- `scripts/allow.py`: no edit (no `serve.sh` text there); `test_python_allow_rules_migration.py` untouched.

## Tests run
- `test_serve` 9 OK; `test_serve_model` 52 OK (26 transitions x sh and py; sh ran from the archive at 912c806 after `serve.sh` was deleted; before the deletion it ran against live `serve.sh` and passed 52/52); `test_allow_coverage` 20 OK; `test_load_budget` OK; `test_plugin`, `test_allow` OK; `bot/tests` 163 OK (66 skipped, discord.py absent); `migration-check.py` OK. Combined final run of serve, model, allow_coverage, load_budget, plugin: 94 OK.
- Invariants encoded: the stop signals the group (child process dies); an exited unreaped child is detected within the wait; the captured pipes close; per-case teardown leaves no group and no listener.

## Pre-existing tests edited
- `test_serve.py` `serve()` helper: interpreter and path to `serve.py` (Scope 4); all assertions unchanged.
- `test_allow_coverage.py:test_reads_the_subcommand_and_the_bare_form`, `:test_rules_parse_for_every_bash_and_python_rule`, `:test_gated_subcommand_is_matched_on_its_subcommand`: serve call strings and rule keys moved to `python3`/`serve.py` (Scope 4); meanings kept (start/stop/status covered, restart a problem).
- `test_allow_coverage.py:test_pinned_shapes_hold_in_both_interpreters` renamed `test_pinned_shapes_hold`: its `bash`/`serve.sh` pass can no longer exist once `serve.sh` is deleted (`allow` emits a `.sh` rule only while the file exists); the python3 start/stop/status rules are asserted as before and `serve.sh` absent from `--print` is added.

## Doc claims
- `scripts/serve.py` docstring: the old header with `.sh` -> `.py` only (compare with `git show origin/main:scripts/serve.sh`).
- `references/common.md`: "`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/serve.py" start <dir> <port> "<command>" [timeout-s]`. It runs the command through run-command.py in its own process group ... Stop it with `serve.py stop <port>`; `serve.py status <port>` checks it." (unchanged wording apart from the name; `serve.py` `start`, `stop`, `status`).
- `commands/init.md` and `commands/manage.md`: `serve.sh start` -> `serve.py start` (allow rule `("serve", " start *")` in `scripts/allow.py` WITH_RUN).

## Mutation checks
`at 86372b83a9447981b9cd82042e29bfb6cb1c1554 830c2c739b4eed47`. Ran in scratch `mutate-288` (provisioning: none needed, stdlib only; `checkout.sh scratch` of the branch). `tree-record.py` of the task checkout before and after: clean listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. Test lines below are the final ones.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_allow_coverage.py:195 | `allow.py` serve ` start *` row renamed | tests/acceptance/test_allow_coverage.py:195 |
| tests/acceptance/test_allow_coverage.py:218 | any of the three allow breaks below | 220, 222 |
| tests/acceptance/test_allow_coverage.py:220 | `allow.py` serve ` stop *` / ` status *` rows renamed | tests/acceptance/test_allow_coverage.py:220 |
| tests/acceptance/test_allow_coverage.py:222 | `allow.py` serve ` start *` row renamed | tests/acceptance/test_allow_coverage.py:222 |
| tests/acceptance/test_allow_coverage.py:224 | empty `scripts/serve.sh` added (allow emits the bash rule) | tests/acceptance/test_allow_coverage.py:224 |
| tests/acceptance/test_serve.py:139 | see the claims below | 140, 141 |
| claim tests/acceptance/test_serve.py:139 resolves to the py | `plugin.py` skips the `.py` for serve, `serve.sh` present | tests/acceptance/test_serve.py:140 |
| claim tests/acceptance/test_serve.py:139 the sh is gone | empty `scripts/serve.sh` added | tests/acceptance/test_serve.py:141 |
| tests/acceptance/test_serve.py:140 | as the first claim | tests/acceptance/test_serve.py:140 |
| tests/acceptance/test_serve.py:141 | as the second claim | tests/acceptance/test_serve.py:141 |
| tests/acceptance/test_serve.py:143 | see the claims below | 149, 155, 157, 158 |
| claim tests/acceptance/test_serve.py:143 stop kills the whole group | `serve.py` `kill_group`: `os.killpg` -> `os.kill` (leader only, the rejected alternative) | tests/acceptance/test_serve.py:158 |
| claim tests/acceptance/test_serve.py:143 not only the leader | same break | tests/acceptance/test_serve.py:158 |
| tests/acceptance/test_serve.py:149 | `start` returns 1 after printing `running:` | tests/acceptance/test_serve.py:149 |
| tests/acceptance/test_serve.py:155 | `start_new_session=True` removed | tests/acceptance/test_serve.py:155 |
| tests/acceptance/test_serve.py:157 | `stop` returns 1 after printing `stopped:` | tests/acceptance/test_serve.py:157 |
| tests/acceptance/test_serve.py:158 | `os.killpg` -> `os.kill` | tests/acceptance/test_serve.py:158 |
| tests/acceptance/test_serve.py:160 | see the claims below | 163-166 |
| claim tests/acceptance/test_serve.py:160 exits at once fails | exited branch returns 0 | tests/acceptance/test_serve.py:163 |
| claim tests/acceptance/test_serve.py:160 within the wait | `process_alive` ignores `child.poll()` and uses `os.kill(pid, 0)` (an unreaped child looks alive; start waits the full 30 s) | tests/acceptance/test_serve.py:164 |
| tests/acceptance/test_serve.py:163 | exited branch returns 0 | tests/acceptance/test_serve.py:163 |
| tests/acceptance/test_serve.py:164 | `child.poll()` check dropped | tests/acceptance/test_serve.py:164 |
| tests/acceptance/test_serve.py:165 | message `server died` | tests/acceptance/test_serve.py:165 |
| tests/acceptance/test_serve.py:166 | pid file not removed in the exited branch | tests/acceptance/test_serve.py:166 |
| tests/acceptance/test_serve.py:168 | see the claims below | 180 (self.fail), 181, 182 |
| claim tests/acceptance/test_serve.py:168 captured pipes close | `stdout=log_file, stderr=log_file` removed (server inherits the pipes) | tests/acceptance/test_serve.py:180 |
| claim tests/acceptance/test_serve.py:168 server keeps running | `status` prints `stopped` | tests/acceptance/test_serve.py:182 |
| tests/acceptance/test_serve.py:181 | `start` returns 1 after printing `running:` | tests/acceptance/test_serve.py:181 |
| tests/acceptance/test_serve.py:182 | `status` prints `stopped` | tests/acceptance/test_serve.py:182 |

Teardown (criterion 3): in `test_serve_model.py` `teardown`, dropping the `os.killpg(pid, SIGKILL)` makes `ServeModel.test_py_start_http_idle` fail at `test_serve_model.py:86` (`process groups [...] outlived the case`; the leaked group was killed by hand afterwards). `test_py_stop_running` still passes under that break because `stop` has already killed the group. Model transitions also fail under real `serve.py` breaks: `already running:` -> `running already:` fails `test_py_start_http_running` at `modelcheck.py:375` (stdout pattern); pid file left by `stop` fails `test_py_stop_running`. I deleted an assertion that the port is free after `stop` in the group test because no break could fail it independently of line 158.

## Codegen, build, lint
No codegen or build. Lint pieces run individually (the composed command's quoting broke when I extracted it): `py_compile bot/*.py scripts/*.py tests/acceptance/*.py` OK; `test_allow_coverage` and `test_load_budget` OK; `migration-check.py` OK; `bash -n` and shellcheck apply to the remaining `scripts/*.sh`, which I did not touch. The full acceptance suite was not run (acceptance-test's).

## Invariant check
Rules agree: all four prompt files now show the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/serve.py"` form. Plugin paths portable: `${CLAUDE_PLUGIN_ROOT}` kept. No migration or state format change; the serve state dir and `<port>.pid`/`.log` names are unchanged. No `gh pr` step.

## Quirks (Scope 6)
- `serve.sh` lets `mkdir -p` print its own `mkdir: cannot create directory ...` stderr line before `cannot create state dir`. The model records it, `serve.py` prints the same line, and a BACKLOG.md item was appended. No other quirk found.

## Unverified assumptions
None added.

## Defects fixed in code this ticket adds
- The timeout path's `stop` polls the child it started (`child.poll()`) instead of `kill -0`, so an unreaped leader is not waited on for 10 s. Covered by `start-never-*` model transitions.

## Out-of-scope findings
- `serve` builds `<port>.pid` and `.log` paths from the unvalidated port argument, so a value like `../x` writes outside the state dir. Same as the old `.sh`; kept per the port rule and not modeled.

## Verdict
verdict: needs_review
tip: 86372b83a9447981b9cd82042e29bfb6cb1c1554
