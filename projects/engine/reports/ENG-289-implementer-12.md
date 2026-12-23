# ENG-289 implementer report 12

- Ticket: `tickets/ENG-289-port-lock.md` (Port lock.sh to lock.py). This is a corrective pass after Re-specs 2 and 3. Re-spec 2 lets the two allow sample test sites switch off `lock.sh`. Re-spec 3 changes only On merge, which is the manager's job, so it needs no branch work.
- Branch: `eng-289-port-lock`. Base `origin/main`. Merge base `5351180519d178bd78d64707de780835537982d9`. `origin/main` has moved to `87df98d` since. The newest section is not a `(rebase)` Rework, so I merged nothing.
- Tip: `9ba79e6f0cc2d4b37f1582861b3dde77eafcbb10`. It is one commit on top of report 7's tip `308a279`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-289-port-lock`. `checkout.sh task` reused it at `308a279`. The checkout has no `origin/eng-289-port-lock` ref, so the own-commit check was skipped (common.md Skips).

## Files touched (this pass)

- `tests/acceptance/test_allow.py:299`: the `.sh` form check in `AllowMergeTest.test_merge_keeps_existing_entries_adds_both_forms_and_a_rerun_is_byte_identical` now expects `Bash(bash {SCRIPTS}/checkout.sh *)` instead of the `lock.sh` rule. This is the ticket's option "the case uses a script whose `.sh` still exists". I did not take the `lock.py` option because line 298 already checks a `.py` rule (`graph.py`), so a `lock.py` assertion would leave the name's "both forms" claim with no `.sh` check.
- `tests/acceptance/test_allow_coverage.py:239-242`: in `test_allowed_or_uncalled_exempt_entry_is_stale`, the sample call is now `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lock.py x`, the exempt key is `lock.py`, and the expected list is `["gone.sh", "lock.py"]`.
- `tests/acceptance/test_allow_coverage.py:205-206`: in `test_prefix_in_front_of_an_allowed_script_is_a_problem`, the two input lines are now `timeout 60 python3 .../lock.py status` and `FOO=1 python3 .../lock.py status`.
  - Review did not flag this site. I changed it under Scope item 3's general rule ("every test that ... asserts text naming `lock.sh` switches to `lock.py`").
  - Once `lock.sh` is gone, its old inputs name a script that has no rule. That gives one problem even without a prefix, so the test still passed but no longer tested the prefix. The prefix break below shows it tests the prefix again.

The rest of the branch stands as report 7 describes it (files touched, pre-existing test edits, readers search, doc claims).

## Tests run

- `python3 -m unittest test_allow test_allow_coverage`: 43 tests, OK.
- `python3 scripts/test-parallel.py` at the tip: 129/129 modules passed. Report 7 had 127/129, with `test_allow` and `test_allow_coverage` failing.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 run, OK, 66 skipped. discord.py is not installed locally (Tooling gaps); CI runs those tests.
- Invariants these edits encode:
  - `allow.py` emits a `.sh` rule beside the `.py` rule while the `.sh` exists.
  - An exempt entry that has an allow rule is stale.
  - A prefix in front of an allowed script call is a problem.
- No acceptance spec beyond these suite modules. `commands.acceptanceSetup` is empty.

## Pre-existing tests edited (this pass)

- `tests/acceptance/test_allow.py:AllowMergeTest.test_merge_keeps_existing_entries_adds_both_forms_and_a_rerun_is_byte_identical`: the expected `.sh` rule moved from `lock.sh` to `checkout.sh`. Allowed by Scope item 3 (Re-spec 2).
- `tests/acceptance/test_allow_coverage.py:test_allowed_or_uncalled_exempt_entry_is_stale`: the sample call and the exempt name are now `lock.py`. Allowed by Scope item 3 (Re-spec 2).
- `tests/acceptance/test_allow_coverage.py:test_prefix_in_front_of_an_allowed_script_is_a_problem`: the two sample call lines are now `python3 .../lock.py status`, and the assertion is unchanged. Allowed by Scope item 3's general rule (tests that assert text naming `lock.sh` switch to `lock.py`).

The full list from earlier passes is in report 7, "Pre-existing tests edited".

## Readers of a `lock.sh`-naming line (criteria 83, 88)

