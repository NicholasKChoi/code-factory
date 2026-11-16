# ENG-044 review 1

Verdict: REQUEST CHANGES
Branch: eng-044-stacked-sync-lower-rework-copies, tip ead008d4ed2c3b553c909d55ce6227d7a2685b8c, base origin/main
Type: Chore

## Blocking findings

1. `tests/acceptance/test_checkout.py:1293-1296` - test - `test_conflicting_copy_fails_the_step_two_rebase_and_abort_restores_the_tip` checks "abort restores the tip" only through `self.head(up, "refs/heads/eng-2") == pre`. A conflicted `git rebase --onto` never moves `refs/heads/eng-2` (the merge backend updates the branch ref only when the rebase completes), so this assertion holds before the abort, without the abort, and after a `git rebase --quit`. Checked with plain git 2.43.0 in a throwaway repo with the same shape: after the conflicting rebase exits 1, `refs/heads/upper` already equals the pre-rebase tip while HEAD is detached at the partly rebased commit; after `rebase --abort`, HEAD is back on `refs/heads/upper`. The only assertion that can fail is the `rebase-merge` dir check, and `git rebase --quit` also removes that dir while leaving HEAD detached. So the test cannot tell an abort from a quit, and the name claims a check the assertions do not make. This also leaves AC 3 ("the upper branch is at its pre-rebase tip") unproven.
   Direction: assert the change on HEAD, not on the branch ref.
   - Before `rebase --abort`: assert `self.head(up) != pre`. Precondition: the rebase replays `upper` onto `eng-1` before it stops on the copy, so HEAD is detached at that new commit, not at `pre`.
   - After the abort: assert `self.head(up) == pre` and `self.s.git("symbolic-ref", "HEAD", cwd=up) == "refs/heads/eng-2"`. Keep the `rebase-merge` check.
   - HEAD goes from the rebased `upper` commit (detached) to `pre` on `refs/heads/eng-2`.
   - Production change it fails on: in `step_two`, replace `rebase --abort` with `rebase --quit`, or drop the abort. Today the test passes with `--quit`; with the new asserts it fails on HEAD (still detached, not `pre`).

## Spec gaps

None.

## Acceptance criteria

- AC1 (stack built; copy in upper's `git cherry` `+` list; both syncs exit 0 printing `updated`; own-commit lists unchanged): pass. `run_case` 1260-1276: `+` list is exactly `[["+", "rework"]]` against the new `origin/eng-2`; `ok(task(b)).startswith("updated ")` for eng-1 then eng-2; `own_commits` (patch-ids of `origin/<b>..<b>`) is the same before and after, and each list is pinned to length 1.
- AC2 (identical and context: `<lower>..<upper>` lists only `upper`; patch-id equal or differs is asserted first): pass. Lines 1262-1265 and 1302-1303. Context case: the upper edits line 6, the rework line 4, so line 6 is in the hunk's context and the patch-ids differ. The implementer's mutation (no `checkout.sh fetch` of the lower) fails both cases.
- AC3 (conflict: rebase exits non-zero; after abort the branch is at its pre-rebase tip and no rebase is in progress): fail as tested. The exit code and no-rebase-in-progress parts are asserted. The tip part is asserted on a ref the rebase never moves (finding 1).
- AC4 (manage.md step 2 tells simplify to abort, leave the tip, simplify no further branch, report the branch and commit; batch stops, tasks `tested`, nothing pushed, Needs you): pass. manage.md:843-851.
- AC5 (other statements agree): pass. `agents/rebase.md:44` covers the rebase agent's own conflict path (resolve trivially, otherwise abort and leave unpushed), which is a different flow and does not contradict this one. Step 4 re-check and Rebases do not state the simplify rebase. Grep of agents/, commands/, pipelines/, references/, docs/, and README.md for `rebase --onto`, `rebase --abort`, `fork point`, and simplify found no other statement.
- AC6 (CHANGELOG entry): pass. CHANGELOG.md:5-11.
- AC7 (no script changes; existing tests keep their assertions): pass. The diff touches only CHANGELOG.md, commands/manage.md, and test_checkout.py, and the test file change is a pure addition.
- AC8 (no INVARIANTS regressions): pass (below).

## Invariants touched

- Rules agree across agents (commands/manage.md): holds. The new stop matches the existing step 2 fetch stop and the step 4 human-stop wording ("tasks stay `tested`, nothing is pushed, the cause goes under Needs you").
- Merging stays gated (commands/manage.md): holds. No gh pr create, ready, or merge was added.
- Plugin paths stay portable: holds. The new text names no plugin file paths.

## Spec checklist

Key surfaces: no change. Scope: no out-of-scope item was implemented, and `scripts/checkout.sh` is untouched. Open questions: none. Naming: fine. Engine invariants: covered above. No REPO.md field or state format change, so no migration is needed.

## Chore check

There are no pre-existing test assertion changes. The manage.md change names a stop for a rebase failure that already left nothing pushable, which is the change the ticket prescribes.

## Lint

`commands.lint` exits 0 (bash -n, py_compile, shellcheck).

## Bot reconciliation

REPO.md has no `reviewBot` block, so no bot ran.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- `tests/acceptance/test_checkout.py:1287-1303`: `step_two` branches on `name == "conflict"`, and `name` is passed only for that branch. Two clearer options: pass an `expect_conflict` flag, or split the step into the shared sequence plus per-case asserts. `step_two` also sits below the test methods, while the class's other helpers sit above them.
- The ticket asked for a table or `subTest`. The three methods share `run_case`, so the repeated-block rule is met (a helper), and the implementer gives the reason: each case reuses the branch names. `SimplifyRebaseUpTest:1188` resets with `remove` inside a `subTest` loop. That is harder here because origin branches are pushed, so separate methods are acceptable.
- commands/manage.md:845 "confirm the upper branch is back at its pre-rebase tip" has the same weakness as finding 1: a failed rebase never moves the branch ref, so what simplify can really confirm is that HEAD is back on the upper branch at that tip. Simplify is also not told to record the pre-rebase tip before rebasing. The wording comes verbatim from the ticket; consider tightening it in a later pass.
- The implementer's own mutation (fork point replaced by `eng-1`) left all three passing. That is expected: both fork points pick the same commits here. The fork point choice is already covered by `SimplifyRebaseUpTest`.

## Coverage

Reviewed: CHANGELOG.md, commands/manage.md (Batch gate steps 1-4), tests/acceptance/test_checkout.py (new class, the CheckoutCase helpers, and the sibling SimplifyRebaseUpTest), agents/rebase.md, and greps across agents/, commands/, pipelines/, references/, docs/, and README.md. To check finding 1, I ran one plain git prototype in the scratch checkout; I ran no test files.
