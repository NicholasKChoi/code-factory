# ENG-044 review 2

Verdict: APPROVE
Branch: eng-044-stacked-sync-lower-rework-copies, tip 2bc66a0d729e5a82b2c1c484eeae5963fec3a5f8, base origin/main
Type: Chore. Previous review: reports/ENG-044-review-1.md (REQUEST CHANGES at ead008d4ed2c3b553c909d55ce6227d7a2685b8c).

This is a full review: the whole branch diff against origin/main, with close attention to the ead008d..2bc66a0 delta.

## Blocking findings

None.

## Required fixes from review 1

- Fix 1 (test): landed as written. `tests/acceptance/test_checkout.py:1295-1301` (`step_two`, conflict branch):
  - Before the abort it asserts `self.head(up) != pre`. Precondition: the rebase replays `upper` onto `eng-1`, then stops on the copy, so HEAD is detached at the rebased `upper` and not at `pre`.
  - After the abort it asserts `self.head(up) == pre` and `git symbolic-ref HEAD` == `refs/heads/eng-2`.
  - The `rebase-merge` check is kept. `pre` is still read from `refs/heads/eng-2` before the rebase (line 1288), which is right: that is the pre-rebase tip.
  - The test can now fail. With `--quit` or with no abort, HEAD stays detached at the rebased commit, so `head(up) == pre` fails, and `symbolic-ref HEAD` would also exit non-zero. The implementer's report records that the mutation `--abort` -> `--quit` fails at the post-abort `head(up) == pre` assert. I did not rerun it (review runs no acceptance tests), but I traced it through the code and it agrees with the git behaviour I prototyped in review 1.
- Fix 2 (non-blocking, text): landed. `commands/manage.md:845-846` now reads "confirm the checkout's HEAD is back on the upper branch at its pre-rebase tip". This is true of the git behaviour: after `rebase --abort`, HEAD is re-attached to the upper branch, whose ref the conflicted rebase never moved.
- The delta changes nothing else (`git diff ead008d..HEAD`: two hunks, one in each of those two files).

## Spec gaps

None.

## Acceptance criteria

- AC1 (stack built; the copy is in the upper's `git cherry` `+` list; both syncs exit 0 printing `updated`; own-commit lists unchanged): pass. `run_case`, test_checkout.py:1260-1279.
- AC2 (identical and context sub-cases: the patch-id equal/differs assert comes first; `<lower>..<upper>` is only `upper`): pass. Lines 1262-1265 and 1303-1305.
- AC3 (conflict sub-case: the rebase exits non-zero; after the abort the upper is at its pre-rebase tip and no rebase is in progress): pass. Lines 1294-1301. HEAD is checked to move before the abort and to be back on `refs/heads/eng-2` at `pre` after it.
- AC4 (manage.md step 2 abort/report rule and the batch stop): pass. manage.md:843-851.
- AC5 (other statements agree): pass. A grep of agents/, commands/, pipelines/, references/, docs/, and README.md for `rebase --onto`, `rebase --abort`, and `pre-rebase` found manage.md and agents/rebase.md:37,44. rebase.md is the rebase agent's own cascade flow (abort, leave unpushed), so it does not contradict this rule. CHANGELOG's "leaves the upper branch at its pre-rebase tip" agrees with the reworded step.
- AC6 (CHANGELOG entry under Unreleased): pass. CHANGELOG.md:5-11.
- AC7 (no script changes; existing tests keep their assertions): pass. The diff touches only CHANGELOG.md, commands/manage.md, and tests/acceptance/test_checkout.py. The test file diff against origin/main has no removed lines.
- AC8 (no INVARIANTS regressions): pass.

## Invariants touched

- Rules agree across agents (commands/manage.md): holds (AC5).
- Merging stays gated (commands/manage.md): holds. No push, PR, or merge step was added. The new stop keeps tasks `tested` with nothing pushed.
- Plugin paths stay portable: holds. No new plugin file reference.

## Spec checklist

- Contracts and Key surfaces: unchanged.
- Scope: `scripts/checkout.sh` is untouched, and none of the out-of-scope items were implemented.
- Open questions: none, and no invented constants.
- No REPO.md field or state format change, so no migration is needed.
- `${CLAUDE_PLUGIN_ROOT}` usage is unchanged.

## Chore check

- No pre-existing test assertion changed.
- The only behaviour change is that step 2 now names the stop for a failed rebase that already left nothing pushable, as the ticket prescribes.

## Lint

`commands.lint` exit 0. This covers bash -n, py_compile, and shellcheck; shellcheck ran, with no "not found" note.

## Bot reconciliation

REPO.md has no `reviewBot` block, so no bot ran.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- commands/manage.md:846: this line is 116 characters, while the paragraph wraps near 100. Line 850 ("is true). Simplify pushes", 28 characters) is a leftover short line from the first commit. Consider reflowing the paragraph.
- manage.md step 2 still does not tell simplify to record the upper's pre-rebase tip before rebasing. Simplify can read it from `refs/heads/<upper>`, which a conflicted rebase leaves unchanged, so this is workable.
- Carried over from review 1: `step_two` branches on `name == "conflict"` (an `expect_conflict` flag would be clearer), and it sits below the test methods while the class's other helpers sit above them.

## Coverage

- Reviewed:
  - the full branch diff (CHANGELOG.md, commands/manage.md Batch gate step 2, tests/acceptance/test_checkout.py `SimplifyRebaseOnCopyOfLowerReworkTest` and the `CheckoutCase` helpers);
  - the ead008d..2bc66a0 delta;
  - agents/rebase.md;
  - the greps listed above;
  - INVARIANTS.md, spec-checklist.md, and LESSONS.md Paths.
- No test files were run.
