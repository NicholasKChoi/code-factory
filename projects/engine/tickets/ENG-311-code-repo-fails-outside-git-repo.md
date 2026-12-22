# ENG-311: code-repo.sh fails outside a git repo instead of printing "."

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths include scripts/**; the fix opens no PR and changes no merge path)
- **Unverified assumptions**: none
- **LOC estimate**: 5 (`scripts/code-repo.sh`: split the nested `$(dirname "$(git ...)")` into two assignments so a failed git call is not swallowed; the header gains an `Exit` line; tests and test-fixture setup excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item `[follow-up ENG-269]` (evidence: `reports/ENG-269-ticket-1.md`)

## Context

`scripts/code-repo.sh` prints `.` and exits 0 for a path outside a git repo or for a nonexistent path, so every caller receives `.` as "the code repo" and carries on (reproduced at base 51ba727 with git 2.43: git prints `fatal: ...` on stderr, the script prints `.` and exits 0; `locate.sh` run outside a repo then prints `./.claude/code-factory`, and `allow.sh <dir outside a repo>` writes a settings file whose state-dir rules name `/./.claude/code-factory`). Cause: the fallback line `repo=$(dirname "$(git -C "$path" rev-parse --path-format=absolute --git-common-dir)")` runs the failing `git` inside a nested command substitution that is an argument of `dirname`, so `set -e` never sees its status, and `dirname ""` prints `.`. No test caught it because no test of the script exists beyond the header check in `tests/acceptance/test_checkout.py` (`test_code_repo_header_names_task_and_scratch_checkouts_and_resolves_them`), which only resolves a valid task checkout; three test fixtures (below) even rely on the quirk without asserting it.

Docs: none, `Document code-repo's resolution rules and failure exit`

## Scope

1. `scripts/code-repo.sh`: when the common-dir lookup fails (path outside a git repo, or nonexistent), the script prints nothing on stdout, passes git's `fatal:` text through on stderr, and exits non-zero. Mechanism: take the `rev-parse` result in its own assignment before `dirname`, so `set -e` applies. Which non-zero code it uses is the implementer's (passing git's own status through is fine). The header, above the `set -euo pipefail` line (the header test in `test_checkout.py` reads only the text before `set -euo`), gains one comment line of the form `# Exit <n>: <trigger>` naming that code and the failing case, in the `Exit <n>:` form `scripts/upgrade-plan.sh`'s header uses. Unchanged: a non-empty `code-factory.repo` from the path's git config wins over the common dir; arguments; the single stdout line on success.
2. Same defect elsewhere. `grep -n 'dirname "\$(' scripts/*.sh` at the base finds one other site whose inner command can fail: `scripts/allow.sh`, the `root=$(dirname "$(git rev-parse ... --git-common-dir)")` line. It is not edited here: the next line, `factory=$(bash "$scripts/locate.sh")`, runs `code-repo.sh` on the same directory under `set -e`, so after item 1 the run exits non-zero there, before `root` is used (it is first read where the settings path is built). ENG-267 ports `allow.sh`, and leaving its file alone keeps this ticket off it. The other hits (`checks-evidence.sh`, `drive-loop.sh` twice) wrap `dirname` of a path, not a command that can fail.
3. Callers keep working; no caller file is edited. Every caller at the base, by how it meets a failure:
   - Shell callers that capture the output in a plain assignment under `set -e`, so a non-zero exit ends them non-zero: `scripts/locate.sh`, `scripts/discovery.sh`, `scripts/drive-loop.sh`, the lock script (`acquire` with a path; read only, not edited, and its leases are untouched: the failure ends `acquire` before it opens the mutex), the checkout script (`load_factory`; read only, not edited). `scripts/allow.sh` reaches it through `locate.sh` (item 2).
   - Shell callers that already guard the status: `scripts/pull-main.sh` (`|| repo=""`, then its "no code repo found" exit 2) and `scripts/upgrade-plan.sh` (`if !`, exit 2).
   - Python callers that check the exit code: `scripts/link.py` (`code_repo`), `scripts/reconcile.py` (`fetch_tip`), `scripts/run-pass.py` (prescan, `self.script` with `check=True`; its non-zero case is already covered by `tests/acceptance/test_run_pass.py` `test_a_failed_py_callee_is_named_by_its_sh_name`).
   - `hooks/register.ts` (`locate`) returns `undefined` on a non-zero `exitCode`; the repo has no hook test harness, so it gets no test here.
   The new tests (item 4) cover one representative of the first group (`locate.sh`), `allow.sh`, and the two Python callers with no test of a failing `code-repo` (`link.py`, `reconcile.py`; the `tests/acceptance/test_plugin_callers.py` rows for them stub only a successful `code-repo`). Each runs the caller with the real `code-repo.sh`, so at the base it sees `.` and does not fail.
4. Tests: a new `tests/acceptance/test_code_repo.py` (a `ScratchCase`, like the other script tests in `tests/acceptance/`) holds every new case, including the caller cases of item 3, so no caller's own test file is edited.
5. Existing tests that depend on the old output, as a rule: a test that runs a caller on a path outside any git repo only because its fixture builds the project there (it asserts nothing about `code-repo.sh`) keeps every assertion, and its setup gives that path a code repo the way the factory's layout does (the path inside a git repo, or a clone whose config holds `code-factory.repo`). Running the acceptance suite with item 1 applied found these, all through `lock.sh acquire` on a project under a scratch root with no state repo (examples, not a closed list): `tests/acceptance/test_drive_end.py` `FooterTest` (`test_a_live_lock_of_any_owner_hides_the_stopped_part`), `tests/acceptance/test_drive_end_sweep.py` `SweepCase` (`test_a_lock_released_between_sweeps_is_read_again`, `test_another_drives_lock_never_reposts_a_crash_and_a_superseded_log_never_posts_one`), and `tests/acceptance/test_take_request.py` `TakeRequestCase` (`test_a_leftover_waits_while_the_request_must_wait_and_is_started_once_afterwards`). No other test pins the `.` output. The implementer lists every test it edits.
6. Docs and comments: no doc, README section, prompt, or template states what the script does on failure (the prompts only call it), and the comments that mention it (`scripts/pull-main.sh` and `scripts/upgrade-plan.sh` headers, `scripts/reconcile.py` docstring) already describe a failing `code-repo.sh` as a failure, so none becomes untrue. The script's own header is updated by item 1.

Why `Depends on: none`, against the lint's `sibling-overlap` warnings on `scripts/code-repo.sh`: ENG-269 (port), ENG-283 and ENG-295 are draft M7 ports that replace or name the file after this fix; they are to depend on ENG-311 so the port carries the fixed behavior, not the reverse. ENG-266 (`tested`) names `code-repo.sh` only as an entry in `drive-loop.sh`'s list of files the loop requires and as the call its preflight runs before; it edits neither `scripts/code-repo.sh` nor any caller line this ticket relies on, and this ticket edits no `drive-loop.sh` code. Both edit `tests/acceptance/test_drive_end.py`: ENG-266 its classification tests, this ticket only `FooterTest`'s setup (item 5), so the hunks are disjoint and either order merges with at most a mechanical rebase.

**Out of scope:** porting to Python (ENG-269, after this ticket); changing which path wins between config and common dir; editing any caller's file, including `scripts/allow.sh` (item 2); the `allow` table; a hook test harness.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] For a path outside any git repo and for a nonexistent path, `scripts/code-repo.sh` prints nothing on stdout, prints git's `fatal:` text on stderr, and exits non-zero; the regression test fails at the base, where it prints `.` and exits 0.
- [ ] (respec 1) A clone whose `code-factory.repo` config is non-empty and differs from the parent of its own common dir prints the config value and exits 0; the test fails if the common dir wins.
- [ ] A main checkout and a linked worktree of the code repo still print the main checkout and exit 0 (a test fails if a worktree prints itself or the common dir).
- [ ] (respec 1) The header of `scripts/code-repo.sh`, above `set -euo pipefail`, holds an `Exit <n>:` line naming the failing case; a test extracts `<n>` from that line and asserts it equals the exit code of the failing run in the first criterion.
- [ ] (respec 1) Run with the real `code-repo.sh` on a path outside any git repo: `locate.sh` exits non-zero and prints no state dir; `allow.sh <that dir>` exits non-zero and writes no settings file there; `link.py`'s `code_repo` and `reconcile.py`'s `fetch_tip` raise their code-repo failure instead of returning a result for `.`. Each case fails at the base.
- [ ] (respec 1) Every pre-existing test keeps its assertions; a test whose fixture ran a caller outside a git repo (Scope item 5) passes with only its setup changed, and the implementer lists each test it edits.
- [ ] `bash -n` and `shellcheck -S warning` pass on `scripts/code-repo.sh`.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-21

- Underspecified: the config-precedence criterion had no constructible setup, the header's exit-code format was unstated, the caller list and its tests were left to an implement-time grep, `scripts/allow.sh`'s same-shape line was unjudged, the sibling-overlap with ENG-266/269/283/295 was unexplained, and "existing tests unaffected" was wrong (three fixtures acquire locks outside a git repo).
- Changed: criterion 2 now uses a config value that differs from the common-dir parent; the header gets an `Exit <n>:` line a test parses; Scope names every caller and the four caller cases the new test file covers; `allow.sh` is left unedited with the reason; Scope item 5 states the rule for the fixtures that relied on `.`; the dependency reasoning is in Scope.
- Branch work: none exists (the ticket never left `needs_spec`).

## Rework 1 - 2026-12-21 (review)
Source: reports/ENG-311-review-6.md; passed tips: none; bounced tip: ef3a33571f921b404153c06d90c40dfa3f59efdb

### Required fixes
- [ ] bot/tests/test_discord.py:743 - In `RequestLoopTest.setUp`, after `self.dir = tempfile.mkdtemp()`, create `<self.dir>/state` and `git init -q` it (setup only, no assertion changed) so the real `lock.sh acquire` in `test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock`, `test_the_drive_resumes_once_the_interactive_holder_releases`, and `test_a_waiting_leftover_survives_until_the_hold_ends` finds a code repo; grep `bot/tests/` for any other real caller run on a non-repo path; run those tests with discord.py installed (or state why not), and list the edit under pre-existing tests edited.
- [ ] tests/acceptance/test_code_repo.py:56 - Add claim rows to the next implementer report's Mutation checks: `claim tests/acceptance/test_code_repo.py:56 header exit line names the failing run's code` -> :59; `claim tests/acceptance/test_code_repo.py:61 config wins over the common-dir parent` -> :65; `claim tests/acceptance/test_code_repo.py:67 main checkout prints the main checkout` -> :75; `claim tests/acceptance/test_code_repo.py:67 linked worktree prints the main checkout` -> :75, each with the break that fails it.
