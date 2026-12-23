# ENG-288 review 10

Branch `eng-288-port-serve`, tip `a14b5aa23765006b7a2a3c40d22c876e7bc4f44b`, base `origin/main` 912c806 (the model's `origin.commit`). Full review after Rework 1 (review 8 bounced 86372b8 on correctness). Scratch `review-eng-288-port-serve`. Diff read: `git diff origin/main...HEAD` (10 files), with the rework delta `86372b8..HEAD` read line by line.

## Blocking findings

None.

## Rework 1 Required fixes

1. `scripts/serve.py:111` now reads the log with binary `f.readlines()`, which splits on `b"\n"` only, and keeps `[-20:]`. The test asked for is at `tests/acceptance/test_serve.py:168-174`: the review's command, timeout 30, exit 1, `line 12\n` in stderr and `line 11\n` not in it. Landed.
2. `tests/acceptance/test_serve_model.py:129-133`: `is_idle` now also requires that the group named in `leader` is gone (`wait_for(lambda: not group_alive(leader))`). The cheap pid-file and port checks run first. The break and the failing `test_py_start_never_idle` and `test_py_start_never_stale` (at `modelcheck.py:381`) are recorded in implementer-9. Landed.
3. The claim row `claim tests/acceptance/test_allow_coverage.py:218 pinned shapes hold` is in implementer-9. Its break (`allow.py:68` ` start *` -> ` begin *`) fails line 222, which asserts the `--with-run` serve.py shape, so the row checks the claim. Landed.

## Acceptance criteria

1. `load_model` accepts the model, the test passes on both impls, and a diverging `serve.py` fails: **pass**. The gap from review 8 is closed: `start-never-*` now reads the process group, and the recorded break fails both transitions. Per the Processes rule, review did not run the model test. Evidence: implementer-9's run (62 OK) and its mutation record.
2. Every listed case has a transition, and exits 0, 1 and 2 are each produced: **pass**. "Never listens within the timeout (exit 1, server stopped)" now ends in an `is_idle` that checks the group.
3. Teardown test: **pass** (unchanged). The record's failing line is corrected to `test_serve_model.py:89`.
4. Child process gone after `stop`: **pass** (`test_serve.py:143-158`, `os.kill` leader-only break fails line 158).
5. Fast exit within the wait: **pass** (`test_serve.py:160-166`, `os.kill(pid, 0)` alternative fails line 164).
6. Captured pipes: **pass** (`test_serve.py:176-190`; break re-run at the new lines in implementer-9).
7. Existing `test_serve.py` cases pass against `serve.py` with their assertions unchanged: **pass**. Only the interpreter and path changed in `serve()`. The run is implementer-9's.
8. `script_cmd("serve")` resolves to `serve.py` and no `serve.sh` exists: **pass** (`test_serve.py:139-141`).
9. `test_allow_coverage.py` passes on `serve.py`: **pass**. Review ran it as part of `commands.lint`: 20 OK.
10. No `serve.sh` call target under agents/commands/pipelines/references/docs/scripts: **pass**. A grep of the tip finds only the test absence assertions, the frozen migration test rows and the model's `origin.path`, all under `tests/`.
11. The docstring matches the base header apart from `.sh` -> `.py`: **pass**. Compared line by line with `git show origin/main:scripts/serve.sh`.
12. `commands.lint`, `test_load_budget.py`, `test_allow_coverage.py`: **pass**. Review ran the full lint command through `run.sh` in the scratch: exit 0, shellcheck present, allow_coverage 20 OK, load_budget 8 OK, migration-check OK.
13. (rework 1) The log tail is the last 20 newline-terminated lines, as `tail -20` prints them, also with `\r`: **pass**.
    - Both failure paths call the same `print_log_tail` (`serve.py:148`, `:156`).
    - `test_serve.py:168` fails under the `splitlines` alternative at line 173.
    - Review's probe compared `print_log_tail` byte for byte with `tail -20` on 7 logs and found 0 mismatches. The logs were: empty, no trailing newline, CRLF, 30 blank lines, a partial last line with `\r`, and the review-8 command's output.
14. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: holds. All four prompt sites name the same `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/serve.py"` form: `agents/review.md:53,64`, `references/common.md:128-130`, `commands/init.md:181`, `commands/manage.md:65`. The rework changed no prompt.
- Plugin paths stay portable: holds.
- Merging stays gated: holds (no `gh` call).
- State upgrades are never skipped: holds. The state dir and the `<port>.pid`/`.log` names are unchanged, and no REPO.md field changed.

## Pre-existing test edits

The rework edited no pre-existing test. Review 8 found the first commit's edits to `test_serve.py` `serve()` and the serve cases in `test_allow_coverage.py` covered by Scope item 4. The full-branch test diff is unchanged in those files, so that still holds.

## Mutation record

- `mutation-items.sh check <task checkout> origin/main implementer-7 implementer-9` exited 0: no missing item row and no stale hash. It skipped `models/serve.json` as an unrecognized kind.
- No acceptance-test report exists for this ticket, so neither `--skip-hash` nor `--skip-item` applied.
- Claim rows, read by hand:
  - `test_serve.py:168`: one claim, failing at 173 under the rejected `splitlines` alternative.
  - `test_serve.py:176`: two claims, failing at 188 and 190.
  - `test_allow_coverage.py:218`: one claim, failing at 222.
  - Each failing line is an assertion that checks its claim.
- Implementer-7's rows for `test_serve.py:139-166` still match. Those lines and the code they were run against are unchanged at those points: the delta changes only `serve.py:111`, which those breaks do not touch.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `tests/acceptance/test_serve.py:168` covers the `\r` tail only on the exited-before-listening path. The timed-out path shares `print_log_tail`, so the criterion holds by reading. A test there would cost a timeout wait for no new code.
- Carried from review 8, unchanged:
  - `serve.py:166` imitates the coreutils `mkdir` line, but its path and quotes differ. A BACKLOG follow-up already covers this.
  - A non-integer timeout loses `seq`'s stderr line.
  - `test_serve_model.py:28,36` repeat `test_serve.py:112-127` `alive`/`gone`.
  - The unvalidated port in the pid and log paths is the same as in the `.sh`.
- `serve.py:42` `int(port)` rejects a service name such as `http`, which bash `/dev/tcp` resolved. No prompt passes a name, so no production caller can reach this.

## Coverage

- Files reviewed: `scripts/serve.py` in full, against the base `serve.sh`. The delta and the whole branch: `tests/acceptance/test_serve.py`, `tests/acceptance/test_serve_model.py`, `tests/acceptance/models/serve.json`, the `test_allow_coverage.py` diff, and the four prompt files.
- Ran: the full `commands.lint`, `mutation-items.sh check`, and the `print_log_tail` vs `tail -20` probe (`/tmp/review-ENG-288/probe.py`).
- Not run: acceptance tests, per the Processes rule.
- No UI changed and `commands.preview` is empty, so there was no UI inspection.
- LSP is not available.
- REPO.md Review checklist: applied the Every diff, Scripts and Engine prompts sections. The rework touches no prompt.

## Verdict
verdict: APPROVE
tip: a14b5aa23765006b7a2a3c40d22c876e7bc4f44b
