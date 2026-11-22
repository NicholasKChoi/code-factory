# Tech-lead: batch ENG-123-ENG-129

## Decision
No blockers and no untested hotspots. I pushed all three branches and opened three independent draft PRs, all based on `main`. All three are new.

## Opened PRs
The three PRs are independent, so none sits below another.

### ENG-123: https://github.com/NicholasKChoi/code-factory/pull/189
- Base: `main`. Status: new. Pushed head: `cbfe2ff8440b36d0ab18b07651adf89c189fd831`.

## Merge risk
**high** - new automated force-push of open PR branches (an external side effect a revert does not undo), and a new allow rule under `--with-prs`

## Review focus
- [`scripts/rebase.sh:144-207`](https://github.com/NicholasKChoi/code-factory/pull/189/files#diff-f5410281afaafce8468ac3b84a6bb200a4e1e334f659a4422c07066780a1d0aaR144-R207) - if the stack check passes a stack whose PR bases or fork point are wrong, the script replays the wrong commits and force-pushes them over a reviewer's branch - check that every mismatch exits 4 before any push - pinned by [`tests/acceptance/test_rebase.py`: test_base_mismatch_fires_before_any_push](https://github.com/NicholasKChoi/code-factory/pull/189/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR166-R260)
- [`scripts/rebase.sh:209-254`](https://github.com/NicholasKChoi/code-factory/pull/189/files#diff-f5410281afaafce8468ac3b84a6bb200a4e1e334f659a4422c07066780a1d0aaR209-R254) - if verify accepts a replay that gained or lost a commit, the PR silently loses or gains work - check the author, date, and message match, and that a dropped commit must be patch-identical to one on the new parent - pinned by [`tests/acceptance/test_rebase.py`: test_verify_failure_pushes_nothing_from_that_child_up](https://github.com/NicholasKChoi/code-factory/pull/189/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR262-R281) and [test_a_commit_already_on_the_new_parent_is_kept_once](https://github.com/NicholasKChoi/code-factory/pull/189/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR139-R153)
- [`scripts/rebase.sh:263-281`](https://github.com/NicholasKChoi/code-factory/pull/189/files#diff-f5410281afaafce8468ac3b84a6bb200a4e1e334f659a4422c07066780a1d0aaR263-R281) - a lease that is not pinned to the fetched tip would overwrite a fix pushed to a child after the fetch - check that the lease names the step-1 SHA - pinned by [`tests/acceptance/test_rebase.py`: test_lease_rejects_a_child_moved_after_the_fetch](https://github.com/NicholasKChoi/code-factory/pull/189/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR296-R309)

### ENG-128: https://github.com/NicholasKChoi/code-factory/pull/190
- Base: `main`. Status: new. Pushed head: `355914977cf691df0b83e145a696fdd5b36f9126`.

## Merge risk
**high** - a state migration (010) adds `questionBot` to every project's `PROJECT.md`, which a revert does not undo, and `start` gains a new exit code (4) that its callers branch on

## Review focus
- [`scripts/question-bot.sh:134-147`](https://github.com/NicholasKChoi/code-factory/pull/190/files#diff-0bd4c7a7951b681d8af0456e062c364fc53d275a12567191dff6a04f36039c16R134-R147) - if the probe misjudges a reachable manager as unreachable, every manager pass stops restarting the bot and files a handoff instead, so board questions stop reaching Discord - check the `show-environment` probe and the enabled/disabled split - pinned by [`tests/acceptance/test_question_bot_service.py`: test_no_bot_running_exits_4_and_starts_nothing](https://github.com/NicholasKChoi/code-factory/pull/190/files#diff-81fb829f617175c97b483524184e11a3102995acac19238205996521782cb5e4R88-R95) and [test_enabled_unit_restarts_through_systemctl](https://github.com/NicholasKChoi/code-factory/pull/190/files#diff-81fb829f617175c97b483524184e11a3102995acac19238205996521782cb5e4R130-R136)
- [`migrations/010-question-bot-mode.sh:28-62`](https://github.com/NicholasKChoi/code-factory/pull/190/files#diff-2462ae5a93306f6c21244228be4e683f11f44f2e72a69b3a174c4d7bb0c88feaR28-R62) - a wrong insert index would put the field inside another field's comment block or outside the front matter, in every user's `PROJECT.md` - check the anchors and the continuation-comment skip - pinned by [`tests/acceptance/test_question_bot_mode_migration.py`: test_inserts_after_each_anchor](https://github.com/NicholasKChoi/code-factory/pull/190/files#diff-147169c56a31eef83870e468481174bde849ad264c48eb7d1282a61094bbb2caR49-R65)
- [`scripts/question-bot.sh:104-109`](https://github.com/NicholasKChoi/code-factory/pull/190/files#diff-0bd4c7a7951b681d8af0456e062c364fc53d275a12567191dff6a04f36039c16R104-R109) - a too-loose match would read `manual` from outside the front matter or from a comment, so the bot would never start - check that only a front-matter `questionBot: manual` line matches - pinned by [`tests/acceptance/test_question_bot_service.py`: test_not_manual_starts](https://github.com/NicholasKChoi/code-factory/pull/190/files#diff-81fb829f617175c97b483524184e11a3102995acac19238205996521782cb5e4R158-R175)

### ENG-129: https://github.com/NicholasKChoi/code-factory/pull/191
- Base: `main`. Status: new. Pushed head: `471aacf973a9957474cc4242e29c7c1e561c3adb`.

## Merge risk
**medium** - changes the report contract between the implementer and review (a cross-agent contract), backward-compatible with the old per-test record, and a revert undoes it

## Review focus
No hotspots: prose-only gate rule. A misread record bounces a ticket to rework at review and never reaches shipped code, and a revert fully restores the old rule.

## What I reviewed
- ENG-123: `origin/main...cbfe2ff`, 3 commits, 12 files. Reviewable change is +395/-39 LoC without tests. I read `scripts/rebase.sh`, `scripts/allow.sh`, `tests/acceptance/test_rebase.py`, the Rebases and Batch gate sections of `commands/manage.md`, and `agents/rebase.md`, `agents/tech-lead.md`, `commands/init.md`, `commands/upgrade.md`, `docs/guide.md`, and `README.md`.
- ENG-128: `origin/main...3559149`, 2 commits, 11 files. Reviewable change is +127/-13 LoC without tests. I read `scripts/question-bot.sh`, `migrations/010-question-bot-mode.sh`, both templates, the manage.md Bot step, `docs/guide.md`, and the new and changed acceptance tests. I also checked the other callers of `question-bot.sh start` (`commands/drive.md`, `commands/file.md`, `scripts/control.py`).
- ENG-129: `origin/main...471aacf`, 3 commits, 4 files, +45/-17 LoC, prose only.
- Stack check: each branch's diff against `main` holds only its own task's commits. There are no base-only branches and no stacking.
- Issues: #174, #177, and #181 are each named by exactly one ticket in `tickets/`, so each PR carries `Fixes`. ENG-129 depends on ENG-125, which is integrated (PR #186 merged), so its stack footer lists only #191.

## Non-blocking notes
- All three PRs add a line at the top of `CHANGELOG.md` `## Unreleased`. ENG-123 and ENG-128 both edit `commands/manage.md` and `docs/guide.md` in different sections. Whichever merges second will need a trivial rebase.
- ENG-123: on the `--merged` path, the fork-point check is skipped by design. That path relies on the manager passing the exact `merged #<n> at <pin>` pin. A wrong pin would replay the merged parent's commits, and verify would accept them as the child's own. The pin is a deterministic `merge.sh` output, so no producer of a wrong pin exists today.
- ENG-123: the `gh pr list` filter is `author:<prAuthor>`, so a PR by another author based on a stack branch goes unseen by the unlisted-PR check. The old rebase agent used the same filter.
- ENG-123: the scratch for the Auto-merge path is named `rebase-main`. The manage.md checkout table says `rebase-<bottom branch>`. Cosmetic.
- ENG-128: `commands/drive.md` and `commands/file.md` call `start` without `--respect-manual`, so a manual project's owner-run commands still start the bot (intended). Their failure path ("show its message, then stdout") also surfaces the exit-4 `normal-shell:` command, which is on stdout.
- I put the attribution line before the `cf-stack` marker, so the stack footer stays last in each body.

## Cleanup
Scratch `tech-lead-ENG-123-ENG-129` removed after this report (see final summary).