There are none; this pass adds no message. The search and its result are in report 7.

## Mutation checks

Built from `bash mutation-items.sh <task checkout> origin/main` at the tip:
`at 9ba79e6f0cc2d4b37f1582861b3dde77eafcbb10 509ce1fb6463798a`

`tests/acceptance/models/lock.json` is skipped by the script ("unrecognized test file kind"). The model's criterion 74 breaks are listed after the table.

Where each row comes from:
- The rows for `test_allow.py:299` and `test_allow_coverage.py:242` are new. Their breaks ran in this pass.
- Every other row is carried over from report 7. Those breaks ran at `308a279` in the same `mutate-ENG-289` scratch procedure.
- Between `308a279` and the tip, only `tests/acceptance/test_allow.py` and `tests/acceptance/test_allow_coverage.py` changed (`git diff --stat 308a279 HEAD`). So no other item's file, line, or text changed, and no production line a carried row breaks changed.

This pass's scratch:
- Created with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-289 eng-289-port-lock eng-289-port-lock` at `9ba79e6`.
- The task checkout had no uncommitted change, so nothing was copied in.
- Provisioning: none needed. The code uses only the stdlib, has no lockfile, and `commands.codegen` is empty.
- After each break I ran `git checkout -- <file>`, then `git diff --exit-code` and `git status --porcelain`. Both were clean each time.
- `tree-record.py` on the task checkout printed `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with no status lines, both before the scratch was created and after it was removed. The two match.

Extra break, for an edit that is not an item (`test_allow_coverage.py:205-206`, input strings):
- Change: `test_allow_coverage.py:66` `elif c.prefixed:` -> `elif False:`.
- Result: `test_prefix_in_front_of_an_allowed_script_is_a_problem` fails at `test_allow_coverage.py:208` (`0 != 1`).
- Before this pass's edit, its `lock.sh` inputs would still have passed under this break.

Stated choices, each broken with the rejected alternative (carried from report 7):
- flock(2), not `lockf`: row 603.
- The real path, not the unresolved one: rows 683 and 687, and the claim rows for 675.
- One process per attempt, not an in-process retry: criterion break below.
- The final attempt at the deadline, not skipping it: criterion break below.
- The `.py` spelling in messages, not the base's `.sh`: rows 202, 643, 249, 258, 251, 566, 189.

Legend: `L` is `scripts/lock.py` and `T` is `tests/acceptance/test_lock.py`.

