# ENG-123 implementer (report 7)

**Status: needs_review**

- Ticket: ENG-123 (Chore, risk high, Milestone none: no design doc to load)
- Branch: `eng-123-rebase-script-agent-on-conflict`, base `origin/main` (9920532)
- Tip: `ec47fc8ed381508707a37e2df278088a2f8edb2e` (2 commits: be62a01 the change, ec47fc8 test assertion order)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-123-rebase-script-agent-on-conflict`
- Checkout call: `checkout.sh task` printed `reused ... 9920532`. The checkout had no `origin/<branch>` before the call, so the pre-call record and own-commit check were skipped (common.md Checkouts, Skips). There were no prior commits on the branch.

## Files touched

- `scripts/rebase.sh` (new): the stack rebase script. Its header states usage, inputs, steps, stdout lines, and exit codes.
- `tests/acceptance/test_rebase.py` (new): 11 tests covering every acceptance criterion about the script.
- `scripts/allow.sh`: adds the `rebase.sh` rule under `--with-prs` and updates the header flag text.
- `tests/acceptance/test_allow_coverage.py`: the allow rule-list test gains the `rebase.sh` rule, the same way it treats `push.sh`.
- `commands/manage.md`:
  - Rewrote Rebases: the script call, per-caller inputs, the skip cases, recording tips, and launches by exit code.
  - Updated the cross-references: scratch table row, Batch gate headSha recording, Recorded PR head, Auto-merge exit 0, the `--with-prs` denial paragraph, and babysit FIXED.
- `agents/rebase.md`: new description and Inputs (conflict, base mismatch, whole stack, bookkeeping launches). The Cascade now replays from the parent's old tip instead of using `git cherry`. Bookkeeping is unchanged.
- `agents/tech-lead.md`: the force-push sentence and the cascade sentence now name the rebase step (the script or the agent).
- `commands/init.md`: the `--with-prs` bullet gains `rebase.sh`.
- `commands/upgrade.md`: the lookup list, the `--with-prs` flag rule, the broad-rule sentence, and the what-each-rule-costs text gain `rebase.sh`.
- `docs/guide.md`: the PR flow row (including its script list) and the rebase agent row.
- `README.md`: the line about keeping PR stacks current.
- `CHANGELOG.md`: one Unreleased entry. I reread it against the whole branch diff.
- Ticket (state, not branch): added one Unverified assumption (below).

## Script contract (manage.md cites these)

- **Usage**: `rebase.sh <project-dir> <parent> <old-tip> [--merged <merged>] <child>...`
- **Exit codes**:
  - 0: every child rebased, verified, and pushed
  - 1: other failure
  - 2: usage error
  - 3: conflict
  - 4: base mismatch
- **Stdout lines**:
  - `pushed <child> <sha> from <old>`, printed after each push
  - `<outcome> <child>: <cause>; unprocessed above: <children>|none`, where outcome is `failed`, `conflict`, or `base-mismatch`
  - `cleanup: <text>` when the scratch could not be removed
- **Addition beyond the ticket's Output line**: ` from <old>` on each pushed line, the child's step-1 `origin/<child>`. The agent needs it on a conflict launch as the stopped child's old parent tip, because by then the script has already moved `origin/<child below>`. The manager records only `<sha>`.
- **Scratch name**: `rebase-<parent>`, with characters outside `[A-Za-z0-9._-]` turned into `-`.
- **Fetch fallback**: when `checkout.sh` warns `using the last-fetched refs`, the script treats it as the fetch failure (exit 1).
- **Verify**: it matches the replayed commits to the child's own commits by author name, author email, author date, and message, in order. A missing own commit is accepted only when it is patch-identical to a commit in `origin/<child>..<new parent tip>`.
- **Conflict detection**: a rebase still in progress with unmerged paths. It does not depend on git's `CONFLICT` wording, which is only used for the cause text when present.

## Tests run

- `tests/acceptance/test_rebase.py`, the acceptance spec I added.
  - Command, from `tests/acceptance`: `timeout 300 python3 -m unittest test_rebase` (single-file invocation derived from `commands.acceptance`; `acceptanceSetup` is empty).
  - Result: 11 tests, all pass, about 11.5 s.
  - Invariants encoded:
    - every check runs before any push;
    - replay goes onto the new parent tip from the old tip;
    - parents are pushed before children;
    - verify runs before push;
    - the lease is the step-1 fetch;
    - the run stops at the first failure;
    - the scratch is removed on every exit;
    - usage errors make no gh call and no checkout.
- `test_allow_coverage` and `test_fetch_wording` (run alone, since I edited prompt files): 17 tests, pass.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 114 run, OK, 37 skipped (discord.py is not installed locally, a known tooling gap).
- I did not run the full `commands.acceptance` suite; that run belongs to acceptance-test.

## Pre-existing tests edited

- `tests/acceptance/test_allow_coverage.py`, the test `test_base_rules_cover_the_prompt_scripts_and_push_needs_with_prs`:
  - Renamed it to `..._push_and_rebase_need_with_prs`.
  - Added three lines: a `rebase.sh` call must give one problem under the base rules and none under `--with-prs`.
  - Kept every existing assertion, including `len(calls) == 7`.
  - Allowed by the ticket's Scope: "a test of the rule lists gets the new rule the way it already treats `push.sh` under `--with-prs`".

## Doc claims (each checked against code)

- **`scripts/allow.sh` header**: "rebase.sh, which rebases and force-pushes the open PR branches of a stack". True by `scripts/rebase.sh` (push with `--force-with-lease`) and `allow.sh` line 70, the `--with-prs` group.
- **`commands/init.md`**: "`rebase.sh`, which rebases and force-pushes the open PRs of a stack". Same source.
- **`commands/upgrade.md`**:
  - "`rebase.sh` force-pushes the open PRs of a stack": same source.
  - "without the `rebase.sh` rule the manager's stack rebase is denied": true because the manage.md Rebases call is a `bash "${CLAUDE_PLUGIN_ROOT}/scripts/rebase.sh"` call.
- **`commands/manage.md` Rebases**:
  - The exit codes 0/1/2/3/4 and the line forms match the `rebase.sh` header and the code (`stop` calls, `echo "pushed ..."`).
  - "each push bounded at 30 s": true by the `scripts/push.sh` default `CODE_FACTORY_PUSH_TIMEOUT`.
  - "4 (base mismatch, nothing pushed)": true because every `stop base-mismatch` call comes before the replay loop.
  - "its scratch is gone before the agent makes its own": true because the EXIT trap `cleanup` runs `checkout.sh remove` before the script returns. If the remove fails, a `cleanup:` line is printed.
- **`commands/manage.md` scratch table row**: "`rebase.sh`, which makes and removes the same scratch before any agent launch". The name is `rebase-<parent>` (sanitized), made from `origin/<parent>`.
- **`agents/rebase.md`**:
  - The `pushed ... from <old>` and last-line forms match the script.
  - "base mismatch (exit 4): nothing was pushed": same as above.
  - "the children below `<child>` are pushed" on exit 3: true by the loop order (print happens after each push; the conflict stops before that child's push).
- **`agents/tech-lead.md`**: "only the rebase step force-pushes ..., through `${CLAUDE_PLUGIN_ROOT}/scripts/rebase.sh` or the rebase agent". I checked by grep that `babysitter.md`, `debugger.md`, and the pipelines push without force.
- **`docs/guide.md` and `README.md`**: describe the agent's launch cases as manage.md Rebases defines them.
- **`CHANGELOG.md`**: each clause maps to the script's checks and its exit-code distinction, the manage.md launch rules, and `allow.sh`.

## Pinned outputs

None. No value is pinned from an engine.

## Bug regression

Not applicable (Chore).

## Mutation checks

- **Where**: all checks ran in the scratch `mutate-ENG-123`, made with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-123 <branch> <branch>` at ec47fc8. The task checkout was clean and committed, so nothing needed copying.
- **Provisioning**: none needed. There are no dependencies, `codegen` is empty, and `acceptanceSetup` is empty.
- **Baseline**: before any break, `test_rebase` and `test_allow_coverage` passed in the scratch.
- **Before/after record of the task checkout**: status empty both times; tracked-diff hash `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` both times. They match.
- **Reset**: the runner (`/tmp/eng123-scratch/mutate.py`) made each break, ran that one test, checked that it failed on the named assertion (and, for table tests, under the named row), then ran `git checkout -- <file>` and `git diff --exit-code`. Every reset came back clean, so breaks never stacked.
- **Cleanup**: the scratch was removed (`removed .../mutate-ENG-123`).
- **Result**: 63 breaks, 0 misses in the final runs. One break was rewritten and rerun: the first version of `conflict-resolved-by-script` was a faulty break of my own, not a gap in the test.

