# ENG-143 implementer report

- Ticket: ENG-143 (Bug, high risk), first pass
- Branch: eng-143-rebase-open-pr-onto-base
- Tip: 95031ff (one commit on 3af2768)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-143-rebase-open-pr-onto-base
- Base note: the checkout was created from origin/main at 3af2768. origin/main has since moved to 0935cf6 ("Remove the bot's hourly discovery loop": bot/, docs/guide.md, pipelines/discovery.md, CHANGELOG.md). That commit touches docs/guide.md and CHANGELOG.md but not the lines this branch changes. The branch is not rebased onto it.
- The checkout was new, so the own-commit check was skipped (common.md Skips).

## Files touched

- scripts/rebase.sh: adds the fork form `<parent> fork --expect <tip> <child>`, with its usage errors, the fork-form checks (mergeStateStatus DIRTY/BEHIND, exactly one graph row through `graph.sh list` with milestone none and status in_review, the `--expect` tip equal to the fetched origin/<child>, and `fork` resolved to the merge base), and an updated header and usage text.
- scripts/checkout.sh: `decide_reconcile` resets when the local tip equals the pre-fetch origin tip and origin has diverged. The `task` header now describes this case.
- commands/manage.md: pass-context paragraph; Backlog intake "0.1 to 0.5"; 0.2 reads mergeStateStatus; 0.4 holds lastBaseSha on UNKNOWN; new 0.5 Behind PRs; Open-PR pass step 1 runs 0.1 to 0.5; Rework in place `(rebase)` kind; Batch gate Sync adds the new reset case; Rebases (opening sentence, second form, base-behind caller with the `--expect` source, its own exit handling, no gate re-run, aborted-branches line).
- commands/init.md, commands/upgrade.md, scripts/allow.sh, scripts/pass-context.sh, README.md, docs/guide.md: stack-only statements now also name the base-behind caller.
- CHANGELOG.md: Unreleased entry.
- tests/acceptance/test_rebase.py: new `ForkTest` class. `move_on_list` moved from `RebaseTest` to `RebaseCase` so both classes can use it; its body is unchanged.
- tests/acceptance/test_checkout.py: two new RepeatTest cases and a helper.

## Tests run

- `python3 -m unittest test_rebase` (tests/acceptance): 20 passed (11 existing, 9 new). The existing stack cases are untouched and pass.
- `python3 -m unittest test_checkout`: 168 passed before the assertion tightening. After it, `test_rebase` plus `test_checkout.RepeatTest` gave 57 passed. Every existing case passes unchanged, so no pre-existing test depended on the old guard stop.
- `test_allow_coverage`, `test_pass_context`, `test_fetch_wording`: 37 passed (they read prose and script calls that changed).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 114 run, OK, 37 skipped (discord.py is not installed locally).
- Single-file commands, from tests/acceptance: `timeout 500 python3 -m unittest test_rebase` and `timeout 580 python3 -m unittest test_checkout`. Both pass.

What the tests encode:
- Fork form: a behind PR ends as exactly its own commits on the new base tip, plus the `pushed` line.
- Only an in_review, milestone-none row with a PR reading DIRTY or BEHIND is pushed. awaiting_merge, a milestone row, no row, CLEAN, UNKNOWN and DRAFT each exit 4 and leave origin unchanged.
- `--expect` mismatch: exit 4, nothing pushed.
- The lease is kept: exit 1, and the moved tip survives.
- A branch already on the base tip: exit 4.
- A conflict: exit 3, nothing pushed, scratch removed.
- The scratch is removed on every exit (clean, conflict, mismatch, lease, unreadable graph).
- An unreadable graph: exit 1 before any push.
- Usage table: exit 2 with no gh call and no checkout.
- checkout: a rewritten origin is taken when there is no commit since the last fetch, and still stops at the guard when there is a local commit above it.

## Pre-existing tests edited

None. (`move_on_list` was relocated within test_rebase.py; its body and every existing assertion are unchanged.)

## Bug regression at base

