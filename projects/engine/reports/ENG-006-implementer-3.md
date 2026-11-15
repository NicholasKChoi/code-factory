# ENG-006 implementer 3 (Rework 2)

- Ticket: ENG-006, rework pass on Rework 2's checklist (Re-specs 3 and 4 applied)
- Branch: eng-006-rewrite-checkout-statements
- Tip: d326a76 (on 18c9748; base main f3db81b)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-006-rewrite-checkout-statements
- Status: **needs_review**, with one spec finding (below) that the manager must route: an
  acceptance clause cannot hold with the inputs Scope item 16 specifies.

## Required fixes (all ticked in the ticket)

- [x] Discovery gets `PROJECT_DIR` (optional): manager launch passes it, init and First runs pass none,
  with none the scanner makes no `checkout.sh` call and reports lint drift skipped; manage.md row.
- [x] manage.md Simplify brief takes the fork point with `git merge-base`.
- [x] `test_simplify_rebase_up_sequence_keeps_upper_commits` added (two rows); acceptance run.
- [x] common.md exit-2 example drops the task checkout; tech-lead launch names the batch
  `<first id>-<last id>`.

## Files touched in this pass

- `agents/discovery.md`: input list gains optional `PROJECT_DIR`; lint drift with no `PROJECT_DIR` makes no `checkout.sh` call and the report says why.
- `pipelines/discovery.md`: Mode `discover` step 1 passes the manager's `PROJECT_DIR`; First runs says init's runs pass none and the standalone scanner skips lint drift.
- `commands/init.md`: step 5 says no `PROJECT_DIR` is passed and lint drift is skipped with the reason in the report.
- `commands/manage.md`: names-table discovery row; Simplify brief uses `merge-base`; Tech-lead bullet gives the batch as `<first id>-<last id>`.
- `references/common.md`: exit-2 example is "an untagged clone or a dir that holds checkouts".
- `tests/acceptance/test_checkout.py`: new `SimplifyRebaseUpTest.test_simplify_rebase_up_sequence_keeps_upper_commits`.

## Spec finding: row 2 does NOT fail with `rev-parse eng-1`

The ticket (Scope item 16, Simplify criterion) says the test fails if the old tip is `rev-parse eng-1`
taken after the `task` re-fetch. With the specified inputs (simplify adds a commit to eng-1) it does not.
I mutated the test to `old = git rev-parse eng-1` (and dropped the `old == fork` check so only the
behavior assertions could fail): both rows passed, 1 test OK.

Why: after the re-fetch, `rev-parse eng-1` is the new tip, which descends from the old tip. So
`rebase --onto eng-1 <new tip> eng-2` still replays exactly eng-2's own commit. It is not a no-op.
In general the merge-base is an ancestor of the lower tip, so its range `<mb>..upper` always holds at
least the commits `<lower tip>..upper` does. `rev-parse` is not wrong in this case; both forms give
the same result for a lower branch that only moves forward. The `merge-base` brief is still correct,
so I kept it. The brief's parenthetical says only what is true: a `task` rerun re-fetches the lower
branch, "so its ref may already be the new tip". It does not claim that `rev-parse` breaks the rebase.

The case the "reproduced, no-op" claim may come from, a rewritten lower branch (amend, or a lower
branch rebased in a 3-stack cascade), is not covered by item 16's inputs. For an amended lower
branch, `merge-base` is also wrong: it falls back to `origin/main` and replays the old lower commit.
The manager should re-spec that clause: either drop it, or name inputs where the two sources differ.

## Tests

- New test: 1 test, 2 subTest rows (`retask=False`, `retask=True`), passes. Each row removes leftover
  `eng-1` and `eng-2` with `checkout.sh remove` first, so one row's failure cannot break the next.
  Invariants it encodes: the old tip taken with `merge-base` in the upper checkout equals the fork
  point in both rows. After `fetch` and `rebase --onto`, `git log eng-1..eng-2` is exactly `["upper"]`
  and eng-1's tip is the merge-base of eng-1 and eng-2 (eng-1 is an ancestor). Row 2 asserts the
  `task` rerun moved `refs/heads/eng-1` in the eng-2 checkout to the lower checkout's tip.