Each line below is break, then the assertion that failed. All breaks are in `scripts/rebase.sh` unless the test is `test_allow_coverage`.

- **test_clean_stack_lands_each_child...**
  - replay `--onto` the old tip (line 266): `returncode, OK`
  - push `${tips[i]}` instead of HEAD (line 276): `is_ancestor(a2, B)`
  - drop `new=$head` (line 279; C replayed onto the parent): `is_ancestor(B, C)`
  - push `HEAD^`: `subjects(a2..B)`
  - push `HEAD^` only for upper children: `subjects(B..C)`
  - print the old tip as the sha (line 278): the stdout lines assertion
  - print `from $new`: the stdout lines assertion
- **test_a_sibling_pr_on_the_parent_is_not_a_mismatch**
  - parent-based PRs treated as unlisted (line 167): `returncode, OK`
- **test_squash_merged_parent... (rows A and main)**
  - `lowest = {parent}` (line 159): row `[A]`, returncode
  - `lowest = {merged or parent}`: row `[main]`, returncode
  - Stated choice: the replay base taken from `git cherry` (the commit below the first `+`, used for both the replay and verify) is the rejected alternative. It fails `returncode, OK`: verify rejects the merged parent's commits that git dropped as empty.
  - push `HEAD^`: `subjects(main..B)`
  - push `HEAD^` for upper children: `subjects(B..C)`
  - push the original tip: `is_ancestor(main, B)`