- Base: a `regress-ENG-143` scratch at origin/main 0935cf6 (base behavior identical to 3af2768 for these files). Command, from tests/acceptance: `timeout 300 python3 -m unittest test_rebase.ForkTest.test_behind_pr_lands_its_own_commits_on_the_new_base test_checkout.RepeatTest.test_origin_rewritten_with_no_commit_since_the_last_fetch_resets_to_it test_checkout.RepeatTest.test_origin_rewritten_under_a_local_commit_still_stops_at_the_guard`
- Results:
  - `test_behind_pr_lands_its_own_commits_on_the_new_base` FAILED: `AssertionError: 2 != 0 : rebase.sh: bad branch name: '--expect'` (a usage error at the base).
  - `test_origin_rewritten_with_no_commit_since_the_last_fetch_resets_to_it` FAILED: `AssertionError: 4 != 0 : checkout.sh: eng-1 in ...: its local-only commits are not all above the origin tip this checkout last fetched (...); not replayed`.
  - The local-commit guard case passed at the base, as intended, because it pins unchanged behavior.
- The scratch was removed.

## Mutation checks

All checks ran in the `mutate-ENG-143` scratch, made with `checkout.sh scratch ... mutate-ENG-143 eng-143-rebase-open-pr-onto-base eng-143-rebase-open-pr-onto-base` at ab96861 (pre-squash, the same tree as the tip). The task tree was clean and committed, so nothing was copied in. No provisioning was needed: stdlib Python, no codegen, no acceptanceSetup.

Each break was applied, the named test run, the file reset with `git checkout --`, and `git diff --exit-code` confirmed clean ("reset clean: True" for all 40).

Task checkout record: before = empty status, `git diff --binary HEAD | git hash-object` = e69de29bb2d1d6434b8b29ae775ad8c2e48c5391. After the scratch was removed, the status was empty and the hash was e69de29bb2d1d6434b8b29ae775ad8c2e48c5391. They match.

In the list below, `rebase.sh` is scripts/rebase.sh, `test_behind_pr_lands` is `test_behind_pr_lands_its_own_commits_on_the_new_base`, and "qualification test" is `test_only_an_in_review_standalone_row_reading_dirty_or_behind_is_pushed`.

### test_behind_pr_lands (rebase.sh)

- **returncode**: `if [[ $old == fork ]]` changed to `if false`, which reproduces the base (fork is not accepted). Fails with `2 != 0`.
- **subjects(main~1..B)**: push `${tips[i]}` instead of HEAD. Fails with `['b1','b2'] != ['m2','b1','b2']`.
- **stdout pushed line**: the echo drops `from ...`. Fails with "Lists differ".

### Qualification test (rebase.sh)

- **[awaiting_merge] row**: accept `awaiting_merge` as well as `in_review`. This is the realistic wrong selection. Fails with `0 != 4`.
- **refs-unchanged assertion**: status check moved to after the push, a realistic late check. The awaiting_merge row fails on refs.
- **regex assertion**: the status message text changed. The awaiting_merge row fails on regex.
- **[milestone] row**: milestone check skipped (`true ||`). Fails with `0 != 4`.
- **[no row] row**: accept zero rows. Fails on its regex ("graph row milestone is ''").
- **mergeStateStatus check skipped** (`if False and ...`): the realistic wrong selection. CLEAN, UNKNOWN and DRAFT each fail with `0 != 4`.
- **[CLEAN] row**: accept CLEAN. Fails with `0 != 4`.
- **[UNKNOWN] row**: accept UNKNOWN. Fails with `0 != 4`.
- **[DRAFT] row**: accept DRAFT. Fails with `0 != 4`.
- **[BEHIND] row, returncode**: accept only DIRTY. Fails with `4 != 0`.
- **[BEHIND] row, subjects**: push the original tip. Fails with "Lists differ".

### test_expected_tip_other_than_the_fetched_origin_tip_pushes_nothing (rebase.sh)

- **returncode**: expect check removed (`true ||`). Fails with `0 != 4`.
- **refs**: expect check moved to after the push. Fails on refs.
- **regex**: message text changed. Fails on regex.

### test_lease_rejects_a_branch_moved_after_the_fetch (rebase.sh push line)

- **moved assertion**: `--force-with-lease=...` changed to `--force`. Fails with `'b2' != 'moved'`.
- **returncode**: push failure stops with code 0. Fails with `0 != 1`.
- **regex**: `push:` changed to `pushing:`. Fails on regex.