| item | break (file:line, change) | failing assertion |
|---|---|---|
| tests/acceptance/test_allow.py:299 | scripts/allow.py:111 `if os.path.isfile(os.path.join(SCRIPTS, name + ".sh")):` -> `if False:` (no `.sh` form emitted) | tests/acceptance/test_allow.py:299 |
| tests/acceptance/test_allow_coverage.py:242 | tests/acceptance/test_allow_coverage.py:75 `n in rules or n not in called` -> `n not in called` (an allowed exempt entry is not stale) | tests/acceptance/test_allow_coverage.py:242 |
| tests/acceptance/test_control.py:202 | scripts/control.py:83 `Failed("lock.py status", ...)` -> `Failed("lock.sh status", ...)` (the base spelling) | tests/acceptance/test_control.py:202 |
| tests/acceptance/test_control.py:643 | scripts/control.py:83 `"lock.py status"` -> `"lock.sh status"` | tests/acceptance/test_control.py:643 |
| tests/acceptance/test_drive_end.py:249 | scripts/drive-end.py:114 `f"lock.py status {project} failed: ..."` -> `f"lock.sh status ..."` | tests/acceptance/test_drive_end.py:249 |
| tests/acceptance/test_drive_end.py:258 | scripts/drive-end.py:112 `f"lock.py status {project} did not return ..."` -> `f"lock.sh status ..."` | tests/acceptance/test_drive_end.py:258 |
| tests/acceptance/test_lock.py:251 | L:78 `LANE_USAGE = "usage: lock.py ...` -> `"usage: lock.sh ...` | tests/acceptance/test_lock.py:251 |
| tests/acceptance/test_lock.py:471 | L:185 `(signal.SIGTERM, 143)` -> `(signal.SIGTERM, 0)` fails only the SIGTERM row; `(signal.SIGINT, 130)` -> `1` fails only SIGINT; `(signal.SIGHUP, 129)` -> `1` fails only SIGHUP | tests/acceptance/test_lock.py:445 (called from line 472) |
| tests/acceptance/test_lock.py:566 | L:323 `"lock.py: no owner:` -> `"lock.sh: no owner:` | tests/acceptance/test_lock.py:566 |
| tests/acceptance/test_lock.py:603 | L:262 `fcntl.flock(fd, fcntl.LOCK_EX)` -> `fcntl.lockf(fd, fcntl.LOCK_EX)` (rejected alternative: a POSIX lock) | tests/acceptance/test_lock.py:603 |
| tests/acceptance/test_lock.py:607 | L:349 `print("ACQUIRED")` -> `print("GOT")` | tests/acceptance/test_lock.py:607 |
| tests/acceptance/test_lock.py:620 | L:262 `fcntl.flock` -> `fcntl.lockf` | tests/acceptance/test_lock.py:603 (called from line 641) |
| claim tests/acceptance/test_lock.py:620 lock.py waits | L:262 `fcntl.flock` -> `fcntl.lockf` | tests/acceptance/test_lock.py:603 (called from line 641) |
| claim tests/acceptance/test_lock.py:620 while the old lock.sh is inside its critical section | L:257 `"manager.mutex"` -> `"manager.mutex2"` (a different file than the old script locks) | tests/acceptance/test_lock.py:603 (called from line 641) |
| tests/acceptance/test_lock.py:641 | L:262 `fcntl.flock` -> `fcntl.lockf` | tests/acceptance/test_lock.py:603 (called from line 641) |
| tests/acceptance/test_lock.py:643 | L:257 `"manager.mutex"` -> `"manager.mutex2"` | tests/acceptance/test_lock.py:603 (called from line 647) |
| claim tests/acceptance/test_lock.py:643 lock.py waits | L:262 `fcntl.flock` -> `fcntl.lockf` | tests/acceptance/test_lock.py:603 (called from line 647) |
| claim tests/acceptance/test_lock.py:643 while a direct flock holds the mutex | L:257 `"manager.mutex"` -> `"manager.mutex2"` | tests/acceptance/test_lock.py:603 (called from line 647) |
| tests/acceptance/test_lock.py:647 | L:262 `fcntl.flock` -> `fcntl.lockf` | tests/acceptance/test_lock.py:603 (called from line 647) |
| tests/acceptance/test_lock.py:659 | L:360 `" ".join(self.args[1:])` -> `"_".join(...)` | tests/acceptance/test_lock.py:667 |
| claim tests/acceptance/test_lock.py:659 a lock one script writes | L:349 `print("ACQUIRED")` -> `print("GOT")` fails only the `py writes` row | tests/acceptance/test_lock.py:664 |
| claim tests/acceptance/test_lock.py:659 is read | L:394 `print(json.dumps(lock))` -> `print(json.dumps({**lock, "owner": "zed"}))` | tests/acceptance/test_lock.py:665 |
| claim tests/acceptance/test_lock.py:659 renewed | L:387 `self.save(path, lock, phase_update=False)` -> `self.save(path, {**lock, "owner": "zed"}, ...)` | tests/acceptance/test_lock.py:671 |
| claim tests/acceptance/test_lock.py:659 phased | L:360 `" ".join` -> `"_".join` | tests/acceptance/test_lock.py:667 |
| claim tests/acceptance/test_lock.py:659 and released | L:374 `os.remove(path)` -> `pass` | tests/acceptance/test_lock.py:673 |
| claim tests/acceptance/test_lock.py:659 by the other | L:360 `" ".join` -> `"_".join` fails only `sh writes`; L:349 `"ACQUIRED"` -> `"GOT"` fails only `py writes` | tests/acceptance/test_lock.py:667 |
| tests/acceptance/test_lock.py:663 | `sh writes` row: L:360 `" ".join` -> `"_".join` (only that row fails); `py writes` row: L:349 `"ACQUIRED"` -> `"GOT"` (only that row fails, at 664) | tests/acceptance/test_lock.py:667 |
| tests/acceptance/test_lock.py:664 | L:349 `print("ACQUIRED")` -> `print("GOT")` | tests/acceptance/test_lock.py:664 |
| tests/acceptance/test_lock.py:665 | L:394 status prints `{**lock, "owner": "zed"}` | tests/acceptance/test_lock.py:665 |
| tests/acceptance/test_lock.py:666 | L:364 phase's final `return 0` -> `return 3` | tests/acceptance/test_lock.py:666 |
| tests/acceptance/test_lock.py:667 | L:360 `" ".join` -> `"_".join` | tests/acceptance/test_lock.py:667 |
| tests/acceptance/test_lock.py:669 | L:300 `self.epoch - lock.get("renewedEpoch", 0) < self.lease` -> `True` (a lapsed lease counts as live) | tests/acceptance/test_lock.py:669 |
| tests/acceptance/test_lock.py:670 | L:388 `renew_or_end`'s `return 0` -> `return 1` | tests/acceptance/test_lock.py:670 |
| tests/acceptance/test_lock.py:671 | L:387 renew saves `{**lock, "owner": "zed"}` | tests/acceptance/test_lock.py:671 |
| tests/acceptance/test_lock.py:672 | L:375 `print("RELEASED")` -> `print("RELEASED.")` | tests/acceptance/test_lock.py:672 |
| tests/acceptance/test_lock.py:673 | L:374 `os.remove(path)` -> `pass` | tests/acceptance/test_lock.py:673 |
| tests/acceptance/test_lock.py:675 | L:282 `project = os.path.realpath(project)` -> `os.path.abspath(project)` (rejected alternative: the unresolved path) | tests/acceptance/test_lock.py:683 |
| claim tests/acceptance/test_lock.py:675 lock file names match | L:282 `realpath` -> `abspath` | tests/acceptance/test_lock.py:683 |
| claim tests/acceptance/test_lock.py:675 lane file names match | L:283 `("-" + self.lane ...)` -> `("-lane-" + self.lane ...)` | tests/acceptance/test_lock.py:683 |
| claim tests/acceptance/test_lock.py:675 yield file names match | L:122 `real = strict_realpath(project)` -> `real = os.path.abspath(project)` | tests/acceptance/test_lock.py:687 |
| claim tests/acceptance/test_lock.py:675 for a symlinked project | L:282 `realpath` -> `abspath` (equal to realpath for a path without a symlink) | tests/acceptance/test_lock.py:683 |
| tests/acceptance/test_lock.py:679 | L:350 acquire's `return 0` after `print("ACQUIRED")` -> `return 3` | tests/acceptance/test_lock.py:679 |
| tests/acceptance/test_lock.py:680 | L:333 insert `if self.lane: return 3` at the start of `acquire` | tests/acceptance/test_lock.py:680 |
| tests/acceptance/test_lock.py:682 | L:388 `renew_or_end`'s `return 0` -> `return 1` | tests/acceptance/test_lock.py:682 |
| tests/acceptance/test_lock.py:683 | L:282 `realpath` -> `abspath` | tests/acceptance/test_lock.py:683 |
| tests/acceptance/test_lock.py:687 | L:122 `strict_realpath(project)` -> `os.path.abspath(project)` | tests/acceptance/test_lock.py:687 |
| tests/acceptance/test_lock.py:701 | L:251 `return done.stdout.rstrip("\n")` -> `return ""` | tests/acceptance/test_lock.py:720 |
| claim tests/acceptance/test_lock.py:701 acquire records what code_repo.py prints | L:251 `return done.stdout.rstrip("\n")` -> `return ""` | tests/acceptance/test_lock.py:720 |
| claim tests/acceptance/test_lock.py:701 and stops with its failure | L:250 `sys.exit(exit_status(done.returncode))` -> `sys.exit(1)` | tests/acceptance/test_lock.py:715 |
| tests/acceptance/test_lock.py:715 | L:250 `sys.exit(exit_status(...))` -> `sys.exit(1)` | tests/acceptance/test_lock.py:715 |
| tests/acceptance/test_lock.py:716 | L:248 add `stderr=subprocess.DEVNULL` to the code-repo run | tests/acceptance/test_lock.py:716 |
| tests/acceptance/test_lock.py:717 | L:249 on code-repo failure, write `manager-x.json` before `sys.exit` | tests/acceptance/test_lock.py:717 |
| tests/acceptance/test_lock.py:719 | L:251 insert `print(done.stdout.rstrip("\n"))` before the return (code-repo's stdout leaks to the caller) | tests/acceptance/test_lock.py:719 |
| tests/acceptance/test_lock.py:720 | L:251 `return ""` | tests/acceptance/test_lock.py:720 |
| tests/acceptance/test_lock.py:722 | L:245 `plugin.script_cmd("code-repo", project)` -> `plugin.script_cmd("code-repo")` | tests/acceptance/test_lock.py:722 |
| tests/acceptance/test_lock_model.py:228 | create `scripts/lock.sh` | tests/acceptance/test_lock_model.py:229 |
| claim tests/acceptance/test_lock_model.py:228 the live sh is gone | create `scripts/lock.sh` | tests/acceptance/test_lock_model.py:229 |
| claim tests/acceptance/test_lock_model.py:228 and the py exists | delete `scripts/lock.py` | tests/acceptance/test_lock_model.py:230 |
| tests/acceptance/test_lock_model.py:229 | create `scripts/lock.sh` | tests/acceptance/test_lock_model.py:229 |
| tests/acceptance/test_lock_model.py:230 | delete `scripts/lock.py` | tests/acceptance/test_lock_model.py:230 |
| tests/acceptance/test_run_pass.py:1012 | scripts/run-pass.py:1212 `self.script("lock", "release", ...)` -> `pass` | tests/acceptance/test_run_pass.py:1012 |
| tests/acceptance/test_run_pass.py:1187 | scripts/run-pass.py:1212 release call -> `pass` | tests/acceptance/test_run_pass.py:1187 |
| tests/acceptance/test_run_pass.py:1200 | scripts/run-pass.py:1212 release call -> `pass` | tests/acceptance/test_run_pass.py:1200 |
| tests/acceptance/test_upgrade_plan.py:189 | scripts/upgrade-plan.sh:40 `lock.py status failed` -> `lock.sh status failed` | tests/acceptance/test_upgrade_plan.py:189 |

Criterion breaks outside the item list (report 7, same scratch procedure):
- Criterion 74, a documented exit changed: `L:364` NOT HELD's `return 3` -> `return 1`. `test_py_phase_from_free` fails ("exit code").
- Criterion 74, the HELD line: `"HELD "` -> `"HOLD "`. `test_py_acquire_from_held_other` fails (stdout pattern).
- Criterion 74, release keeps a lapsed lock: the live check is dropped from the release condition. `test_py_release_from_lapsed` fails ("is_free is false").
- Criterion 76, in-process retry: the attempt-count cases fail (T:395, T:405).
- Criterion 76, the final attempt skipped: T:412 and T:365 fail.

## Codegen, build, lint

- `codegen` and `build`: not set.
- `lint` (the full `commands.lint` chain through `run.sh`) passes:
  - `bash -n` and `py_compile` pass.
  - `shellcheck -S warning` (`/usr/bin/shellcheck`) reports 0 findings.
  - `test_allow_coverage.py` (20 OK) and `test_load_budget.py` (8 OK) pass.
  - `migration-check.py` exits 0.
- `git diff --stat 308a279 HEAD` shows only the two named test files. No stray tool changes.

## Doc claims

None added or changed in this pass.

## Invariant check

- Merging stays gated; No owner answer is lost; Rules agree across agents; Plugin paths stay portable; State upgrades are never skipped: all upheld. This pass touches only two test files. Report 7 has the details for the rest of the branch.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds or changes

None.

## Out-of-scope findings

- `test_allow.py:299` now samples `checkout.sh`. It will need the same switch when `checkout.sh` is ported and deleted, as design M7 already says for text assertions on `.sh` names.
- The base has moved two commits (`87df98d`) past the branch's merge base `5351180`. The model's `origin.commit` is `5351180`, which is the base tip this branch was built on.
- From report 7: `run-pass.py`'s `<name> exit N` text for a `lock` call is never printed (`check=False`).

## Verdict
verdict: needs_review
tip: 9ba79e6f0cc2d4b37f1582861b3dde77eafcbb10