- **test_a_commit_already_on_the_new_parent_is_kept_once**
  - verify treats every drop as lost (line 250): `returncode, OK`
  - push the original tip: `is_ancestor(A, B)`
  - `--reapply-cherry-picks --empty=keep`, the duplicate alternative: `subjects(A..B)`
  - I replaced the original count assertion before the checks, because no break could fail it once `subjects(A..B)` held.
- **test_conflict_aborts...**
  - `rebase -X theirs`, the alternative where the script resolves the conflict: C and D unchanged
  - push the original tip: `is_ancestor(a2, B)`
  - flip unmerged detection (line 267): `returncode, CONFLICT`
  - print the old tip: first-line assertion
  - `above=${children[*]:i}` (line 104): the last-line regex
- **test_base_mismatch_fires_before_any_push (9 rows)**
  - PR rules evaluated after the replay loop (the check-after-push alternative): row `[wrong_base]`, `refs(), before`
  - base rule off: `[wrong_base]`, returncode
  - a child with no PR skipped: `[no_pr]`
  - ancestor rule off (line 195): `[old_parent_not_ancestor]`
  - `n >= 0` (line 197): `[no_own_commits]`
  - lower-unlisted rule off (line 170): `[unlisted_on_lower]`
  - top-unlisted rule off: `[unlisted_on_top]`
  - fork-point rule off (line 204): `[stale_old_tip_below_fork_point]` and `[old_tip_not_on_new_parent]`
  - equal-tip rule off (line 202): `[old_tip_is_new_parent_tip]`
  - cause emptied (line 176): `[wrong_base]`, the stdout regex
- **test_verify_failure...**
  - verify accepts an extra commit (line 244): C and D unchanged
  - verify moved after push (the push-before-verify alternative): C and D unchanged
  - verify stop uses code 3: `returncode, FAILED`
  - push the original tip: `is_ancestor(a2, B)`
  - print the old tip: first line
  - `verify:` prefix dropped: the last-line regex
  - `above` slice from `i`: the `endswith` assertion
- **test_rejected_push...**
  - a push failure continues to the next child, exit 1 at the end: C and D unchanged
  - a push failure ignored: C and D unchanged
  - push stop uses code 4: `returncode, FAILED`
  - `push:` prefix dropped: the last-line regex
