# Tech-lead: batch ENG-278-ENG-305

## Decision

No blockers and no untested hotspots. All five members are standalone tasks based on `main`, with no stacking. I opened five draft PRs.

## Opened PRs (bottom to top)

### ENG-278: https://github.com/NicholasKChoi/code-factory/pull/372
- base `main`, new, head `91e9df27dc8f562c9e20c9fcf3173ce29fd1485b`

## Merge risk
**medium** - a manager-facing CLI path changes (`stale-body.sh` to `stale-body.py`, with its allow rule); backward-compatible through the resolver, and a revert undoes it.

## Review focus
No hotspots: the decision logic is byte-identical to the old heredoc (diffed), and the rewritten argument checks are driven through every model transition against both the old and new script.

### ENG-280: https://github.com/NicholasKChoi/code-factory/pull/373
- base `main`, new, head `5ac6142ea3698d041abcc6809cbc724bd422bb0c`

## Merge risk
**medium** - the Auto-merge CLI path changes (`merge.sh` to `merge.py`, with its `--with-merge` allow rule) and stderr prefixes read `merge.py`; backward-compatible through the resolver, and a revert undoes it.

## Review focus
- [`scripts/merge.py:258-296`](https://github.com/NicholasKChoi/code-factory/pull/373/files#diff-b6cb350d264d54cfbd2879f01c2b7a941d5683e4cf43dffc0c8606340982d551R258-R296) - a slip in the base-branch check or the pin would merge a stacked child into its parent's branch, or merge a head no check judged - check the base read and comparison come before `gh pr ready`, and that `--match-head-commit` carries the pin - pinned by [`tests/acceptance/test_merge.py`: test_a_pr_not_based_on_base_branch_is_declined_before_ready](https://github.com/NicholasKChoi/code-factory/pull/373/files#diff-cd9e05b14e121aabd1d3382a974508c7a7e3ad27997866cd1cdaa81e427b4a86R146-R170) and [test_merges_at_the_pin_with_subject_and_body_as_single_arguments](https://github.com/NicholasKChoi/code-factory/pull/373/files#diff-cd9e05b14e121aabd1d3382a974508c7a7e3ad27997866cd1cdaa81e427b4a86R55-R66)

### ENG-285: https://github.com/NicholasKChoi/code-factory/pull/374
- base `main`, new, head `e22e77cca13be6390a0ca12998e00f32ea7a0453`

## Merge risk
**medium** - a CLI path the Rebases step calls changes (`babysit-start.sh` to `babysit-start.py`, with its allow rule); backward-compatible through the resolver, and a revert undoes it.

## Review focus
No hotspots: a read-only decision ported line for line, and the model test drives every transition, each exit included, against both the old and new script.

### ENG-292: https://github.com/NicholasKChoi/code-factory/pull/375
- base `main`, new, head `41aa0588fef3be66a8bc33f5fd16ef03c8d4f5b8`

## Merge risk
**medium** - the hook command a drive loop registers for every pass changes from the `.sh` to the `.py`; it still fails open, and a revert undoes it.

## Review focus
No hotspots: the decision is ported line for line, the guard allows on any error, and the model test drives every transition against both the old and new script.

### ENG-305: https://github.com/NicholasKChoi/code-factory/pull/376
- base `main`, new, head `9b389c83ace1a3f70a46b667a89561cf89ad832f`

## Merge risk
**high** - a revert does not undo it: the first start after merge rewrites the owner's installed systemd unit to run `question-bot.py`, which a revert deletes, and the old script does not rewrite the unit back (the service then dies on its next restart until `install-service` is rerun). It also changes how the lock is held across the wrapper, its bot child, and `run`'s exec.

## Review focus
- [`scripts/question-bot.py:359-398`](https://github.com/NicholasKChoi/code-factory/pull/376/files#diff-30f00d6653241a1b051929d51741fa686c5388969eab1e010e8739c9b12ac685R359-R398) - a wrong match rewrites a unit it should leave alone (another plugin's), or misses a stale one so the service dies on its next restart; a rewrite left in place after a failed reload reads as current while systemd keeps the dead `ExecStart` - check the resolved-path match, the PATH carried from the old unit, and the restore on a failed `daemon-reload` - pinned by [`tests/acceptance/test_question_bot_unit.py`: test_a_stale_unit_is_rewritten_and_reloaded_before_the_restart_once](https://github.com/NicholasKChoi/code-factory/pull/376/files#diff-81a819de005894a46055e90ff1810679c33e664b5bf64574c69e3b444d68d990R65-R88) and [test_a_failed_reload_puts_the_stale_unit_back_and_the_next_start_retries](https://github.com/NicholasKChoi/code-factory/pull/376/files#diff-81a819de005894a46055e90ff1810679c33e664b5bf64574c69e3b444d68d990R244-R257)
- [`scripts/question-bot.py:74-101`](https://github.com/NicholasKChoi/code-factory/pull/376/files#diff-30f00d6653241a1b051929d51741fa686c5388969eab1e010e8739c9b12ac685R74-R101) and [`401-418`](https://github.com/NicholasKChoi/code-factory/pull/376/files#diff-30f00d6653241a1b051929d51741fa686c5388969eab1e010e8739c9b12ac685R401-R418) - if the lock descriptor does not reach the bot child, a bot whose wrapper died frees the lock and a second bot starts, double-posting and racing board writes - check `pass_fds` on both the wrapper launch and the bot call, and the held/lost hand-back - pinned by [`tests/acceptance/test_question_bot_wrapper.py`: test_a_bot_whose_wrapper_was_killed_keeps_the_lock](https://github.com/NicholasKChoi/code-factory/pull/376/files#diff-cc7c83ba7c39dc311ce029f2cecb748af28398a7a225b53d607f4ee24c93b251R106-R119)
- [`scripts/question-bot.py:492-518`](https://github.com/NicholasKChoi/code-factory/pull/376/files#diff-30f00d6653241a1b051929d51741fa686c5388969eab1e010e8739c9b12ac685R492-R518) - the systemd `run` path: if the lock is not inheritable across `execv`, the service's bot runs without the lock and a session's start launches a second one - check `set_inheritable` before the exec and that `bot.pid` is this pid (systemd's MainPID) - pinned by [`tests/acceptance/test_question_bot_wrapper.py`: test_a_bot_started_by_run_keeps_the_lock](https://github.com/NicholasKChoi/code-factory/pull/376/files#diff-cc7c83ba7c39dc311ce029f2cecb748af28398a7a225b53d607f4ee24c93b251R94-R104)

## What I reviewed

Scratch `tech-lead-ENG-278-ENG-305`, base `origin/main` at `f04bd5d`. Each member was diffed as `origin/main...<branch>`:
- ENG-278 `7da899d..91e9df2` (5 commits), 16 files, +107/-87 non-test LoC. The old heredoc and the new `stale-body.py` body diff as identical; the argument checks map one to one onto the old `case` block.
- ENG-280 `424c6c1..5ac6142` (2 commits), 25 files, +369/-268 non-test LoC. I compared `merge.py` with `merge.sh` path by path: argument checks and their order, the hand-offs, decline's exit 0, and `run`'s prepare, base check, ready, pinned merge, and clean. Printed commands go through `plugin.printed`.
- ENG-285 `e22e77c` (1 commit), 9 files, +222/-159 non-test LoC. The parse, `babysit:` read, skip rules, graph and checkpoint reads, and exits match the old script.
- ENG-292 `41aa058` (1 commit), 10 files, +99/-77 non-test LoC. The agent set, both over tests, the field splits, and fail-open behavior match. `drive-loop.sh` still resolves the hook through `plugin.py`.
- ENG-305 `a6ccb2b..9b389c8` (9 commits), 22 files, +706/-374 non-test LoC. I read the whole `question-bot.py` against the old script: lock and wrapper, killpg TERM, signature, registry rewrite, the start branch order, `run`'s exec with an inheritable lock, install and uninstall, status, forget, and the stale-unit rewrite against design M7 rows 217-220.

Checked against the invariants. Merging stays gated: no new `gh pr ready` or `gh pr merge` path. No owner answer is lost: `bot/run.py` changes only in comments, and stop and wrapper semantics are kept. Plugin paths stay portable: call lines use `${CLAUDE_PLUGIN_ROOT}`. Rules agree across agents: no `.sh` call line is left on any branch for its own script. There is no state format change, so no migration is needed. PROJECT.md has no open questions.

Stack check: each branch holds only its own commits on top of `origin/main`. No PR existed for any branch, and no dependency or dependent has an open PR, so each stack footer lists only its own PR.

## Non-blocking notes

- Merge-order conflicts between ENG-278 (#372) and ENG-280 (#373). Both edit the same lines of `commands/manage.md` (around 349-352), `references/manage/prs.md` (Stale PR body bullets), and `scripts/automerge.py`'s docstring. ENG-278 also edits the `scripts/merge.sh` header, which ENG-280 deletes (a modify/delete conflict). Whichever merges second needs a rebase. After both merge, the `merge.py` header (lines 14, 26, 31) still says `stale-body.sh check`, because the new file does not conflict. This only affects docs: runtime goes through `plugin.script_cmd`. `commands/upgrade.md` cost lines are edited next to each other by all five PRs, so expect mechanical rebases.
- ENG-305: until the first start after the pull rewrites the unit, a systemd restart (a crash, the nightly shutdown, or an owner `systemctl --user restart`) runs the deleted `.sh` and fails. In sandboxed sessions the rewrite exits 4 with the `install-service` command, so the owner may need to run `python3 scripts/question-bot.py install-service` once from a normal shell. The design accepts this (M7 design, `question-bot` systemd unit rows).
- ENG-280 `hand_off` uses `os.execv`, which needs an absolute program. `plugin.script_cmd` returns the bare `bash` only for a `.sh`-only callee, and `automerge` and `refresh` are `.py`, so no producer reaches that case today.

## Verdict
verdict: OPENED
pr: ENG-278 372 91e9df27dc8f562c9e20c9fcf3173ce29fd1485b new
pr: ENG-280 373 5ac6142ea3698d041abcc6809cbc724bd422bb0c new
pr: ENG-285 374 e22e77cca13be6390a0ca12998e00f32ea7a0453 new
pr: ENG-292 375 41aa0588fef3be66a8bc33f5fd16ef03c8d4f5b8 new
pr: ENG-305 376 9b389c83ace1a3f70a46b667a89561cf89ad832f new
