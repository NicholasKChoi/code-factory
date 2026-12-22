# ENG-311 implementer report 5

Ticket ENG-311, branch `eng-311-code-repo-fails`, tip `ef3a33571f921b404153c06d90c40dfa3f59efdb` (one commit on base 7394354), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-311-code-repo-fails`.

## Files touched
- `scripts/code-repo.sh`: the common-dir lookup is its own assignment (`common=$(git ... rev-parse ...)`) before `dirname`, so `set -e` ends the script with git's status 128; header gains `# Exit 128:` line.
- `tests/acceptance/test_code_repo.py` (new): 7 tests, a failing-case/precedence/worktree group on `code-repo.sh` and a caller group (locate.sh, allow.sh, link.py, reconcile.py) run with the real script.
- `tests/acceptance/test_drive_end.py`, `test_drive_end_sweep.py`, `test_take_request.py`: fixture setup only (see below).

## Tests
- `python3 -m unittest test_code_repo`: 7 pass. Encodes: outside-repo and nonexistent path give empty stdout, `fatal:` on stderr, non-zero; header `Exit <n>` equals the failing run's code; config beats the common-dir parent; main checkout, subdirectory and linked worktree print the main checkout; the four callers fail instead of treating `.` as the repo.
- Full acceptance suite (`scripts/test-parallel.sh`) before the fixture edits: 96/99 modules, the 4 predicted tests failed; after the edits the three modules pass (`test_drive_end` 45, `test_drive_end_sweep` 23, `test_take_request` 16 OK). I did not re-run the whole suite after the edits (nothing else changed).
- `commands.unit` (`bot/tests`) not run: no bot code touched.
- Acceptance spec file added: `tests/acceptance/test_code_repo.py`, run alone with `python3 -m unittest test_code_repo` (from `tests/acceptance`; no `acceptanceSetup` set): OK.

## Pre-existing tests edited (setup only, Scope item 5; no assertion changed)
- `tests/acceptance/test_drive_end.py:FooterTest.setUp`: `git init` of `self.fac` (covers `test_a_live_lock_of_any_owner_hides_the_stopped_part`).
- `tests/acceptance/test_drive_end_sweep.py:SweepCase.setUp`: creates `<root>/projects` and `git init`s it (covers `test_a_lock_released_between_sweeps_is_read_again`, `test_another_drives_lock_never_reposts_a_crash_and_a_superseded_log_never_posts_one`).
- `tests/acceptance/test_take_request.py:TakeRequestCase.setUp`: same `projects` init (covers `test_a_leftover_waits_while_the_request_must_wait_and_is_started_once_afterwards`).

## Doc claims
- `scripts/code-repo.sh` header: "Exit 128: the path is outside any git repo or does not exist, with no code-factory.repo config; git's fatal text is on stderr and stdout is empty." True per `code-repo.sh` and the run `bash scripts/code-repo.sh /tmp` (rc 128, `fatal: not a git repository`, empty stdout) and `/nonexist` (rc 128). The exit value is git's own `rev-parse` status passed through by `set -e`.

## Pinned outputs
none.

## Bug regression
Regression test: `tests/acceptance/test_code_repo.py`. Base 7394354, in scratch `regress-eng-311` (removed): `python3 -m unittest test_code_repo` gives 6 failures, 7 run. Naming the bug: `AssertionError: '.\n' != ''` (test_a_path_outside_any_repo_or_missing_prints_nothing_and_fails_with_gits_error, both paths), `'./.claude/code-factory\n' != ''` (locate), `0 == 0` (exit nonzero for header test and allow), `link returned '.'`. The config-precedence and worktree tests pass at base, as expected (behavior unchanged). The reconcile case: at base `fetch_tip` still raises `ReadFailed` (via the later git fetch), so the test pins the message prefix `code-repo.sh: ` to fail at base; at base that case is not reached because the link line fails first, so reconcile's own failure at base was proven by break "reconcile ignores exit status" below, not by the base run.

## Mutation checks
`mutation-items.sh` line: `at ef3a33571f921b404153c06d90c40dfa3f59efdb 8e5ad516e72703aa`.
Ran in scratch `mutate-eng-311` (created by `checkout.sh scratch`, no provisioning needed: stdlib-only, no codegen set; hypothesis not needed). `tree-record.sh` of the task checkout before and after: hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, clean status listing both times (match). Each break was reset with `git checkout -- .` and `git diff --exit-code` (0). Test file is `test_code_repo.py`; "base" = the nested `dirname "$(git ...)"` line restored in `scripts/code-repo.sh`.