- **test_lease...** (stated choice: the lease is the step-1 fetch)
  - plain `--force`: `subjects(B..C)[-1] == "moved"`
  - refetch, then a bare `--force-with-lease=<child>`, the rejected alternative: same assertion
  - push stop uses code 4: returncode
  - `push:` prefix dropped: regex
- **test_scratch_checkout_is_removed_on_every_exit (7 rows)**
  - For each row, a break that keeps the scratch (`trap - EXIT`) only on that exit (success `exit 0`; code 3; code 4; cause `verify:*`; cause `*declined*`; cause `*stale*`; cause `gh pr list:*`). Each fails only its own row (`[clean]` to `[gh_fails]`) on `assertFalse(exists(scratch))`.
  - `return 0` before `checkout.sh remove`: same assertion
  - the gh failure stops with code 4: `[gh_fails]`, `returncode, code`
- **test_repo_md_gaps... (4 rows)**
  - REPO.md existence check removed (line 89): `[no REPO.md]`, `assertIn(message, stderr)`
  - host, repo, and prAuthor each dropped from the check loop (line 92): its own row, `returncode, USAGE`
  - a gh call before validation: `assertFalse(exists(calls))`
  - a scratch checkout before validation: `[empty host]`, the worktree-root assertion
- **test_allow_coverage rule-list test**
  - `rebase.sh` rule moved into the always group: `len(problems(rebase, base)) == 1`
  - rule removed: `problems(rebase, prs) == []`

**Not covered by a test**: the `git rebase --abort` before removal on a conflict exit. The scratch is deleted whole, so a stopped rebase is not observable once the remove succeeds. The abort matters only when the remove fails, and no test forces that.

## Codegen, build, lint

- codegen and build: empty in REPO.md, so not run.
- lint (`commands.lint` through run.sh: bash -n, py_compile, and shellcheck -S warning, all present): clean.
- `git diff --stat origin/main`: only the 12 files above. No stray tool changes.

## Invariant check

- **Merging stays gated**: upheld. `rebase.sh` calls `gh pr list` only; it has no `pr create`, `ready`, `merge`, or base edit. Pushes go through `push.sh` with a lease.
- **Rules agree across agents**: upheld. These files now say the same thing about the rebase step, who force-pushes, and the `--with-prs` rule set: `commands/manage.md`, `agents/rebase.md`, `agents/tech-lead.md`, `commands/init.md`, `commands/upgrade.md`, `docs/guide.md`, and `README.md`. A grep of `commands`, `agents`, `pipelines`, `references`, `docs`, and `README.md` for "rebase agent", "code-factory:rebase", "only agent that", and "force-push" found no stale statement.
- **Plugin paths stay portable**: upheld. Calls use `${CLAUDE_PLUGIN_ROOT}/scripts/rebase.sh` in manage.md, rebase.md, and tech-lead.md. init.md and upgrade.md name it bare (`rebase.sh`) like their neighbouring `push.sh` and `pr.sh` names, not as a path. `test_every_prompt_call_is_allowed_or_exempt` passes.
- **LESSONS**:
  - Fail-closed destructive steps: every check before the force push stops on its command failing. `merge-base` statuses above 1 are failures; a failed `merge-base` for the fork point is a mismatch.
  - Script contract stated, including the allow group.
  - Acceptance tests avoid git wording: conflict detection uses unmerged paths, and the test's conflict regex matches only the file name.
  - No shared state under TMPDIR: the gh stderr file is a per-process `mktemp`.

## Unverified assumptions added to the ticket

- `gh pr list --repo <host>/<owner>/<repo>` accepts the host-qualified form, as `scripts/merge.sh` already relies on. Fake: the gh stub ignores `--repo`.

## Out-of-scope findings

None.

## Notes for review

- The manager's exit dispatch is prose, checked by reading. The ticket accepts this.
- The manage.md Bash timeout is stated as 600000 ms, as spec-gate report 6 suggested.
- An exit-2 (usage) result goes under Needs you like exit 1. The ticket did not specify this case.
