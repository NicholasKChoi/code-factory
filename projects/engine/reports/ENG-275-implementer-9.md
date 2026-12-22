# ENG-275 implementer report 9: Port ci-wait.sh to ci-wait.py (rework 2)

- Ticket: ENG-275. Branch: `eng-275-port-ci-wait`, base `origin/main` (f04bd5d). Tip: `196bb49fa73c1f2073d4bd3c99bacff43490a79e`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-275-port-ci-wait`. `checkout.sh task` reused it at 2612b76. The checkout has no `origin/eng-275-port-ci-wait` ref, so the own-commit check was skipped (common.md Skips).
- One commit on top of 2612b76: 196bb49 (the fix and the two-signal test).
- The Rework 2 Required-fixes box is ticked in the ticket.

## Fix

1. `scripts/ci-wait.py` `Run.gh`: gh (under `timeout` when bounded) now starts with `proc = subprocess.Popen(cmd, stdout=stdout, stderr=stderr)` inside the existing `try`/`except OSError`. After that block comes `code = proc.wait()`, with no `with` block. Before this, `subprocess.run` caught a KeyboardInterrupt by SIGKILLing `timeout`, which orphaned gh. Now `timeout` keeps running and ends gh at the bound.
2. `tests/acceptance/test_ci_wait.py` `HangingGhTest.test_no_gh_outlives_the_bound_after_the_run_is_killed` is now a table over `signal.SIGTERM` and `signal.SIGINT`, with one `subTest` per signal. Each row:
   - removes the `pids` file first;
   - gets its own Popen, cleanups, and `start`;
   - waits until `pids` is non-empty, which closes review 8's non-blocking `IndexError` window;
   - asserts gh is alive at 0.5 s;
   - sends `os.killpg(proc.pid, sig)`;
   - asserts gh is gone within 4 s of `start`.

## Files touched

- `scripts/ci-wait.py`: `Run.gh` now uses Popen and wait, plus a one-line comment on the rejected `subprocess.run`.
- `tests/acceptance/test_ci_wait.py`: the killed-run test is now the signal table.
- Ticket: the Rework 2 box is ticked.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p 'test_ci_wait*.py'` at the tip (`test_ci_wait` and `test_ci_wait_model`): 121 tests OK.
- `commands.unit` (`bot/tests`): 163 tests OK, 66 skipped. The skips are discord.py tests, a Tooling gap.
- Invariant encoded: under a bound, no gh outlives the bound when the run's group is killed by SIGTERM or by SIGINT.
- I added or edited no acceptance spec file beyond this repo's unittest module `test_ci_wait.py`, which I ran as above.

## Pre-existing tests edited

- `tests/acceptance/test_ci_wait.py:test_no_gh_outlives_the_bound_after_the_run_is_killed`: this test was added on this branch in rework 1. It is now a table over SIGTERM and SIGINT, as the Rework 2 Required fix specifies. The SIGTERM row's assertions are unchanged.

## Doc claims

- `scripts/ci-wait.py` `Run.gh`, the new comment: "Not subprocess.run: on KeyboardInterrupt it SIGKILLs `timeout`, which orphans gh."
  - This is CPython's `subprocess.run`, whose `except:` branch calls `process.kill()`.
  - The break `subprocess-run` below shows gh alive past the bound on the SIGINT row.
- `Run.gh` docstring, unchanged: "gh still ends at the bound when this process is killed first." The SIGTERM and SIGINT rows of `test_ci_wait.py:254` now both pass, so this holds for both signals.

## Pinned outputs

None.

## Mutation checks

Table built from: `at 196bb49fa73c1f2073d4bd3c99bacff43490a79e 9454db746873268a`.

- **Where they ran:** in the `mutate-ENG-275` scratch, a checkout of the branch at 196bb49. The tip was committed, so nothing needed copying. The runner was `/tmp/claude/implementer-ENG-275/mut.py` with `breaks9.py`. Each break was reset with `git checkout -- <file>` and `git diff --exit-code`.
- **Provisioning:** none. The tests use only the stdlib, and `codegen` is empty.
- **tree-record.py on the task checkout:**
  - Before: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
  - After the remove: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
  - The two match.
