# ENG-275 review 10: Port ci-wait.sh to ci-wait.py (rework 2)

- Branch `eng-275-port-ci-wait`, tip `196bb49fa73c1f2073d4bd3c99bacff43490a79e`, base `origin/main` (f04bd5d).
- This is a re-review after rework 2. I bounced 2612b76 in review 8. I reviewed the delta `2612b76..196bb49` (one commit, `scripts/ci-wait.py` and `tests/acceptance/test_ci_wait.py`) and the code it touches. I re-checked the test-file diff across the branch against the Bar, and re-ran the record check and lint over the full range.
- Scratch: `review-eng-275-port-ci-wait`. Probe: `/tmp/claude/review-ENG-275-10/orphan.py`, review 8's probe run against the tip's `ci-wait.py`.

## Blocking findings

None.

## Required fixes check (from review 8)

- Fix 1 **landed verbatim**:
  - `scripts/ci-wait.py:120` is `proc = subprocess.Popen(cmd, stdout=stdout, stderr=stderr)`, inside the existing `try`/`except OSError`.
  - `:125` is `code = proc.wait()`, with no `with` block.
  - `test_ci_wait.py:254` is a table over `signal.SIGTERM` and `signal.SIGINT`, one `subTest` each. Each row removes `pids` first (`:261-262`) and has its own Popen, cleanups, and `start` (`:263-269`). Each row asserts gh is alive at 0.5 s (`:276`), then `os.killpg(proc.pid, sig)` (`:277`), then asserts gh is gone by 4 s (`:280`).
  - The wait now also requires a non-empty `pids` file (`:270`), which closes review 8's `IndexError` note.
- The delta touches nothing else.
- Probe at the tip, with gh's pid checked at 5 s under a 3 s bound:

  | signal at 1 s | base `.sh` | tip `.py` |
  |---|---|---|
  | SIGTERM to the group | gh gone | gh gone |
  | SIGINT to the pid | gh gone (exit 124) | gh gone (exit -2) |
  | SIGINT to the group | gh gone (exit 124) | gh gone (exit -2) |
  | SIGHUP to the pid | gh gone | gh gone |

  At 2612b76 the same probe left gh alive in both SIGINT rows. I ran it against review 8's copy by mistake before fixing the path, and it reproduced that.

## Acceptance criteria

1. Model generates and passes on `sh` and `py`; exits and rows meet Scope 1; the missing-model check works. **pass**. The model is unchanged since review 8.
2. `test_ci_wait.py` runs `ci-wait.py` with assertions unchanged except the name. **pass**. The delta edits only the branch-added killed-run test.
3. Names come only from a resolver-found `required-checks` subprocess. **pass**, unchanged.
4. When the bound is reached while gh hangs, the run exits 124 in time, names the right names, and the gh pid is gone. **pass**. See `test_ci_wait.py:236`. The Popen change keeps the same exit mapping (`:126-128`).
5. `checks-evidence.sh` runs `ci-wait.py` and accepts both bound line forms. **pass**, unchanged.
6. `babysit.py` and the run-pass handoff name `ci-wait.py`. **pass**, unchanged.
7. The `sed` accepts the old `ci-wait.sh:` form. **pass**, unchanged.
8. The docstring is the old header with the name changed. **pass**, unchanged.
9. (rework 1) With no `--bound`, a gh 124 is not the bound. **pass**. `:126` still guards on `self.bound is not None`.
10. (rework 2) A SIGTERM or SIGINT kill of the group leaves no gh past the bound. **pass**. See the probe table above. In the record, the `subprocess.run` break fails the SIGINT row at `:280`, and a SIGTERM handler that kills gh fails the SIGTERM row's `:280`.
11. No INVARIANTS.md regressions. **pass**.

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. `ci-wait.py` still runs only `timeout gh pr checks ...` or `gh pr checks ...`, plus `required-checks`.

## Doc claims

- `scripts/ci-wait.py:124`: "Not subprocess.run: on KeyboardInterrupt it SIGKILLs `timeout`, which orphans gh."
  - This is true. CPython 3.12's `subprocess.run` handles any exception, KeyboardInterrupt included, with `process.kill()`.
  - GNU `timeout` puts itself in its own process group, so the group kill does not reach it. Killing `timeout` with SIGKILL leaves gh without a deadline.
  - The comment names the alternative it rejects, which the Comment bar allows.
- `:111-112` (unchanged): "gh still ends at the bound when this process is killed first". This now holds for SIGTERM, SIGINT, and SIGHUP (probe).

## Pre-existing test edits

- None in the delta beyond `test_no_gh_outlives_the_bound_after_the_run_is_killed`. That test was added on this branch, and review 8 dictated this edit. Its SIGTERM row's assertions are unchanged.
- Across the branch, the test-file diff matches review 8's list. No test was deleted or weakened.

## Mutation record

- I ran `mutation-items.sh check` on the task checkout over `origin/main` with implementer reports 5, 7, and 9. It exited 0. Its only output was the skip of `models/ci-wait.json`, which is not a test-file kind. No acceptance-test report exists, so I passed no `--skip-hash`.
- I read the rows for every changed line (`:254`, `:260`, `:276`, `:280`), and each failing line is the item's own assertion:
  - `:260` rows: `subprocess.run` fails the SIGINT row, and a SIGTERM handler that kills gh then exits fails the SIGTERM row, both at `:280`.
  - `:276`, the alive precondition: `"0.3"` as the timeout fails it.
  - Claim rows for "no gh outlives the bound" and "after the run is killed" fail at `:280`.
- The line numbers in the record match the tip.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section is skipped.

## Lint

`commands.lint` passed in the scratch with exit 0. That covers bash -n, py_compile, shellcheck, test_allow_coverage (20 OK), test_load_budget (8 OK), and migration-check.

## Non-blocking notes

- `tests/acceptance/test_ci_wait.py:264`: the SIGINT row can fail only when the child Python starts with SIGINT at its default handler.
  - A Python that inherits SIGINT as ignored (SIG_IGN), as a background job of a non-interactive shell does, installs no KeyboardInterrupt handler. In that case the `subprocess.run` break would pass the row.
  - CI runs the suite in the foreground, and the implementer's record shows the row failing under the break, so the row works where it runs.
  - Adding `preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL)` to the Popen would make the row independent of how the suite is started.
- As review 8 noted, after a SIGINT the port exits -2 at once, while the base exits 124 at the bound. gh still ends at the bound in both.

## Coverage

- Reviewed:
  - `scripts/ci-wait.py` `Run.gh` (`:108-128`) and its callers `watch` and the poll in the same file;
  - `tests/acceptance/test_ci_wait.py` `HangingGhTest` (`:235-287`);
  - the branch's test-file diff stat;
  - the implementer 9 record.
- REPO.md Review checklist: I applied Every diff and Scripts (no git commands or destructive steps in the delta). Engine prompts, Bot, and Hook do not apply.
- UI inspection: not run, because `commands.preview` is empty and there is no browser UI.
- LSP: not available. The delta adds no new symbols.
- I ran no acceptance tests (review rule). The probe runs the scripts directly, not test files.

## Verdict
verdict: APPROVE
tip: 196bb49fa73c1f2073d4bd3c99bacff43490a79e
