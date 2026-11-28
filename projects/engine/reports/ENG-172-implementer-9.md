# ENG-172 implementer report 9 (Rework 1)

- Ticket: ENG-172 (Bug, high risk), corrective pass for "Rework 1" (review-8, tip b4c24e9)
- Branch: `eng-172-retro-gather-script`, tip `4df4fd02a5ebdd7b99fe4d07ad015a8e317b3791`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-172-retro-gather-script`
- `checkout.sh task ... origin/main` printed `reused ... b4c24e9`. There was no `origin/<branch>` ref, so the own-commit check was skipped as specified. The rebase hazard from report 7 is still open: `CHANGELOG.md` was deleted on main, and this branch edits it.

## Commits this pass

- `2d08331` fix: Kill each retro-gather collector group before reaping it, never after (covers all four Required fixes, plus the new ReapTest)
- `0b56507` test: Keep the retro-gather reap test's collectors blocked past its wait
- `4df4fd0` docs: Say when retro-gather kills a finished source's process group (fixes a header sentence the code change made untrue)

## Required fixes (all ticked in the ticket)

- [x] scripts/retro-gather.sh `run_collectors`: the normal loop now calls `kill_group(pid)` before `os.waitpid(pid, 0)`. It adds the pid to `reaped` right after the reap. The kill, reap, and add run with SIGINT and SIGTERM blocked, so an interrupt can never land between the reap and the add. The `except Interrupted` path kills and waits only on `live`, the children not in `reaped`. New `ReapTest` (two tests) fails if any killpg targets a reaped pid.
- [x] commands/upgrade.md:66: replacement text applied verbatim.
- [x] scripts/retro-gather.sh:51: replacement text applied verbatim.
- [x] scripts/retro-gather.sh:69: replacement text applied verbatim.

## Files touched this pass

- `scripts/retro-gather.sh`: the reap/kill order and the `reaped` set in `run_collectors`; three header text edits.
- `commands/upgrade.md`: the one-sentence replacement.
- `tests/acceptance/test_retro_gather.py`: new `REAP_LOG_HOOK` (a sitecustomize loaded through `PYTHONPATH` that logs fork, killpg, and reap calls in the script's own process) and new `ReapTest`.

## Tests run

- `cd tests/acceptance && timeout 200 python3 -m unittest test_retro_gather` at `4df4fd0`: 25 tests, OK. This is the one acceptance spec file edited. `commands.acceptanceSetup` is empty. I did not run the full `commands.acceptance` suite.
- `python3 -m unittest test_allow_coverage`: 19 tests, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests, OK, 36 skipped (no discord.py).
- Invariant the new tests encode: a collector's process group is never killed after that collector has been reaped, on the normal path or after TERM. A reaped pid can be reused, so a late killpg could hit an unrelated process.

## Pre-existing tests edited

None outside this branch's own `test_retro_gather.py`. Tests from earlier passes were not changed.

## Doc claims

- `scripts/retro-gather.sh` header: "Exit codes (non-zero ones print the reason on stderr and write no manifest; on any of them the caller writes no retro and reports the exit and the reason):". This is verbatim ticket text. The caller rule matches `agents/retro.md` Gather ("On a non-zero exit the agent writes no retro and reports the stderr reason").
- Header (record): "unchanged; 2 usage error; 4 interrupted. On every non-zero exit the caller still commits the Apply stage's edits and tells the owner the reason and that the window did not advance." Verbatim ticket text, matching `pipelines/retro.md` step 4.
- Header: "each source runs in its own process group, killed after the source has written its result (before it is reaped) and on an interrupt." The source is `run_collectors`: `kill_group(pid)` runs after the read loop hits EOF on the child's status pipe and before `os.waitpid`, and again for `live` children in `except Interrupted`.
- `commands/upgrade.md`: "without the `retro-gather.sh` rule the retro agent's `gather` call and the retro pipeline's `record` call each stop for the owner's approval." Verbatim ticket text.
- Code comment in `run_collectors`: "A reaped pid can be reused, so its group is killed before the reap, and the reap is recorded with signals blocked so the interrupt path never kills a reaped pid." It states a hidden constraint and matches the code below it.

## Pinned outputs

None.

## Bug regression at base

Not rerun in this pass. Report 7 records it: `RecordTest.test_record_writes_the_gather_pin_after_a_later_state_commit` (now T:223) errors at base `285e2d2` because the script is absent. The base-behavior mutation (`record` writes `rev-parse HEAD`) fails at the `data == {... "sha": pin}` assertion (now T:235). `record` is unchanged in this pass.

## Mutation checks

- Ran in the `mutate-ENG-172` scratch (`checkout.sh scratch ... mutate-ENG-172 eng-172-retro-gather-script eng-172-retro-gather-script`, at `0b56507`). Provisioning: none needed (stdlib only; no lockfile, codegen, or acceptanceSetup). The task checkout was committed and clean, so nothing was copied in.
- `tree-record.sh` on the task checkout, before creating the scratch and after removing it: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing both times. They match.
- A driver applied one break to `scripts/retro-gather.sh` (S), ran one test, then reset with `git checkout --` and checked `git diff --exit-code`.
- After the `reverse-wait` break, I killed the two leftover fake collectors by their recorded PIDs (drive-cost.py and `sleep 180`). Nothing is left running.
- `0b56507` changed only the sleep lengths in T:581-582. I made that change after the first `reverse-wait` run, where the script finished inside the wait and the test failed at T:600 instead of T:597. All breaks below were then rerun on a fresh scratch.
- `4df4fd0` changes only a header comment.

New and changed items in this pass (T = tests/acceptance/test_retro_gather.py):

| item | break (S function: change) | failing assertion |
|---|---|---|
| T:573 test (claim: killed before its reap; the rejected alternative is reap then kill) | `run_collectors`: `waitpid`, `reaped.add`, then `kill_group` (the old order) | T:578 |
| T:576 assertion | `SOURCES`: drop `("cost", "cost.md")` | T:576 (6 != 7) |
| T:577 assertion | `run_collectors`: no `kill_group` in the normal loop | T:577 |
| T:578 assertion | same as T:573 | T:578 |
| T:580 test (claim: TERM kills no reaped collector) | `except Interrupted`: `live` = every child (the old code) | T:601 |
| T:597 assertion | `run_collectors`: wait on children in reverse order (a collector is never reaped before TERM) | T:597 |
| T:600 assertion | `except Interrupted`: `die(0, ...)` | T:600 |
| T:601 assertion | same as T:580 | T:601 |

Re-checked items whose code (`run_collectors`) this pass changed:

| item | break | failing assertion |
|---|---|---|
| T:484 test / T:495 assertion | `run_collectors`: no `kill_group` in the normal loop | T:495 |
| T:519 test (alternative: kill pid, not group) / T:544 assertion | `except Interrupted`: `os.kill(pid, SIGKILL)` instead of `kill_group` | T:544 |
| T:539 assertion | `except Interrupted`: `die(0, ...)` | T:539 |
| T:453 test (alternative: sequential) / T:458 assertion | `run_collectors`: `os.waitid(P_PID, pid, WEXITED or WNOWAIT)` after each fork | T:458 ("cost never started") |

The other items `mutation-items.sh <checkout> origin/main` prints are tests and assertions from earlier passes, over code this pass did not touch. Their line numbers moved by +32 from `REAP_LOG_HOOK`. Each keeps the break and the failing assertion recorded in ENG-172-implementer-7.md "Mutation checks", with every T line there +32 (for example T:153 is now T:185, and T:191 is now T:223). I did not rerun them in this pass.

## Codegen, build, lint

- codegen and build: not set.
- lint (`bash -n`, `py_compile`, `shellcheck -S warning`, with shellcheck present): clean at `0b56507`. `bash -n` and shellcheck were run again on the script at `4df4fd0`: clean.

## Invariant check

- Rules agree across agents: the script header's exit-code caller rules now match `agents/retro.md` Gather and `pipelines/retro.md` step 4. The upgrade.md missing-rule clause now says the calls stop for approval, the same as the drive-cost clause.
- Merging stays gated: no change.
- Plugin paths stay portable: no change.

## Unverified assumptions added to the ticket

None. The test hook wraps the real `os` calls; it fakes no external behavior.

## Out-of-scope findings

- `scripts/discovery.sh record` reads the base SHA at record time (as reported before; the ticket keeps it out of scope).
- Rebase hazard: `origin/main` deleted `CHANGELOG.md`, and this branch edits it (see report 7).

## Status

needs_review

## Verdict
verdict: needs_review
tip: 4df4fd02a5ebdd7b99fe4d07ad015a8e317b3791