| Item | Break | Failing line |
|---|---|---|
| tests/acceptance/test_code_repo.py:45 | second `# Exit 7:` line added to header | tests/acceptance/test_code_repo.py:45 |
| tests/acceptance/test_code_repo.py:48 | base nested dirname | tests/acceptance/test_code_repo.py:52 |
| claim tests/acceptance/test_code_repo.py:48 prints nothing | base nested dirname | tests/acceptance/test_code_repo.py:52 |
| claim tests/acceptance/test_code_repo.py:48 git's fatal on stderr | `2>/dev/null` on the rev-parse | tests/acceptance/test_code_repo.py:53 |
| claim tests/acceptance/test_code_repo.py:48 fails non-zero | `rev-parse ... \|\| exit 0` after the assignment | tests/acceptance/test_code_repo.py:54 |
| tests/acceptance/test_code_repo.py:50 | base nested dirname | tests/acceptance/test_code_repo.py:52 |
| tests/acceptance/test_code_repo.py:52 | base nested dirname | tests/acceptance/test_code_repo.py:52 |
| tests/acceptance/test_code_repo.py:53 | `2>/dev/null` | tests/acceptance/test_code_repo.py:53 |
| tests/acceptance/test_code_repo.py:54 | `\|\| exit 0` after the assignment | tests/acceptance/test_code_repo.py:54 |
| tests/acceptance/test_code_repo.py:56 | header changed to `Exit 2` | tests/acceptance/test_code_repo.py:59 |
| tests/acceptance/test_code_repo.py:58 | base nested dirname | tests/acceptance/test_code_repo.py:58 |
| tests/acceptance/test_code_repo.py:59 | header changed to `Exit 2` | tests/acceptance/test_code_repo.py:59 |
| tests/acceptance/test_code_repo.py:61 | config lookup removed (common dir wins, the rejected alternative) | tests/acceptance/test_code_repo.py:65 |
| tests/acceptance/test_code_repo.py:65 | config lookup removed | tests/acceptance/test_code_repo.py:65 |
| tests/acceptance/test_code_repo.py:67 | `--show-toplevel` (worktree prints itself) and `repo=$PWD` | tests/acceptance/test_code_repo.py:75 |
| tests/acceptance/test_code_repo.py:73 | `repo=$PWD` fails all three rows' subTests; `--show-toplevel` fails the linked row | tests/acceptance/test_code_repo.py:75 |
| tests/acceptance/test_code_repo.py:75 | `repo=$PWD` | tests/acceptance/test_code_repo.py:75 |
| tests/acceptance/test_code_repo.py:79 | `locate.sh` code-repo call swallowed with `\|\| exit 0` (rc 0); base also fails :81 | tests/acceptance/test_code_repo.py:82 |
| claim tests/acceptance/test_code_repo.py:79 prints no state dir | base nested dirname (locate prints `./.claude/code-factory`) | tests/acceptance/test_code_repo.py:81 |
| claim tests/acceptance/test_code_repo.py:79 exits non-zero | `locate.sh ... \|\| exit 0` | tests/acceptance/test_code_repo.py:82 |
| tests/acceptance/test_code_repo.py:81 | base nested dirname | tests/acceptance/test_code_repo.py:81 |
| tests/acceptance/test_code_repo.py:82 | `locate.sh ... \|\| exit 0` | tests/acceptance/test_code_repo.py:82 |
| tests/acceptance/test_code_repo.py:84 | `allow.sh` writes settings then `exit 1` | tests/acceptance/test_code_repo.py:87 |
| claim tests/acceptance/test_code_repo.py:84 exits non-zero | base nested dirname (allow rc 0) | tests/acceptance/test_code_repo.py:86 |
| claim tests/acceptance/test_code_repo.py:84 writes no settings file | `allow.sh` tolerates locate failure and appends `exit 1` | tests/acceptance/test_code_repo.py:87 |
| tests/acceptance/test_code_repo.py:86 | base nested dirname | tests/acceptance/test_code_repo.py:86 |
| tests/acceptance/test_code_repo.py:87 | `allow.sh` writes settings then `exit 1` | tests/acceptance/test_code_repo.py:87 |
| tests/acceptance/test_code_repo.py:89 | base nested dirname (link returns `.`) | tests/acceptance/test_code_repo.py:96 |
| claim tests/acceptance/test_code_repo.py:89 link raises | base (link returns `.`); also `link.code_repo` raising `ValueError` | tests/acceptance/test_code_repo.py:96 |
| claim tests/acceptance/test_code_repo.py:89 reconcile raises | `reconcile.fetch_tip` ignoring the code-repo exit status (`if False:`) | tests/acceptance/test_code_repo.py:97 |
| tests/acceptance/test_code_repo.py:94 | `reconcile.fetch_tip` begins `raise SystemExit(3)` | tests/acceptance/test_code_repo.py:94 |
| tests/acceptance/test_code_repo.py:95 | `link.code_repo` prints an extra stdout line | tests/acceptance/test_code_repo.py:95 |
| tests/acceptance/test_code_repo.py:96 | `link.code_repo` raises `ValueError` | tests/acceptance/test_code_repo.py:96 |
| tests/acceptance/test_code_repo.py:97 | `reconcile.fetch_tip` ignores the code-repo status | tests/acceptance/test_code_repo.py:97 |

I deleted one assertion that no production break could fail (a precondition that the common-dir parent differs from the config value; the value is under a separate directory by construction).

## Codegen, build, lint
- No codegen or build commands are set. Lint stages run individually: `bash -n scripts/code-repo.sh`, `shellcheck -S warning scripts/code-repo.sh` (clean), `py_compile` of the new test, `test_allow_coverage.py` OK, `test_load_budget.py` OK. The full `commands.lint` string was not run as one command; `migration-check.sh` was not run (no migration or template touched).

## Invariant check
Merging stays gated: upheld, no PR or merge path touched. No state format changes, so no migration.

## Unverified assumptions added
none. The test relies on git's `rev-parse` exiting 128 with `fatal:` text (stable across git, and the header test reads the code from the run rather than hard-coding 128).

## Defects fixed in code this ticket changes
`scripts/code-repo.sh`: failing git call swallowed by the nested command substitution; covered by `test_code_repo.py`.

## Out-of-scope findings
`scripts/allow.sh` still has the same-shape `root=$(dirname "$(git rev-parse ...)")` line; left alone by the ticket (ENG-267 ports it) and unreachable after this fix because `locate.sh` fails first.

## Verdict
verdict: needs_review
tip: ef3a33571f921b404153c06d90c40dfa3f59efdb