### test_branch_already_on_the_base_tip_is_a_mismatch (rebase.sh)

- **returncode**: the `olds[0] != new` check removed. Fails with `0 != 4`.
- **regex**: message changed. Fails on regex.

### test_conflict_aborts_pushes_nothing_and_removes_the_scratch (rebase.sh)

- **refs**: rebase with `-X theirs` (conflict auto-resolved and pushed). Fails on refs.
- **returncode**: conflict stops with `failed 1`. Fails with `1 != 3`.
- **regex**: cause replaced. Fails on regex.
- **scratch assertion**: cleanup `return 0`. Fails with `True is not false`.

### test_scratch_checkout_is_removed_on_every_exit (rebase.sh)

- **[clean], [conflict], [mismatch], [lease], [unreadable_graph] rows**: cleanup `return 0`. Each row fails on its exists assertion.
- **returncode**: graph failure exits 4. The [unreadable_graph] row fails with `4 != 1`.

### test_unreadable_graph_fails_before_any_push (rebase.sh)

- **returncode**: graph failure exits 4. Fails with `4 != 1`.
- **refs**: graph block moved to after the push loop. Fails on refs.
- **regex**: message changed. Fails on regex.

### test_usage_errors_make_no_gh_call_and_no_checkout (rebase.sh)

- **[fork without --expect] row**: `--expect` check removed. Fails on the message assertion.
- **[--expect with a hex old tip] row**: the scan removed. Fails on the message assertion.
- **[--merged before --expect] and [--merged after --expect] rows**: the `--merged` scan removed. Each fails on the message assertion.
- **[two children] row**: count check removed. Fails with `4 != 2`.
- **[malformed tip] row**: the tip regex removed. Fails with `4 != 2`.
- **no-gh-call assertion**: the malformed-tip check moved to after the gh call. Fails on the calls assertion.
- **no-checkout assertion**: the malformed-tip check moved to after the checkout but before gh. Fails on the worktrees assertion.

### checkout.sh tests

- **test_origin_rewritten_with_no_commit_since_the_last_fetch_resets_to_it, ok/updated line**: new block removed, which reproduces the base. Fails with `4 != 0` from the replay guard.
- **Same test, f.txt content**: `reset --hard` changed to `--soft`. Fails with `'x\n' != 'w\nx\n'`.
- **test_origin_rewritten_under_a_local_commit_still_stops_at_the_guard**: `if [[ -n $prev && $local_sha == "$prev" ]]` changed to `if true`. This is the realistic wrong reset: reset whenever origin diverged, ignoring the pre-fetch tip. Fails with `0 != 4` (`updated ...`).

### Stated choices and controls

- Alternatives substituted for the stated choices: accept awaiting_merge alongside in_review; skip the mergeStateStatus check; reset ignoring the pre-fetch tip; drop the lease (`--force`).
- Control assertions kept as data conditions (common.md Tests), so no production break can fail them:
  - In `rebase_origin_with_new_context`: `git cherry new created == "+ created"`, which shows the rewrite is not patch-identical.
  - In the reset test: origin/eng-1 equals created before the call.
- Removed during the check as unbreakable or redundant: B~2 equals main (folded into the main~1..B subjects check); `head == new` and `head == mine`; origin == new in the guard case; refs-unchanged in the already-on-base case; the "scratch was made" isdir in the fork scratch test.

## Codegen, build, lint

- codegen and build are unset.
- lint (`commands.lint` via run.sh, with shellcheck present at /usr/bin/shellcheck): rc 0, with zero findings.
- No stage was skipped. There is no acceptance spec I could not run.

## Doc claims (each checked against the code)

