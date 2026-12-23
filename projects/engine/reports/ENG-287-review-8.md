# ENG-287 review 8

- Branch `eng-287-port-run-command`, tip `f9cafbd7256edd628577ba4369123c9ed0680f72`, base `origin/main` 76b6f1f (not stacked).
- Rework 1 of a tip this gate bounced (review 6, tip 9351d8b, not text-only). Review 6 read the whole branch at 9351d8b. This pass reviews the one new commit (`git diff 9351d8b..HEAD`: `scripts/run-command.py`, `tests/acceptance/models/run.json`, `test_run_model.py`, `test_run_command.py`) and what it touches. It re-checks all three Required fixes and the two `(rework 1)` criteria, and re-reads every test file across `origin/main...HEAD` against the Bar.
- Scratch: `worktrees/review-eng-287-port-run-command`. The task checkout's HEAD is f9cafbd.

## Blocking findings

None.

## Required fixes from review 6

1. SIGPIPE/SIGXFSZ reset: landed. `run-command.py:56-57` calls `signal.signal(..., SIG_DFL)` for both signals before the two `execvp` calls, after the locate subprocess. The model's `sigpipe` input has rows in all 6 states: `^141$`, exit 0, and empty stderr in the 4 non-failing states, and the setup-failed message in `failing` and `pipe-fails`. I probed it in the scratch with `python3 scripts/run-command.py . 'yes | head -1 >/dev/null; echo "${PIPESTATUS[0]}"; grep SigIgn /proc/self/status'`. It printed `141` and `SigIgn: 0000000000000000` (review 6 saw `1` and `...01001000` at the bounced tip). The implementer's record has the "reset removed" break failing the 4 `py` `sigpipe-*` rows.
2. `set -o pipefail` in `WITH_SETUP`: landed at `run-command.py:23`. The `pipe-fails` state (`"echo noise; false | true"`) has 6 rows, each expecting exit 2, no stdout, and stderr `^{script}: shellSetup failed: echo noise; false \| true$`. The record has the "pipefail removed" break failing all 6 `py` rows. The command's own bash does not inherit pipefail, because `SHELLOPTS` is not exported. That matches `run.sh`, whose `exec bash -c "$*"` also started a fresh shell. My probe with no setup printed `pipefail off`.
3. `test_run_command.py:26`: landed as dictated. Line 29 asserts `'shellSetup: ""'` is in the text, line 30 asserts `CF_PROBE` is absent from the env (the precondition), and line 36 asserts `out.split() == [str(proc.pid), "1"]`. The record has a claim row for "after a shell setup ran" with the `setup = ""` break failing at :36 (`['3702196'] != ['3702196', '1']`). It also has item rows for :29 and :30, each with its own break.

## Acceptance criteria

1. Model passes for `sh` before the port and for both impls after: pass on the implementer's records (report 5 for the first run against the live `sh`; report 7 for 215 tests over both impls, including the new rows against the archived `run.sh`). I did not run it, since review runs no acceptance tests.
2. Usage exit 2 and missing dir exit 1: pass (unchanged since review 6; model rows).
3. Exit-code passthrough with stdout and stderr unchanged: pass. The SIGPIPE regression is fixed (`sigpipe-*` rows and my probe).
4. Setup export, failing setup, discarded setup output, trailing comment, separate-bash mutation: pass. A setup that fails in an earlier pipeline stage now fails (`pipe-fails-*` rows).
5. Single-space join: pass (unchanged).
6. Same process as the caller, and locate-failure exit code: pass (`test_run_command.py:20-24`, `:38-47`).
7. `script_cmd("run")`: pass (`test_run_command.py:51-52`).
8. `test_serve.py` unchanged and passing: pass on the implementer's record (report 7 ran `test_serve` among 5 modules). It is not in the diff.
9. `test_fixture` / `test_checkout` / `test_allow` / `test_task_clones_migration`: pass. None of them changed since review 6, and the record ran them.
10. `test_allow_coverage.py` passes: pass (I ran it as part of lint: 20 OK).
11. (respec 1) No `run.sh` name in prose: pass. The delta touches no prose.
12. Usage line checked by `{script}`: pass (unchanged).
13. `scripts/run.sh` gone, and lint, load budget, and allow coverage pass: pass (I ran lint).
14. (rework 1) Default SIGPIPE disposition, `141` with no stderr, for both impls: pass (above).
15. (rework 1) A setup failing in an early pipeline stage exits 2 with the message and does not run the command: pass (above).
16. No INVARIANTS.md regressions: pass.

## Invariants

- Rules agree across agents: holds. The delta touches no prose.
- Plugin paths stay portable: holds. No change since review 6.
- Merging stays gated: holds. No gh calls were added.
- State upgrades are never skipped: holds. No REPO.md field or state format changed.
- No owner answer is lost: holds. `bot/` is untouched.
- LESSONS "fail closed": the pipefail fix makes setup-failure detection stricter, which is the fail-closed direction.

## Lint and mutation record

- `commands.lint` in the scratch: `bash -n`, `py_compile`, `shellcheck -S warning`, `test_allow_coverage` (20 OK), `test_load_budget` (8 OK), and `migration-check.py` (exit 0) all pass.
- `mutation-items.sh check <task checkout> origin/main ENG-287-implementer-5.md ENG-287-implementer-7.md` printed only `skipped tests/acceptance/models/run.json: unrecognized test file kind` and exited 0. So every item has a row and report 7's hash is current. No `--skip-hash` was needed (there is no acceptance-test report for this ticket).
- I read the claim rows. Each failing assertion checks its claim: :20 at :24 (parent pid); :26's two claims at :36 (pid, then the setup value); :38 at :46; :51 at :52; `test_run_model.py:87`'s two claims at :88 and :89. The rows carried from report 5 cover test files and code that are unchanged in the delta. The `test_checkout.py:333` break is described at the new line `run-command.py:54`, and it is the same `setup = ""` break.
- Test files across `origin/main...HEAD`: none outside the delta changed after review 6, and none was weakened.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## Non-blocking notes

- These notes from review 6 still stand and remain non-blocking: a setup that assigns a global `cmd` would replace the command; `scripts/plugin.py:66` `execvp`s with Python's ignored SIGPIPE (it predates this diff and is a BACKLOG candidate); and the implementer's `[follow-up ENG-287]` quirks.
- The new comment at `run-command.py:55` is accurate. CPython ignores SIGPIPE and SIGXFSZ at startup, and an ignored disposition survives `exec`.

## Coverage

- Read the full delta and the whole of `scripts/run-command.py`, `test_run_command.py`, and the `test_run_model.py` and `run.json` hunks, and compared them with the base `run.sh` (`git show origin/main:scripts/run.sh`). Conventions are unchanged from review 6 (sibling `scripts/locate.py`, `test_locate_model.py`).
- REPO.md Review checklist: Every diff (no REPO.md field or migration change) and Scripts (usage and exits unchanged; no destructive steps). The delta touches no prompts.
- There is no UI in the diff and `commands.preview` is empty, so no UI inspection ran. No acceptance tests were run; acceptance results come from the implementer's records.

## Verdict

verdict: APPROVE
tip: f9cafbd7256edd628577ba4369123c9ed0680f72
