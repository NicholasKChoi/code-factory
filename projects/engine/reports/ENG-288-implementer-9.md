# ENG-288 implementer report 9 (Rework 1)

- Ticket ENG-288, branch `eng-288-port-serve`, tip `a14b5aa23765006b7a2a3c40d22c876e7bc4f44b`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-288-port-serve`. One new commit on top of `86372b8` (base `origin/main` 912c806). The checkout had no `origin/eng-288-port-serve` ref, so the own-commit check was skipped; `checkout.sh task` reused it at 86372b8.
- All three Rework 1 Required-fixes boxes are ticked in the ticket.

## Files touched
- `scripts/serve.py`: `print_log_tail` reads lines with binary `f.readlines()` (splits on `b"\n"` only), keeps `[-20:]`.
- `tests/acceptance/test_serve.py`: new `test_log_tail_counts_only_newlines_as_line_breaks` (the review's command, timeout 30; exit 1, `line 12\n` in stderr, `line 11\n` not).
- `tests/acceptance/test_serve_model.py`: `is_idle` also requires the group whose pid is in `leader`, when that file exists, to be gone (`wait_for(lambda: not group_alive(leader))`). The cheap pid-file and port checks run first so other states' predicates do not wait 10 s (modelcheck evaluates every `is_*` after each input).

## Tests run
- `test_serve*.py` (test_serve + test_serve_model): 62 OK (was 61; one new case).
- `commands.lint` run in full through `run.sh`: exit 0 (includes `test_allow_coverage` 20 OK, `test_load_budget` OK, `migration-check.py`).
- `commands.unit` (`bot/tests`): 163 OK, 66 skipped (discord.py absent, a named Tooling gap).
- Invariants encoded: the log tail matches `tail -20` (newline-only line breaks); a timed-out start leaves no live process group.

## Pre-existing tests edited
- `tests/acceptance/test_serve_model.py:is_idle` (added by this ticket, not pre-existing at the base): changed per Rework 1 item 2.
- No pre-existing test at the base edited in this pass.

## Doc claims
None added or changed.

## Mutation checks
`at a14b5aa23765006b7a2a3c40d22c876e7bc4f44b 6e381a449da01614`. Ran in scratch `mutate-288` (`checkout.sh scratch ... mutate-288 eng-288-port-serve eng-288-port-serve`; the task checkout was clean, so nothing to copy in; provisioning: none, stdlib only). `tree-record.py` of the task checkout before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times; they match. Each break was reset with `git checkout -- <file>` and `git diff --exit-code`.

The breaks for rows at test_allow_coverage.py:195-224 and test_serve.py:139-166 ran in implementer-7 at 86372b8. This pass did not change the line or text of those items (same lines and text in this run's listing). This pass re-ran the rows for the new test (168-174), the shifted captured-pipes test (176-190), and the new 218 claim.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_allow_coverage.py:195 | `allow.py` serve ` start *` row renamed | tests/acceptance/test_allow_coverage.py:195 |
| tests/acceptance/test_allow_coverage.py:218 | `scripts/allow.py:68` `("serve", " start *")` -> `("serve", " begin *")` | tests/acceptance/test_allow_coverage.py:222 |
| claim tests/acceptance/test_allow_coverage.py:218 pinned shapes hold | `scripts/allow.py:68` `("serve", " start *")` -> `("serve", " begin *")` (re-run at a14b5aa) | tests/acceptance/test_allow_coverage.py:222 |
| tests/acceptance/test_allow_coverage.py:220 | `allow.py` serve ` stop *` / ` status *` rows renamed | tests/acceptance/test_allow_coverage.py:220 |
| tests/acceptance/test_allow_coverage.py:222 | `allow.py` serve ` start *` row renamed | tests/acceptance/test_allow_coverage.py:222 |
| tests/acceptance/test_allow_coverage.py:224 | empty `scripts/serve.sh` added (allow emits the bash rule) | tests/acceptance/test_allow_coverage.py:224 |
| tests/acceptance/test_serve.py:139 | `plugin.py` skips the `.py` for serve, `serve.sh` present | tests/acceptance/test_serve.py:140 |
| claim tests/acceptance/test_serve.py:139 resolves to the py | `plugin.py` skips the `.py` for serve, `serve.sh` present | tests/acceptance/test_serve.py:140 |
| claim tests/acceptance/test_serve.py:139 the sh is gone | empty `scripts/serve.sh` added | tests/acceptance/test_serve.py:141 |
| tests/acceptance/test_serve.py:140 | `plugin.py` skips the `.py` for serve, `serve.sh` present | tests/acceptance/test_serve.py:140 |
| tests/acceptance/test_serve.py:141 | empty `scripts/serve.sh` added | tests/acceptance/test_serve.py:141 |
| tests/acceptance/test_serve.py:143 | `serve.py` `kill_group`: `os.killpg` -> `os.kill` | tests/acceptance/test_serve.py:158 |
| claim tests/acceptance/test_serve.py:143 stop kills the whole group | `kill_group`: `os.killpg` -> `os.kill` (leader only, the rejected alternative) | tests/acceptance/test_serve.py:158 |
| claim tests/acceptance/test_serve.py:143 not only the leader | `kill_group`: `os.killpg` -> `os.kill` (leader only, the rejected alternative) | tests/acceptance/test_serve.py:158 |
| tests/acceptance/test_serve.py:149 | `start` returns 1 after printing `running:` | tests/acceptance/test_serve.py:149 |
| tests/acceptance/test_serve.py:155 | `start_new_session=True` removed | tests/acceptance/test_serve.py:155 |
| tests/acceptance/test_serve.py:157 | `stop` returns 1 after printing `stopped:` | tests/acceptance/test_serve.py:157 |
| tests/acceptance/test_serve.py:158 | `os.killpg` -> `os.kill` | tests/acceptance/test_serve.py:158 |
| tests/acceptance/test_serve.py:160 | exited branch returns 0 | tests/acceptance/test_serve.py:163 |
| claim tests/acceptance/test_serve.py:160 exits at once fails | exited branch returns 0 | tests/acceptance/test_serve.py:163 |
| claim tests/acceptance/test_serve.py:160 within the wait | `process_alive` uses `os.kill(pid, 0)` instead of `child.poll()` (rejected alternative; start waits the full 30 s) | tests/acceptance/test_serve.py:164 |
| tests/acceptance/test_serve.py:163 | exited branch returns 0 | tests/acceptance/test_serve.py:163 |
| tests/acceptance/test_serve.py:164 | `child.poll()` check dropped | tests/acceptance/test_serve.py:164 |
| tests/acceptance/test_serve.py:165 | message `server died` | tests/acceptance/test_serve.py:165 |
| tests/acceptance/test_serve.py:166 | pid file not removed in the exited branch | tests/acceptance/test_serve.py:166 |
| tests/acceptance/test_serve.py:168 | `scripts/serve.py:111` `f.readlines()` -> `f.read().splitlines(keepends=True)` | tests/acceptance/test_serve.py:173 |
| claim tests/acceptance/test_serve.py:168 log tail counts only newlines as line breaks | `scripts/serve.py:111` `f.read().splitlines(keepends=True)` (rejected alternative: `\r` is a break too; the tail held only `step` lines) | tests/acceptance/test_serve.py:173 |
| tests/acceptance/test_serve.py:172 | `scripts/serve.py:153` exited branch `return 1` -> `return 0` | tests/acceptance/test_serve.py:172 |
| tests/acceptance/test_serve.py:173 | `scripts/serve.py:111` `f.read().splitlines(keepends=True)` | tests/acceptance/test_serve.py:173 |
| tests/acceptance/test_serve.py:174 | `scripts/serve.py:112` `lines[-20:]` -> `lines[-21:]` | tests/acceptance/test_serve.py:174 |
| tests/acceptance/test_serve.py:176 | `scripts/serve.py:139` `stdout=log_file, stderr=log_file` removed (server inherits the pipes) | tests/acceptance/test_serve.py:188 |
| claim tests/acceptance/test_serve.py:176 captured pipes close | `scripts/serve.py:139` `stdout=log_file, stderr=log_file` removed | tests/acceptance/test_serve.py:188 |
| claim tests/acceptance/test_serve.py:176 server keeps running | `scripts/serve.py:178` status prints `stopped` when alive | tests/acceptance/test_serve.py:190 |
| tests/acceptance/test_serve.py:189 | `scripts/serve.py:145` `return 0` -> `return 1` after printing `running:` | tests/acceptance/test_serve.py:189 |
| tests/acceptance/test_serve.py:190 | `scripts/serve.py:178` status prints `stopped` when alive | tests/acceptance/test_serve.py:190 |

Model `is_idle` (Rework 1 item 2): break `scripts/serve.py:157` `stop(state, port, child, quiet=True)` -> `os.remove(pid_file)`. Under it, `python3 -m unittest discover -s tests/acceptance -p test_serve_model.py -k start_never` gave 8 run, 2 failures: `ServeModel.test_py_start_never_idle` (state idle) and `ServeModel.test_py_start_never_stale` (state stale), each `is_idle is false after the input; true: []` at `tests/acceptance/modelcheck.py:381` (`_assert_state_after`). At the tip all 8 pass (the review saw 8/8 OK with this break before the fix). The teardown then killed the leaked groups; no `sleep 300` was left afterwards.

Teardown (criterion 3, unchanged since implementer-7): the record's failing line is `tests/acceptance/test_serve_model.py:89` (the `self.fail`), not `:86` as implementer-7 wrote.

## Codegen, build, lint
Codegen and build are not set. `commands.lint` exit 0 (shellcheck present). The full acceptance suite was not run (acceptance-test runs it).

## Invariant check
Rules agree, plugin paths portable, merging gated, state upgrades: no change in this pass. Prompts are untouched, and the state dir and file names are the same.

## Quirks (Scope 6)
None new. The `\r` tail split was a port defect (the `.sh` used `tail -20`), not a `serve.sh` quirk, so it is fixed and not filed.

## Unverified assumptions
None added.

## Defects fixed in code this ticket adds or changes
- `scripts/serve.py` `print_log_tail`: split on `\r` as well as `\n`, so the tail of a log with carriage-return progress lines differed from `tail -20`. Test: `tests/acceptance/test_serve.py:test_log_tail_counts_only_newlines_as_line_breaks`.
- `tests/acceptance/test_serve_model.py` `is_idle`: did not read the process group, so a timeout path that left the server running passed. It now checks the group.

## Out-of-scope findings
None new.

## Verdict
verdict: needs_review
tip: a14b5aa23765006b7a2a3c40d22c876e7bc4f44b
