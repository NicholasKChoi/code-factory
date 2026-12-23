# ENG-287 implementer report 7 (Rework 1)

- Ticket ENG-287, branch `eng-287-port-run-command`, tip `f9cafbd7256edd628577ba4369123c9ed0680f72` (one commit on top of the bounced tip 9351d8b)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-287-port-run-command` (base `origin/main`)
- `checkout.sh task` reused the checkout at 9351d8b. The branch has no `origin/<branch>` ref, so the pre-call record and own-commit check were skipped (common.md Skips).
- All three Rework 1 Required-fixes boxes are ticked in the ticket. Nothing else changed.

## Files touched

- `scripts/run-command.py`: `import signal`. Before the `execvp` calls (lines 56-57) it resets SIGPIPE and SIGXFSZ to `SIG_DFL`, with a one-line comment. `WITH_SETUP` now starts with `set -o pipefail; ` (line 23).
- `tests/acceptance/models/run.json`: new state `pipe-fails` (setup `"echo noise; false | true"`) and new input `sigpipe`. 11 new transitions: `sigpipe-{no-setup,exports,comment,no-repo-md}` expect exit 0, stdout `^141$` and empty stderr. `failing-sigpipe` and the six `pipe-fails-*` rows expect exit 2, no stdout, and stderr `^{script}: shellSetup failed: echo noise; false \| true$`. Totals: 6 states, 10 inputs, 40 transitions.
- `tests/acceptance/test_run_model.py`: adds the `pipe-fails` setup plus `state_pipe_fails`, `is_pipe_fails` and `input_sigpipe` (`yes | head -1 >/dev/null; echo "${PIPESTATUS[0]}"`).
- `tests/acceptance/test_run_command.py` (`test_the_command_is_the_same_process_after_a_shell_setup_ran`): asserts `'shellSetup: ""'` is in the template text and that `CF_PROBE` is not in the scratch env. It then runs `echo $$ $CF_PROBE` and asserts `out.split() == [str(proc.pid), "1"]`.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p 'test_run_*.py'`: 215 tests, OK. This includes both impls of the model. The `sh` impl runs the archived `run.sh` at `origin.commit` and passes the new `sigpipe` and `pipe-fails` rows. The `py` impl passes them too.
- `python3 scripts/test-parallel.py test_serve test_fixture test_checkout test_allow test_task_clones_migration`: 5/5 modules passed.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 tests OK, 66 skipped. The skips are the discord.py tests, which REPO.md says are skipped locally without discord.py and run in CI. No bot file is touched.
- Invariants encoded by the new rows: the command inherits the default SIGPIPE disposition. A setup whose pipeline fails in an early stage counts as failed: exit 2, the message, and the command does not run. The same-pid test now also proves the setup ran.
- Pre-existing tests edited: none in this pass. `test_run_command.py` and `test_run_model.py` are this ticket's own files.
- Acceptance specs: `test_run_model.py` and `test_run_command.py` were run alone as above. `commands.acceptanceSetup` is empty.
- Pinned outputs: none.

## Doc claims

- `scripts/run-command.py` comment `# Python starts with these ignored, and exec would pass the ignore on to the command.` This is true of CPython, which sets SIGPIPE and SIGXFSZ to SIG_IGN at startup, and of exec, which keeps ignored dispositions. The break `no-sigpipe-reset` below shows it: the command's `yes` reports status 1 instead of 141.

## Mutation checks

`at f9cafbd7256edd628577ba4369123c9ed0680f72 1cebdaffd15b9d2c`

The checks ran in the `mutate-ENG-287` scratch (`checkout.sh scratch ... mutate-ENG-287 eng-287-port-run-command eng-287-port-run-command`, created at f9cafbd). No provisioning was needed: the code is stdlib-only Python with no install and no codegen. Everything was committed, so nothing was copied in. `tree-record.py` of the task checkout gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing both before and after, so the two match. Each break was applied by `/tmp/implementer-ENG-287/mutate.py`, which then ran the test and reset with `git checkout -- <file>` and `git diff --exit-code`. The scratch was removed afterwards.

Some rows are carried from report 5. Their item lines and text are unchanged, and the break and failing line are the same: test_allow.py:118, test_checkout.py:333, test_fixture.py:114 and test_task_clones_migration.py:736. Every other row was re-run at f9cafbd.