- **Re-run this pass:** every item whose line or text changed. That is `test_ci_wait.py:254` and its claims, plus `:260`, `:276`, `:280`, `:282`, `:286`, `:287`, and `:338`.
- **Carried rows:** the other items' text and lines are unchanged since report 7. Their rows are carried from report 7, and from report 5 for `test_babysit.py` and `test_checks_evidence.py`.
- **Rejected alternatives**, each written as a working implementation:
  - `subprocess.run`, the 2612b76 code.
  - The Python-held bound with gh in its own session, the 347c08f code.
  - A fixed `.py` or `.sh` path to `required-checks`.
  - A single-name `sed`.
- **A break that survived** (it has no row, because it is an accepted alternative): `no-deadline` on the killed-run test. The timeout is dropped, so gh stays in ci-wait's group and the group kill ends it. This is review 6's other accepted fix.

| item | break (file:line, change) | alternative | failing line |
|------|---------------------------|-------------|--------------|
| tests/acceptance/test_babysit.py:99 | `plugin.py` printed word forced to `bash` | | tests/acceptance/test_babysit.py:99 |
| tests/acceptance/test_babysit.py:126 | same break | | tests/acceptance/test_babysit.py:126 |
| tests/acceptance/test_checks_evidence.py:314 | `checks-evidence.sh` call back to `bash "$scripts/ci-wait.sh"` | | tests/acceptance/test_checks_evidence.py:320 |
| claim tests/acceptance/test_checks_evidence.py:314 the py runs | `checks-evidence.sh` call back to `bash "$scripts/ci-wait.sh"` | old call | tests/acceptance/test_checks_evidence.py:320 |
| claim tests/acceptance/test_checks_evidence.py:314 both names of its bound line name the absent checks | `sed` accepts only `ci-wait.py:` (then only `ci-wait.sh:`) | single-name parser | tests/acceptance/test_checks_evidence.py:321 |
| tests/acceptance/test_checks_evidence.py:316 | `sed` accepts only `.py` (fails the `.sh` row); only `.sh` (fails the `.py` row) | | tests/acceptance/test_checks_evidence.py:321 |
| tests/acceptance/test_checks_evidence.py:320 | `exit "$code"` becomes `exit 1` | | tests/acceptance/test_checks_evidence.py:320 |
| tests/acceptance/test_checks_evidence.py:321 | `sed` accepts only one name | | tests/acceptance/test_checks_evidence.py:321 |
| tests/acceptance/test_checks_evidence.py:323 | `exit "$code"` becomes `exit 1` | | tests/acceptance/test_checks_evidence.py:325 |
| claim tests/acceptance/test_checks_evidence.py:323 a failing stub | `exit "$code"` becomes `exit 1` | | tests/acceptance/test_checks_evidence.py:325 |
| claim tests/acceptance/test_checks_evidence.py:323 is named by its py name | text `(ci-wait.py exited` becomes `(ci-wait.sh exited` | | tests/acceptance/test_checks_evidence.py:326 |
| tests/acceptance/test_checks_evidence.py:325 | `exit "$code"` becomes `exit 1` | | tests/acceptance/test_checks_evidence.py:325 |
| tests/acceptance/test_checks_evidence.py:326 | `(ci-wait.sh exited` | | tests/acceptance/test_checks_evidence.py:326 |
| tests/acceptance/test_ci_wait.py:207 | scripts/ci-wait.py:80 `plugin.script_cmd(...)` becomes a fixed `required-checks.py` path | | tests/acceptance/test_ci_wait.py:213 |
| claim tests/acceptance/test_ci_wait.py:207 the names come from required-checks (through the resolver) | scripts/ci-wait.py:80 fixed `.py` path (fails the sh row); fixed `bash .../required-checks.sh` (fails the py row) | fixed-extension lookup | tests/acceptance/test_ci_wait.py:213 |
| claim tests/acceptance/test_ci_wait.py:207 one call | scripts/ci-wait.py:80 runs `required-checks` once more before the real call | | tests/acceptance/test_ci_wait.py:215 |
| claim tests/acceptance/test_ci_wait.py:207 with the factory dir | scripts/ci-wait.py:80 passes `factory + "/"` | | tests/acceptance/test_ci_wait.py:215 |
| tests/acceptance/test_ci_wait.py:209 | fixed `.py` path fails the `sh` row; fixed `.sh` path fails the `py` row | | tests/acceptance/test_ci_wait.py:213 |
| tests/acceptance/test_ci_wait.py:214 | scripts/ci-wait.py:87 appends an extra name `zz` | | tests/acceptance/test_ci_wait.py:214 |
| tests/acceptance/test_ci_wait.py:217 | scripts/ci-wait.py:84 `if done.returncode != 0:` becomes `if False:` | | tests/acceptance/test_ci_wait.py:223 |
| claim tests/acceptance/test_ci_wait.py:217 exit 5 of required-checks exits 5 | same break | | tests/acceptance/test_ci_wait.py:223 |
| claim tests/acceptance/test_ci_wait.py:217 before any gh call | scripts/ci-wait.py `main` runs the watch before `required_names` | | tests/acceptance/test_ci_wait.py:225 |
| tests/acceptance/test_ci_wait.py:219 | fixed `.py` path fails the `sh` row; fixed `.sh` path fails the `py` row | | tests/acceptance/test_ci_wait.py:224 |
| tests/acceptance/test_ci_wait.py:223 | `if done.returncode != 0:` becomes `if False:` | | tests/acceptance/test_ci_wait.py:223 |
| tests/acceptance/test_ci_wait.py:225 | watch run before `required_names` | | tests/acceptance/test_ci_wait.py:225 |
| tests/acceptance/test_ci_wait.py:227 | scripts/ci-wait.py:81 `except OSError` returns `[]` instead of exiting 5 | | tests/acceptance/test_ci_wait.py:231 |
| claim tests/acceptance/test_ci_wait.py:227 no required-checks script exits 5 | same break | | tests/acceptance/test_ci_wait.py:231 |
| claim tests/acceptance/test_ci_wait.py:227 before any gh call | watch run before `required_names` | | tests/acceptance/test_ci_wait.py:232 |
| tests/acceptance/test_ci_wait.py:236 | scripts/ci-wait.py:118 `str(left)` becomes `str(left * 3)` | | tests/acceptance/test_ci_wait.py:247 |
| claim tests/acceptance/test_ci_wait.py:236 bound ends a hung gh | same break | | tests/acceptance/test_ci_wait.py:247 |
| claim tests/acceptance/test_ci_wait.py:236 leaves no child | scripts/ci-wait.py:118 gh started through `sh -c 'setsid "$@" >/dev/null & wait'` under the timeout | | tests/acceptance/test_ci_wait.py:251 |
| tests/acceptance/test_ci_wait.py:239 | the setsid break only when `"--watch" in args` (fails the watch row only); only when `"--json" in args` (fails the json row only) | | tests/acceptance/test_ci_wait.py:251 |
| tests/acceptance/test_ci_wait.py:246 | scripts/ci-wait.py:106 `sys.exit(BOUND_REACHED)` becomes `sys.exit(125)` | | tests/acceptance/test_ci_wait.py:246 |
| tests/acceptance/test_ci_wait.py:247 | `str(left * 3)` | | tests/acceptance/test_ci_wait.py:247 |
| tests/acceptance/test_ci_wait.py:248 | scripts/ci-wait.py:102 `required checks absent or pending: ` becomes `required checks absent: ` | | tests/acceptance/test_ci_wait.py:248 |
| tests/acceptance/test_ci_wait.py:251 | the setsid break (all phases) | | tests/acceptance/test_ci_wait.py:251 |
| tests/acceptance/test_ci_wait.py:254 | scripts/ci-wait.py:120,125 Popen and `proc.wait()` back to `code = subprocess.run(cmd, ...).returncode` | `subprocess.run` (2612b76); fails the SIGINT row | tests/acceptance/test_ci_wait.py:280 |
| claim tests/acceptance/test_ci_wait.py:254 no gh outlives the bound | scripts/ci-wait.py:118-125 timeout wrap removed; gh started with `start_new_session` and the bound held by `proc.wait(timeout=...)` then `killpg` (fails both rows) | Python-held bound, gh in its own session (347c08f) | tests/acceptance/test_ci_wait.py:280 |
| claim tests/acceptance/test_ci_wait.py:254 after the run is killed | scripts/ci-wait.py:120,125 `subprocess.run` (gh survives only because the run was killed with SIGINT; the bounded-run test passes under it) | `subprocess.run` | tests/acceptance/test_ci_wait.py:280 |
| tests/acceptance/test_ci_wait.py:260 | `subprocess.run` fails only the SIGINT row; scripts/ci-wait.py:125 a SIGTERM handler that does `proc.kill(); sys.exit(143)` before `proc.wait()` fails only the SIGTERM row | | tests/acceptance/test_ci_wait.py:280 |
| tests/acceptance/test_ci_wait.py:276 | scripts/ci-wait.py:118 `str(left)` becomes `"0.3"` (gh ends early; fails both rows) | | tests/acceptance/test_ci_wait.py:276 |
| tests/acceptance/test_ci_wait.py:280 | the `subprocess.run` break | | tests/acceptance/test_ci_wait.py:280 |
| tests/acceptance/test_ci_wait.py:282 | scripts/ci-wait.py:101 `if self.names:` becomes `if True:` | | tests/acceptance/test_ci_wait.py:287 |
| claim tests/acceptance/test_ci_wait.py:282 with no required names says checks still pending | same break | | tests/acceptance/test_ci_wait.py:287 |
| tests/acceptance/test_ci_wait.py:286 | scripts/ci-wait.py:106 `sys.exit(BOUND_REACHED)` becomes `sys.exit(125)` | | tests/acceptance/test_ci_wait.py:286 |
| tests/acceptance/test_ci_wait.py:287 | `if self.names:` becomes `if True:` | | tests/acceptance/test_ci_wait.py:287 |
| tests/acceptance/test_ci_wait.py:338 | scripts/ci-wait.py:43 `USAGE` names `ci-wait.sh` | | tests/acceptance/test_ci_wait.py:338 |
| tests/acceptance/test_ci_wait_model.py:130 | an empty `scripts/ci-wait.sh` created in the scratch | | tests/acceptance/test_ci_wait_model.py:131 |
| claim tests/acceptance/test_ci_wait_model.py:130 the live ci-wait.sh is gone | same | | tests/acceptance/test_ci_wait_model.py:131 |
| tests/acceptance/test_ci_wait_model.py:131 | same | | tests/acceptance/test_ci_wait_model.py:131 |

