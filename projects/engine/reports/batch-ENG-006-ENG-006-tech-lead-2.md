# Tech-lead gate: ENG-006 (rerun)

## Decision

No blockers, no untested hotspots. Pushed and opened a draft PR.

- ENG-006: https://github.com/NicholasKChoi/code-factory/pull/38 (draft), branch `eng-006-rewrite-checkout-statements` at 65ccaa3, base `main`

### Merge risk (verbatim)

**medium** - it rewrites `commands/manage.md`'s batch gate, simplify rebase-up, and run-start cleanup, which is the engine's control loop and a contract every agent reads. It is prompt text only, so a revert fully undoes it.

### Review focus (verbatim)

- [`commands/manage.md:738-744`](https://github.com/NicholasKChoi/code-factory/pull/38/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264R738-R744) - if the fork point is taken from the wrong ref, the rebase becomes a no-op. The upper branch then stays off the simplify commit, or the lower branch's commits get replayed as duplicates. - Check that the fork point comes from `merge-base` and is recorded before `checkout.sh fetch`, and that the SHA is written out literally. - pinned by [`tests/acceptance/test_checkout.py`: test_simplify_rebase_up_sequence_keeps_upper_commits](https://github.com/NicholasKChoi/code-factory/pull/38/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR895-R916)
- [`commands/manage.md:462-469`](https://github.com/NicholasKChoi/code-factory/pull/38/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264R462-R469) - this `clean` runs at the start of every run. If it deleted a checkout that still holds work, that work would be lost without notice. - Check that it runs under the lock and before any agent launches, and that kept paths are only logged, never removed by other means. - pinned by `tests/acceptance/test_checkout.py`: test_clean_removes_this_projects_scratch_and_leaves_another_projects_silently, test_task_checkouts_are_judged_by_path_and_graph_rows (script rules, unchanged here)

## Previous hold, resolved

- Blocker (discovery had no `PROJECT_DIR`): `pipelines/discovery.md` step 1 now passes the manager's `PROJECT_DIR`. `agents/discovery.md` lists it as optional, and with none it makes no `checkout.sh` call and reports the skip. `commands/init.md` step 5 and the First runs paragraph say init passes none. The manage.md names table agrees. This matches the owner's Q9 answer.
- Untested hotspot (simplify rebase-up): the brief now takes the fork point from `git merge-base` instead of `rev-parse <lower>`. `SimplifyRebaseUpTest.test_simplify_rebase_up_sequence_keeps_upper_commits` pins it in two rows, plain and with a `checkout.sh task` rerun. The rerun row asserts the lower ref has already moved, which is the case where `rev-parse` would have been wrong. I ran it in the scratch: OK.
- Text slips fixed: common.md's exit-2 example no longer names a task checkout, and the manage.md tech-lead launch names the batch `<first id>-<last id>`.

## Reviewed

- Commit range: `origin/main` (f3db81b)...`eng-006-rewrite-checkout-statements` (65ccaa3), 5 commits (73ac991, 18c9748, d326a76, 7282c01, 65ccaa3). Read in full: the delta since the previous hold (18c9748..65ccaa3). The earlier commits were reviewed in run 1.
- 21 files, +333/-138. Reviewable: +299/-138 (excluding `tests/acceptance/test_checkout.py` +25 and CHANGELOG.md +9). All prompt and doc text plus one acceptance test.
- Stack: one branch, based on `main`, diff contains only this task.
- Invariants: rules agree (discovery input now matches launch; names table matches agents), merging stays gated (no new `gh pr` calls; tech-lead only pusher, rebase only force-pusher), plugin paths portable, no state upgrade needed (no template/field/format change). No security, irreversibility, or concurrency findings.
- Work done in scratch `tech-lead-ENG-006-ENG-006` (`checkout.sh scratch` from `origin/main` with the branch listed), removed after this report.
- Pushed with a plain `git push -u origin eng-006-rewrite-checkout-statements` over SSH. `gh pr edit` failed (Projects classic GraphQL deprecation error), so the body was set with `gh api -X PATCH .../pulls/38 -F body=@file`. Confirmed: draft true, base main, head 65ccaa3.

## Non-blocking notes

- `references/common.md:12` still says to stop when either `FACTORY_DIR` or `PROJECT_DIR` is missing, while `agents/discovery.md:11` makes `PROJECT_DIR` optional. The agent-specific text is explicit, and before this change discovery already ran with `FACTORY_DIR` only. A one-line exception in common.md ("unless your instructions mark it optional") would close the gap.
- `commands/init.md:184` and `commands/manage.md:755` still have overlong lines after the reflow commit. This is cosmetic.
- PR stack marker: no `stackMarker` value is defined in REPO.md or the templates. I used `cf-stack`, matching PR #37.
- `gh pr edit` fails on this repo with the Projects-classic GraphQL error. The `gh api PATCH` fallback works.
