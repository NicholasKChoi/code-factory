# ENG-275 implementer report 5: Port ci-wait.sh to ci-wait.py

- Ticket: ENG-275. Branch: `eng-275-port-ci-wait` (new, base `origin/main` f04bd5d). Tip: `347c08fad093798f32aebdd300c9fd35033e86c8`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-275-port-ci-wait`
- Commits (in the design's order): model on the live `.sh` (d44d115), the port with callers and the `.sh` deleted (6aa0c00), then three test tidy commits (4b1b4b6, be6b7e0, 347c08f).

## Files touched

- `tests/acceptance/models/ci-wait.json` (new): `loop` model, 25 states, 9 inputs, `origin.commit` f04bd5d (the base tip), exits 0, 1, 2, 5, 8, 124.
- `tests/acceptance/test_ci_wait_model.py` (new): `CiWaitModel` (`ModelCase`) plus `ModelOriginTest` (live `.sh` gone). States are the `requiredChecks` setting plus the fake gh's scenario file; builders write both and predicates read them back.
- `scripts/ci-wait.py` (new): the port. Docstring is the old header with `ci-wait.sh` changed to `ci-wait.py`; it still says `required-checks.py`.
- `scripts/ci-wait.sh`: deleted.
- `scripts/checks-evidence.sh`: call line now `python3 "$scripts/ci-wait.py"`; header and `(ci-wait.py exited N)` text name the `.py`; the `sed` now matches `ci-wait\.(sh|py): bound` (with `-E`).
- `scripts/merge.sh`, `scripts/run-pass.py`: header, docstring, `CI_WAIT_CONFIG` comment, and handoff item text name `ci-wait.py`.
- `tests/acceptance/test_ci_wait.py`: runs `scripts/ci-wait.py`; the fake gh gained a `hang` mode that records its pid; `RequiredChecksCallTest` now covers both a `.py` and a `.sh` stub of `required-checks` and the no-`required-checks` case; new `HangingGhTest`.
- `tests/acceptance/test_checks_evidence.py`: the scripts-copy now copies `ci-wait.py` and `plugin.py`; new `StubbedCiWaitTest`.
- `tests/acceptance/test_babysit.py`, `test_automerge.py`, `test_required_checks_end_to_end.py`, `test_plugin_callers.py`, `test_run_pass.py`: name text and stubs moved to `ci-wait.py` (listed below).

Re-grep of `agents/ commands/ pipelines/ references/ docs README templates bot hooks migrations` for `ci-wait` found nothing to edit. The only parser of a line naming `ci-wait` is the `checks-evidence.sh` `sed`.

## Pre-existing tests edited

- `test_babysit.py:StartTest.test_background_wait_outside_a_drive_pass`: the regex expects `python3 .../ci-wait.py` (ticket item 3, `babysit.py` row).
- `test_babysit.py:WaitedTest.test_green_logs_and_moves_up_when_merging_is_off`: `wait background bash` becomes `wait background python3`. The ticket did not name it; it is the same printed command, so the respec-1 rule (text printed by a changed script) applies.
- `test_automerge.py`: the `ci-wait.sh exited N` strings become `ci-wait.py exited N` (4 sites; the respec-1 rule).
- `test_required_checks_end_to_end.py`: docstring and the `(ci-wait.py exited 1)` expected line.
- `test_plugin_callers.py`: the `run-pass.py` `ci-wait` row expects `unreadable (ci-wait.py)`. `PrintedTest.plugin_with` also changed: it now leaves each callee as an empty file of the form under test and removes the other form. Before, it removed `<callee>.sh`, which no longer exists for `ci-wait`, so both `babysit.py`/`ci-wait` rows broke. The ticket said this row needs no change; a break showed otherwise.
- `test_run_pass.py:BatchGateTest.test_ci_wait_gets_the_factory_and_its_config_exit_is_an_error_item`: `fake_plugin("ci-wait.sh", bash)` becomes `fake_plugin("ci-wait.py", python)`. The ticket expected the `.sh` fallback to keep it working; `script_cmd` prefers the real `.py`, so the stub was bypassed and the test failed. The stub logs the same args and exits the same codes.
- `test_checks_evidence.py:RequiredChecksCallTest`: the copy takes `ci-wait.py` and `plugin.py`; the comment names `ci-wait.py`.
- `test_ci_wait.py`: every test runs the `.py`, assertions unchanged except the name. `RequiredChecksCallTest` was rewritten to cover the `.py` and `.sh` stub (criterion 3).

## Tests run

- `python3 scripts/test-parallel.py` at the port commit: 119/119 modules passed. After it I changed only `test_ci_wait.py`; that file alone then ran 13 tests, OK.
- `test_ci_wait_model`: 50 tests on the live `.sh` before the port (all passed except `ModelOriginTest`, which fails by design while the `.sh` exists). After the port the `sh` impl runs the archive at `origin.commit` and `py` the live file; all pass in the full run.
- Lint pieces run by hand (`bash -n`, `py_compile`, `shellcheck -S warning`, `test_allow_coverage`, `test_load_budget`): clean. `migration-check.sh` printed nothing.
- No acceptance spec files were added beyond the model and ci-wait tests above; `commands.acceptance` is the repo's own unittest suite, which the full run covered.
- Invariants the tests encode: names come only from a `required-checks` subprocess found through the resolver (`.py` or `.sh`, none gives exit 5 with no gh call); the bound exits 124 near the bound and no gh child survives; every bucket and match rule; usage exits 2.

## Doc claims

- `scripts/ci-wait.py` docstring: the old header with only the script name changed (diff it against `git show origin/main:scripts/ci-wait.sh`, header lines 2-26, minus the `set` lines).
- `checks-evidence.sh` header lines: "ci-wait.py polls every 30 seconds" (call line passes `30`), "ci-wait.py's output goes to stderr" (`2>"$errs" >&2`).
- `test_plugin_callers.py` `plugin_with` docstring: "each callee is left as an empty file of the given form (.py or .sh), and its file of the other form is removed" (matches the loop).

## Pinned outputs

None pinned from a real engine. The fake gh's outputs are the inputs.

## Mutation checks

`mutation-items.sh` line at the final tip: `at 347c08fad093798f32aebdd300c9fd35033e86c8 fe08eeeecf20cf4c`.

All breaks ran in the `mutate-ENG-275` scratch (a checkout of the branch; no provisioning needed: no dependencies, `codegen` is empty). `tree-record.py` on the task checkout before the scratch was created: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; after the scratch was removed: identical output. The breaks ran against earlier scratch tips for some rows (be6b7e0 and 4b1b4b6 differ from the final tip only in test lines the rows name; the rows for lines 189-196 were re-run at 347c08f).

Rejected alternatives written as working implementations: `.py`-only resolution of `required-checks` and `.sh`-only resolution (criterion 3's choice), a `sed` accepting only one script name, substring instead of whole-name matching.

| item | break (file:line, change) | alternative | failing line |
|------|----------------|-------------|--------------|
| tests/acceptance/test_babysit.py:99 | `plugin.py` printed word forced to `bash` | | tests/acceptance/test_babysit.py:99 |
| tests/acceptance/test_babysit.py:126 | same break | | tests/acceptance/test_babysit.py:126 |
| tests/acceptance/test_checks_evidence.py:314 | `checks-evidence.sh` call back to `bash "$scripts/ci-wait.sh"` | | tests/acceptance/test_checks_evidence.py:320 |
| claim tests/acceptance/test_checks_evidence.py:314 the py runs | `checks-evidence.sh` call back to `bash "$scripts/ci-wait.sh"` (missing in the copy) | old call | tests/acceptance/test_checks_evidence.py:320 |
| claim tests/acceptance/test_checks_evidence.py:314 both names of the bound line name the absent checks | `sed` accepts only `ci-wait.py:` (then only `ci-wait.sh:`) | single-name parser | tests/acceptance/test_checks_evidence.py:321 |
| tests/acceptance/test_checks_evidence.py:316 | `sed` accepts only `.py` (fails the `.sh` row); only `.sh` (fails the `.py` row) | | tests/acceptance/test_checks_evidence.py:321 |
| tests/acceptance/test_checks_evidence.py:320 | `exit "$code"` becomes `exit 1` | | tests/acceptance/test_checks_evidence.py:320 |
| tests/acceptance/test_checks_evidence.py:321 | `sed` accepts only one name | | tests/acceptance/test_checks_evidence.py:321 |
| tests/acceptance/test_checks_evidence.py:323 | `exit "$code"` becomes `exit 1` | | tests/acceptance/test_checks_evidence.py:325 |
| claim tests/acceptance/test_checks_evidence.py:323 failing stub exit code is passed through | `exit "$code"` becomes `exit 1` | | tests/acceptance/test_checks_evidence.py:325 |
| claim tests/acceptance/test_checks_evidence.py:323 named by its py name | text `(ci-wait.py exited` becomes `(ci-wait.sh exited` | | tests/acceptance/test_checks_evidence.py:326 |
| tests/acceptance/test_checks_evidence.py:325 | `exit "$code"` becomes `exit 1` | | tests/acceptance/test_checks_evidence.py:325 |
| tests/acceptance/test_checks_evidence.py:326 | `(ci-wait.sh exited` | | tests/acceptance/test_checks_evidence.py:326 |
| tests/acceptance/test_ci_wait.py:189 | fixed `.py` path in the resolver call | | tests/acceptance/test_ci_wait.py:195 |
| claim tests/acceptance/test_ci_wait.py:189 the names come from required-checks (found through the resolver) | `scripts/ci-wait.py:81` `plugin.script_cmd(...)` replaced by a fixed `.py` path (then a fixed `.sh` path) | fixed-extension lookup | tests/acceptance/test_ci_wait.py:195 |
| claim tests/acceptance/test_ci_wait.py:189 one call | `ci-wait.py` runs `required-checks` twice | | tests/acceptance/test_ci_wait.py:197 |
| claim tests/acceptance/test_ci_wait.py:189 with the factory dir | factory arg gets a trailing `/` | | tests/acceptance/test_ci_wait.py:197 |
| tests/acceptance/test_ci_wait.py:191 | fixed `.py` path fails the `.sh` row; fixed `.sh` path fails the `.py` row | | tests/acceptance/test_ci_wait.py:195 |
| tests/acceptance/test_ci_wait.py:196 | an extra name `zz` appended to the list | | tests/acceptance/test_ci_wait.py:196 |
| tests/acceptance/test_ci_wait.py:199 | non-zero exit ignored | | tests/acceptance/test_ci_wait.py:205 |
| claim tests/acceptance/test_ci_wait.py:199 exits 5 | non-zero `required-checks` exit ignored | | tests/acceptance/test_ci_wait.py:205 |
| claim tests/acceptance/test_ci_wait.py:199 before any gh call | `main` runs the watch before `required_names` | | tests/acceptance/test_ci_wait.py:207 |
| tests/acceptance/test_ci_wait.py:201 | `.py`-only lookup fails the `.sh` row at the stub-call check | | tests/acceptance/test_ci_wait.py:206 |
| tests/acceptance/test_ci_wait.py:205 | non-zero exit ignored | | tests/acceptance/test_ci_wait.py:205 |
| tests/acceptance/test_ci_wait.py:207 | watch run before `required_names` | | tests/acceptance/test_ci_wait.py:207 |
| tests/acceptance/test_ci_wait.py:209 | `except OSError` returns `[]` | | tests/acceptance/test_ci_wait.py:213 |
| claim tests/acceptance/test_ci_wait.py:209 exits 5 | `except OSError` returns `[]` instead of exiting 5 | | tests/acceptance/test_ci_wait.py:213 |
| claim tests/acceptance/test_ci_wait.py:209 before any gh call | watch run before `required_names` | | tests/acceptance/test_ci_wait.py:214 |
| tests/acceptance/test_ci_wait.py:218 | `proc.wait(timeout=left * 3)` | | tests/acceptance/test_ci_wait.py:229 |
| claim tests/acceptance/test_ci_wait.py:218 bound ends a hung gh | `proc.wait(timeout=left * 3)` | | tests/acceptance/test_ci_wait.py:229 |
| claim tests/acceptance/test_ci_wait.py:218 leaves no child | gh stdout to devnull and the kill loop emptied | | tests/acceptance/test_ci_wait.py:233 |
| tests/acceptance/test_ci_wait.py:221 | the same kill-loop break, which fails the `watch` row (stdout pipe case) and the `json` row alike | | tests/acceptance/test_ci_wait.py:233 |
| tests/acceptance/test_ci_wait.py:228 | `BOUND_REACHED = 125` | | tests/acceptance/test_ci_wait.py:228 |
| tests/acceptance/test_ci_wait.py:229 | `proc.wait(timeout=left * 3)` | | tests/acceptance/test_ci_wait.py:229 |
| tests/acceptance/test_ci_wait.py:230 | message text `absent or pending` becomes `absent` | | tests/acceptance/test_ci_wait.py:230 |
| tests/acceptance/test_ci_wait.py:233 | no kill, devnull stdout | | tests/acceptance/test_ci_wait.py:233 |
| tests/acceptance/test_ci_wait.py:236 | `BOUND_REACHED = 125` | | tests/acceptance/test_ci_wait.py:240 |
| claim tests/acceptance/test_ci_wait.py:236 exit 124 | `BOUND_REACHED = 125` | | tests/acceptance/test_ci_wait.py:240 |
| claim tests/acceptance/test_ci_wait.py:236 says `checks still pending` | `if self.names:` becomes `if True:` | | tests/acceptance/test_ci_wait.py:241 |
| tests/acceptance/test_ci_wait.py:240 | `BOUND_REACHED = 125` | | tests/acceptance/test_ci_wait.py:240 |
| tests/acceptance/test_ci_wait.py:241 | `if self.names:` becomes `if True:` | | tests/acceptance/test_ci_wait.py:241 |
| tests/acceptance/test_ci_wait.py:292 | `USAGE` names `ci-wait.sh` | | tests/acceptance/test_ci_wait.py:292 |
| tests/acceptance/test_ci_wait_model.py:128 | empty `scripts/ci-wait.sh` created in the scratch | | tests/acceptance/test_ci_wait_model.py:129 |
| claim tests/acceptance/test_ci_wait_model.py:128 the live `.sh` is gone | an empty `scripts/ci-wait.sh` created in the scratch | | tests/acceptance/test_ci_wait_model.py:129 |
| tests/acceptance/test_ci_wait_model.py:129 | same | | tests/acceptance/test_ci_wait_model.py:129 |

Model transitions (generated tests, not in the items list) were spot-checked with these breaks on the `py` impl; each failed on its own transition check: `skipping` dropped from the fail set (`test_py_ci_skipped`, exit 124 != 1); bucket list in order of occurrence instead of sorted (`test_py_ci_duplicates_failing`, stderr line); watch code replaced with 1 (`test_py_idle_watch_errors`, exit 1 != 8); substring instead of whole-name match (`test_py_ci_absent`, exit 0 != 124); no-checks branch off in the poll (`test_py_req_no_checks_at_all`); repeated `--factory` accepted (`test_py_usage_repeated_factory`, exit 0 != 2, run with `fixture.TIMEOUT` lowered to 4 in the scratch only, reset afterwards); a non-zero `--json` exit honored (`test_py_ci_pending`, exit 9 != 124).

## Codegen, build, lint

- Codegen and build: not set. Lint: the `commands.lint` pieces above ran clean (shellcheck present).
- Unit (`commands.unit`, `bot/tests`): not run; no `bot/` change.

## Invariant check

- Merging stays gated: `ci-wait.py` runs only `gh pr checks`; no PR create, ready, or merge call.
- Rules agree across agents: no prompt names `ci-wait`; the allow table already emits both forms.
- Script names in other scripts' output: the `.py` name is printed and the only parser (`checks-evidence.sh`) accepts both.

## Unverified assumptions added

None beyond the ticket's field. The `ci-wait.py` bound kills gh's process group with SIGTERM, then SIGKILL after 5 s; the fake gh dies on SIGTERM, as the ticket assumes.

## Behavior notes (quirks kept)

- Bash `$SECONDS` is emulated as `int(monotonic elapsed)` since script start.
- A gh that cannot be started returns 127 with a one-line `ci-wait.py: gh: <error>` on stderr; `required-checks` not runnable prints `ci-wait.py: cannot run required-checks: <name>` and exits 5. Both are new lines for cases the `.sh` reported through bash and python3 messages.
- A gh killed by a signal returns `128 + signal`, as bash does.

## Defects fixed in code this ticket adds or changes

- `HangingGhTest` first stub: an assertion that exactly one gh pid was recorded could not fail under any break; deleted (4b1b4b6). A weak `assertIn` on the bound line in the required-checks call test passed with an extra name appended; it now compares the whole stderr (347c08f). The copied scripts dir is a fresh temp dir per subtest so a failing row no longer breaks the next.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 347c08fad093798f32aebdd300c9fd35033e86c8