## Codegen, build, lint

- Codegen and build: not set.
- `commands.lint` passed in full at the tip through `run.sh`:
  - `bash -n` on every script and migration;
  - `py_compile`;
  - `shellcheck -S warning`, which is installed;
  - `test_allow_coverage`: 20 OK;
  - `test_load_budget`: 8 OK;
  - `migration-check.sh`: rc 0.
- `git diff --stat 2612b76`: only `scripts/ci-wait.py` and `tests/acceptance/test_ci_wait.py` changed, so no stray tool edits.

## Invariant check

- Merging stays gated: upheld. `ci-wait.py` still runs only `gh pr checks` (under `timeout` when bounded) and `required-checks`.

## Unverified assumptions added

None.

## Behavior notes

- After a SIGINT, the port exits at once with -2, while `timeout` still ends gh at the bound. The base exits 124 at the bound, because bash defers the signal. Review 8 notes this difference and does not ask for it to change.

## Defects fixed in code this ticket adds or changes

- `scripts/ci-wait.py` `Run.gh`: a SIGINT to the run SIGKILLed `timeout` and orphaned gh. This is now covered by the SIGINT row of `test_no_gh_outlives_the_bound_after_the_run_is_killed`.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 196bb49fa73c1f2073d4bd3c99bacff43490a79e