| Item | Break | Failing assertion |
|------|-------|-------------------|
| tests/acceptance/test_allow.py:118 | `scripts/allow.py` `script_rules` emits the `bash` rule unconditionally, so a `run.sh` rule appears (carried) | test_allow.py:118 |
| tests/acceptance/test_checkout.py:333 | `run-command.py:54` `setup = ""` (carried) | test_checkout.py:333 |
| tests/acceptance/test_fixture.py:114 | `run-command.py` runs the command as a child and exits 0 (carried) | test_fixture.py:114 |
| tests/acceptance/test_run_command.py:20 | `run-command.py:60` final `execvp` becomes `sys.exit(subprocess.run(["bash","-c",command]).returncode)` | test_run_command.py:24 (`3700802 != 3700530`) |
| claim tests/acceptance/test_run_command.py:20, the command keeps the parent of the script it replaced | same child-instead-of-exec break, the rejected alternative (subprocess child, not exec) | test_run_command.py:24 |
| tests/acceptance/test_run_command.py:24 | same break | test_run_command.py:24 |
| tests/acceptance/test_run_command.py:26 | see the claim rows | test_run_command.py:36 |
| claim tests/acceptance/test_run_command.py:26, the command is the same process | `run-command.py:23` `exec bash -c "$cmd"` becomes `bash -c "$cmd"; exit $?` (child instead of exec) | test_run_command.py:36 (`['3701694', '1'] != ['3701526', '1']`) |
| claim tests/acceptance/test_run_command.py:26, after a shell setup ran | `run-command.py:54` `setup = ""` (setup ignored) | test_run_command.py:36 (`['3702196'] != ['3702196', '1']`) |
| tests/acceptance/test_run_command.py:29 | `templates/REPO.md:20` `shellSetup: ""` becomes `shellSetup: "true"` | test_run_command.py:29 (`'shellSetup: ""' not found`) |
| tests/acceptance/test_run_command.py:30 | `tests/acceptance/fixture.py:65` scratch env gains `"CF_PROBE": "1"` | test_run_command.py:30 (`'CF_PROBE' unexpectedly found`) |
| tests/acceptance/test_run_command.py:36 | `run-command.py:54` `setup = ""` | test_run_command.py:36 |
| tests/acceptance/test_run_command.py:38 | see the claim row | test_run_command.py:46 |
| claim tests/acceptance/test_run_command.py:38, a locate failure is the exit code of the script | `run-command.py:51` returns 1 instead of `done.returncode` | test_run_command.py:46 (`1 != 128`) |
| tests/acceptance/test_run_command.py:44 | `scripts/locate.py:30` `if done.returncode:` becomes `if False:`, so the located call succeeds | test_run_command.py:44 (`0 not greater than 0`) |
| tests/acceptance/test_run_command.py:46 | `run-command.py:51` returns 1 | test_run_command.py:46 |
| tests/acceptance/test_run_command.py:47 | `run-command.py:50` prints `x` before returning on a locate failure | test_run_command.py:47 (`'x\n' != ''`) |
| tests/acceptance/test_run_command.py:51 | `scripts/plugin.py:32` `RENAMES = {"run": "run"}` | test_run_command.py:52 (`FileNotFoundError: run`) |
| claim tests/acceptance/test_run_command.py:51, run resolves to run-command.py | same break | test_run_command.py:52 |
| tests/acceptance/test_run_command.py:52 | same break | test_run_command.py:52 |
| tests/acceptance/test_run_model.py:87 | see the claim rows | test_run_model.py:88 |
| claim tests/acceptance/test_run_model.py:87, the live sh is gone | `touch scripts/run.sh` | test_run_model.py:88 (`True is not false`) |
| claim tests/acceptance/test_run_model.py:87, the py exists | `mv scripts/run-command.py scripts/x.py` | test_run_model.py:89 (`False is not true`) |
| tests/acceptance/test_run_model.py:88 | `touch scripts/run.sh` | test_run_model.py:88 |
| tests/acceptance/test_run_model.py:89 | `mv scripts/run-command.py scripts/x.py` | test_run_model.py:89 |
| tests/acceptance/test_task_clones_migration.py:736 | `scripts/allow.py` `WITH_RUN` drops `("run", " *")` (carried) | test_task_clones_migration.py:736 |

Model breaks for this rework. `run.json` has no item lines, and each break below fails in `modelcheck.py:_run_transition`:

| Break | Failing transitions |
|-------|---------------------|
| `run-command.py:56` SIGPIPE reset removed | 4 `py` `sigpipe-*` rows in the non-failing states, at modelcheck.py:375 (`stdout: line 1 '1' does not match '^141$'`) |
| `run-command.py:23` `set -o pipefail; ` removed | all 6 `py` `pipe-fails-*` rows, at modelcheck.py:371 (`0 != 2`, and `3 != 2` for exit-three) |

## Build, lint, codegen

- No codegen or build is set.
- `commands.lint` passed in the task checkout: `bash -n`, `py_compile`, `shellcheck -S warning`, `test_allow_coverage` (20 OK), `test_load_budget` (8 OK) and `migration-check.py`.
- `git status` is clean after the commit.

## Invariant check

- Migrations, `bot/run.py`, prompts and the allow table are untouched in this pass.
- Plugin paths are unchanged.

## Unverified assumptions

- None added. The signal reset is exercised for real by the `sigpipe` rows, and nothing in that check is faked.

## Defects fixed

- `scripts/run-command.py`: the command inherited an ignored SIGPIPE, so `PIPESTATUS` showed 1 and an EPIPE message instead of 141. Covered by the `sigpipe-*` model rows.
- `scripts/run-command.py`: the setup was evaluated without pipefail, so `false | true` passed. Covered by the `pipe-fails-*` model rows.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: f9cafbd7256edd628577ba4369123c9ed0680f72