- **scripts/checkout.sh header**: "when diverged, reset when the branch tip is the origin/<branch> the checkout held before this call's fetch (no commit since that fetch, so a rebase pushed to origin is taken as is)". Source: `decide_reconcile`, the new block after the ff check, which compares `local_sha == prev`.
- **checkout.sh comment**: "No commit since the last fetch, so origin's rewrite (a rebase push) replaces nothing local." Source: `decide_reconcile`, where `prev` is the pre-fetch origin tip (`cmd_task`); dirty trees are still refused in `reconcile`.
- **rebase.sh header**:
  - The Usage form: from the argument parsing.
  - "`fork`: the merge base of origin/<parent> and origin/<child> after step 1's fetch": from the `old=$(git merge-base "$new" "$tip")` line.
  - The `--expect` line, "required with `fork` and accepted only with it": from the parse branches.
  - Step 2, "fork form adds mergeStateStatus": from `fields+=`.
  - Step 3, the fork-only bullet: from the python state check, the graph block, the merge-base `||` mismatch, and the expect check.
  - The exit 1, 2 and 4 additions: from `stop failed 1 0 "graph.sh list"` and the `usage` calls.
- **rebase.sh comment**: "The graph row, not the caller's selection, is what keeps a force push off a PR a human reviews." Source: the graph block's status check.
- **manage.md**:
  - The 0.2 json field list.
  - The 0.4 UNKNOWN hold. No script reads `lastBaseSha` (grep of the repo: only manage.md 0.2 and 0.4).
  - 0.5 Behind PRs, including the `behind:` log line rule.
  - The Rebases base-behind caller and its exits. These match the rebase.sh exits (0, 1, 3, 4; 2 is usage).
  - "The script refuses an expected tip that is not origin/<branch> as it fetched it": the rebase.sh expect check.
  - The Batch gate Sync reset case: `decide_reconcile`.
  - The Rework `(rebase)` kind and the aborted-branches line come from the ticket's Scope.
- **Stack-only statement edits** (Scope "every other statement"):
  - commands/upgrade.md: "force-pushes the open PRs of a stack and a standalone PR that fell behind the base"; "the manager's stack rebase and its rebase of a standalone PR behind the base are denied".
  - commands/init.md: "rebases and force-pushes the open PRs of a stack and a standalone PR that fell behind the base".
  - scripts/allow.sh header: "...of a stack, or one standalone PR branch that fell behind the base".
  - scripts/pass-context.sh header: "a merge, or a standalone PR behind the base".
  - README.md: "keeps PR stacks and standalone PRs current with their base (the rebase agent steps in on a stack conflict)".
  - docs/guide.md PR row: "(Rebases, for a stack and for a standalone PR that fell behind the base; Auto-merge)" and "on a stack conflict or base mismatch".
  - manage.md pass-context paragraph.
- **Left unedited, still true**:
  - agents/rebase.md (stack-only agent).
  - agents/tech-lead.md: "the rebase script or the rebase agent" is still the only force-pusher.
  - docs/guide.md:288, the rebase agent row (stack only).
  - references/common.md Own-commit check: the new reset keeps both own-commit lists empty, so the check passes.
- **CHANGELOG entry**: reread against the whole diff. Every clause matches.

## Pinned outputs

None.

## Invariant check

- **Rules agree across agents**: every stack-only statement found by grep over agents/, commands/, pipelines/, references/, docs/, scripts/ headers and README.md was updated, or still holds, as listed above. The `(rebase)` rework kind and the aborted-branches line agree.
- **Merging stays gated**: no new gh pr create, ready, or merge. rebase.sh only reads `gh pr list` and pushes through push.sh with a lease.
- **Plugin paths stay portable**: new prose uses `${CLAUDE_PLUGIN_ROOT}/scripts/...`.
- LESSONS:
  - Fail closed: the graph read failure is exit 1. A merge-base failure and an unresolvable `--expect` are mismatches. `grep -c` is used only in a message, never as the decision.
  - Script contract: stated in the header.
  - The allow rule for rebase.sh already exists under `--with-prs`, and the checkout.sh task call is in the base allow group.

## Unverified assumptions added

None. Tests fake `gh pr list` output, including `mergeStateStatus`, which the ticket already lists.

## Out-of-scope findings

- tests/acceptance/test_rebase.py `test_usage_errors_make_no_gh_call_and_no_checkout`, and the existing `test_repo_md_gaps...`: the subTest rows share one setUp. Under a break that makes one row call gh, later rows see the leftover `gh-calls` file. This does not affect the passing state.

## Status

`needs_review`.