- `commands.acceptance`: 234 tests OK (1 expected failure, already there).
- `commands.unit`: 71 OK, 18 skipped (discord.py not installed).
- `commands.lint`: OK. `codegen` and `build` are not set.

## Mutation checks

1. `tests/acceptance/test_checkout.py:908` old tip set to `rev-parse eng-1`: **both rows still pass**
   (see Spec finding). Undone by restoring the file.
2. `scripts/checkout.sh` `cmd_fetch` line `sha=$(fetch_branch "$target" "$b")` changed to read the
   existing ref with no fetch: row 1 failed on
   `assertEqual(merge-base eng-1 eng-2, head(lower))` (eng-1 is not an ancestor after the rebase).
   Row 2 passed, as expected, because the `task` rerun had already re-fetched eng-1. Undone with
   `git checkout scripts/checkout.sh`; diff confirmed empty.
3. `scripts/checkout.sh:488` `reconcile_and_fetch` else-branch `fetch_base` replaced by `true`: row 2
   failed on `assertEqual(head(up, refs/heads/eng-1), head(lower))`. Undone with
   `git checkout scripts/checkout.sh`; diff confirmed empty.

## Pre-existing tests edited

None.

## Doc claims added or changed

- manage.md Simplify: "record the upper branch's fork point, the SHA that `git -C <upper checkout>
  merge-base <lower branch> <upper branch>` prints (not `rev-parse <lower branch>`: a `checkout.sh task`
  rerun for the upper task re-fetches the lower branch there, so its ref may already be the new tip)".
  Source: `scripts/checkout.sh` `reconcile_and_fetch` runs `fetch_base` on every repeat `task`, and
  `test_bare_base_is_refetched_forced_on_every_call_without_rebasing_the_branch`. The new test's row
  2 asserts both.
- manage.md names table: "`discovery-lint`, under the `PROJECT_DIR` you pass it; a first run with no
  project makes none". Source: agents/discovery.md lint-drift bullet.
- manage.md Tech-lead: "with the batch as `<first id>-<last id>` (its scratch is
  `tech-lead-<first id>-<last id>`)". Source: agents/tech-lead.md step 3.
- common.md: "exit 2 (such as an untagged clone or a dir that holds checkouts)". Source:
  `RemoveTest.test_untagged_clone_is_exit_2_for_each_invalid_tag` and
  `test_plain_dir_holding_a_checkout_at_any_depth_is_exit_2_intact`.
- discovery.md: "`PROJECT_DIR` (optional: a first run from `/code-factory:init` has no project and
  passes none)" and "With no `PROJECT_DIR`, make no `checkout.sh` call: skip this check and say in your
  report that it was skipped because no project was given." Source: init.md step 5 as edited.
- pipelines/discovery.md: "your `PROJECT_DIR` (the lint-drift check makes its scratch under it)" and
  "Init's runs come before any project exists and pass no `PROJECT_DIR`, so the `standalone` scanner
  skips its lint-drift check and says so in its report." Source: init.md step 5 and the discovery.md
  bullet. I left out a sentence about the milestone pipeline's first run passing `PROJECT_DIR`: I did
  not change `pipelines/milestone.md`, and the milestone scanner makes no checkout.
- init.md step 5: "No project exists yet, so the launches pass no `PROJECT_DIR`: the `standalone`
  scanner skips its lint-drift check and its report says why."

## Invariant check

- Rules agree across agents: the discovery input, the names-table row, init, and First runs agree.
  The tech-lead batch name matches tech-lead.md. A grep for `old tip`, `rev-parse <lower`, and free-form
  `tech-lead-` names found no stale statement.
- Plugin paths stay portable: no absolute plugin path added.
- Merging stays gated: no push or PR step added.

## Unverified assumptions added

None. The new test runs the real script.

## Out-of-scope findings

- `pipelines/milestone.md:77-78`: the first milestone discovery launch does not say whether it passes
  `PROJECT_DIR`. This is harmless today (the milestone scanner makes no checkout), but it is
  unstated.
- `CHANGELOG.md`: the ENG-006 entry does not mention discovery's new optional `PROJECT_DIR` input.
  The ticket asks for one entry for the rewrite, so I left it unchanged.
