# ENG-320: Rebase a conflicting PR that Auto-merge un-drafted and failed to merge

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Merging stays gated (scripts/**; the change adds no ready, merge, or PR-open call); Rules agree across agents (agents/rebase.md states the refusal this changes); Plugin paths stay portable (agents/rebase.md)
- **Unverified assumptions**: a PR that GitHub cannot merge for a conflict reads `mergeStateStatus` DIRTY (or BEHIND) in `gh pr list --json` after a failed `gh pr merge` (the acceptance tests' `gh` stub fakes it); the run log still holds the PR's `needs-you: #<pr> not auto-merged: merge-failed` line when the next reconcile runs (real files under `reports/`, exercised by the tests)
- **LOC estimate**: 45 (`scripts/reconcile.py` selection about 10; `scripts/rebase.py` fork-form row check about 25 including the `pr` column and the decline read; header and prose edits excluded)
- **Depends on**: ENG-284, ENG-295, ENG-304, ENG-308, ENG-309, ENG-310, ENG-317
- **On merge**: none
- **Source**: GitHub issue #398; discovery standalone 2026-12-23 (`discovery/standalone-2026-12-23-1.md`)

## Context

Auto-merge's `merge.py run` un-drafts a PR, then `gh pr merge` fails when the base moved and the PR conflicts; the next reconcile sees an un-drafted PR and moves its row to `awaiting_merge` (the human review signal), and a failed merge is logged as a `merge-failed` decline and the PR is left ready. Nothing then rebases it: `scripts/reconcile.py` selects a `behind` rebase only for an `in_review` row, and the fork form of `rebase` (ENG-284's `scripts/rebase.py`, today `scripts/rebase.sh`) refuses any row but `in_review` so that no force push lands on a PR a human is reviewing. The PR stays DIRTY until the owner rebases it by hand, and Auto-merge retries a merge that cannot succeed.

### Cause

`scripts/reconcile.py` `run`, step 0.5: the `behind` condition requires `status == "in_review"`. `scripts/rebase.sh` fork form (`[[ $row_status == in_review ]] || refused=1`, ported to `scripts/rebase.py` by ENG-284) refuses every other status. Both guards treat `awaiting_merge` as "a human un-drafted it", and neither can tell that case from Auto-merge's own un-draft. The tests pin both refusals (`tests/acceptance/test_reconcile.py` `test_selection`, `tests/acceptance/test_rebase.py` `test_only_an_in_review_row_of_any_milestone_reading_dirty_or_behind_is_pushed` and `test_behind_caller_sends_each_refusal_to_needs_you_and_pushes_nothing`), so no gate saw a PR Auto-merge itself strands. The one record that tells them apart is the PR's latest decline line (`scripts/declines.py` `latest`): class `merge-failed` exists only after Auto-merge qualified the PR and ran `gh pr ready` then `gh pr merge` on it.

Docs: `scripts/reconcile.py` header (step 0.5 selection), `agents/rebase.md` base-behind-mismatch, `references/manage/merge.md` Accepted cost

## Scope

- Rule (one, stated in both scripts): an `awaiting_merge` row is rebased by the `behind` path exactly when `declines.latest` for its PR is class `merge-failed`; an `in_review` row stays as today; every other status, and an `awaiting_merge` row whose latest decline is another class, absent, or cleared by a later `resolved:` line, stays refused.
- `scripts/reconcile.py` `run`, the `behind` selection: add the `awaiting_merge` + latest `merge-failed` case beside the `in_review` case (the open-PR, DIRTY or BEHIND, and `blocked` dedupe conditions apply to both). The step 3 `awaiting_merge` write, `lastBaseSha` hold, and refresh selection are unchanged. Update the header's step 0.5 and `behind` text.
- `scripts/rebase.py` fork form (the file ENG-284 creates from `rebase.sh`): the graph check reads the row's `pr` cell as well as `branch` and `status`; a row with status `in_review` passes as today; a row with status `awaiting_merge` passes only when its `pr` is a bare PR number and `declines.latest(<project-dir>, <pr>)` is class `merge-failed`; otherwise the refusal (exit 4, `action: needs-you` for `--caller behind`) stays, its cause naming the status as today. A decline file that cannot be read is a refusal, never a pass. Update the header's fork-form and refusal text (the "exactly one `in_review` row" statements).
- Docs made untrue, each to be corrected: `agents/rebase.md` base-behind-mismatch (says an `awaiting_merge` row is a refusal "above all"); `references/manage/merge.md` Accepted cost (names "an `awaiting_merge` PR that stays `DIRTY`" as a decline that never clears; after this change a merge-failed one is rebased, so the example no longer holds and must be corrected or replaced); the search of the manager command, its other references, and `scripts/rebases.py` found no statement of the `in_review`-only rule, so none of them changes, and the implementer re-searches `agents/`, `commands/`, `references/`, `docs/`, and script headers for `in_review` next to `behind`, `fork`, or `refus`.
- Tests (rule, not a list): every test that pins the `awaiting_merge` refusal or non-selection keeps the case with no `merge-failed` decline and gains the case with one. Examples the search found: `tests/acceptance/test_reconcile.py` `test_selection`; `tests/acceptance/test_rebase.py` the two tests above; ENG-284's model `tests/acceptance/models/rebase.json` and `tests/acceptance/test_rebase_model.py` (the new accepting transition for an `awaiting_merge` row with a `merge-failed` decline is marked `impls: ["py"]`, since the `sh` impl still refuses it; the no-decline refusal rows stay on both impls; the model stays total). Any other test keeps its expected value.
- Header-equality test: ENG-284's test that compares the module docstring of `rebase.py` (the new file ENG-284 adds) with the base `rebase.sh` header read from `old_scripts` (with `rebase.sh` replaced by `rebase.py`) fails once this ticket rewrites the fork-form and refusal statements of the `rebase.py` header. Rule after this change: the test keeps comparing the docstring with the `old_scripts` header under the same name substitution, except for the fork-form graph-check and refusal statements this ticket rewrites, which it leaves out of the comparison on both sides; any other difference between the two texts still fails it. How the test marks the left-out statements is the implementer's. The other scripts' headers this ticket edits (`reconcile.py`) have no such test; the search of ENG-284's dependency tickets and `tests/` at the base found no other test that pins a header text.

**Out of scope:** re-drafting the PR (the Failed merge rule keeps a failed merge's PR ready); rebasing an `awaiting_merge` row with no `merge-failed` decline (a human's PR); stacks and milestone PRs with an open PR above them (the Rebases rules and `refresh` own them); stopping Auto-merge from retrying a merge-failed PR; `refresh` selection.

## Diagrams

```mermaid
flowchart LR
  A[Auto-merge: gh pr ready then gh pr merge fails] -->|decline line merge-failed in run log| L[(reports/run-*.md)]
  R[reconcile: row awaiting_merge, PR DIRTY or BEHIND] -->|declines.latest| L
  R -->|behind line| B[rebase fork form, caller behind]
  B -->|graph row status and declines.latest| L
  B -->|force push, lease| P[PR branch]
  B -->|refusal exit 4: needs-you| O[owner]
```

## Acceptance criteria

- [ ] reconcile prints a `behind` line for an open PR reading DIRTY or BEHIND whose row is `awaiting_merge` and whose latest decline is `merge-failed`; it prints none when that row has no decline, a decline of another class, or a `merge-failed` line followed by a `resolved: PR #<n> ... (merged)` or `(closed)` line, and none when the PR reads CLEAN; the `behind:` dedupe still blocks it. A test fails at the base, which prints none for any `awaiting_merge` row.
- [ ] The `in_review` selection is unchanged: an `in_review` row reading DIRTY or BEHIND is selected with or without a decline line, and a row in any other status (such as `draft`) is not selected; a test covers each.
- [ ] The fork form with `--caller behind` rebases, verifies, and force-pushes (lease) a PR whose single graph row is `awaiting_merge` when that PR's latest decline is `merge-failed`, with the usual `pushed` line and `action: resync <child>`; a test fails at the base, which refuses it.
- [ ] (respec 1) The fork form refuses (exit 4, `action: needs-you`, nothing pushed, `checkpoint.json` untouched) an `awaiting_merge` row with no decline, with a latest decline of another class, with a `merge-failed` decline cleared by a later `resolved:` line, with a `pr` cell that is not a bare PR number, and when the decline files cannot be read; a test covers each, and a mutation that drops the decline check fails the first two, and one that ignores the `resolved:` line fails the cleared case.
- [ ] A conflicting `awaiting_merge` + `merge-failed` PR whose rebase conflicts goes the existing conflict route (exit 3, `action: rebase-agent one-pr <child>`, nothing pushed), the same as an `in_review` row; a test covers it.
- [ ] (respec 1) ENG-284's model for `rebase` stays total and covers both the refusal and the acceptance of an `awaiting_merge` row (the acceptance transition for the `py` impl only, the refusals for both), and its test passes against the script.
- [ ] (respec 1) `agents/rebase.md` no longer says an `awaiting_merge` row is always a refusal, and states the `merge-failed` exception; the `reconcile.py` and `rebase.py` headers state the same rule; `references/manage/merge.md` no longer gives a merge-failed `awaiting_merge` PR as a decline that never clears; no doc under `agents/`, `commands/`, `references/` states the `in_review`-only rule (review-checked prose).
- [ ] (respec 2) The `rebase.py` header-equality test passes with the rewritten fork-form and refusal statements and still fails when any other part of the docstring differs from the `old_scripts` header (with the name substitution), such as a changed exit-code statement outside the rewritten text.
- [ ] (respec 2) Pre-existing tests keep their expected values except the rows named in Scope's Tests line and the header-equality test, which follows the Scope rule.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-23

- Underspecified: the model's impl marking for the new accepting row, the cleared-by-`resolved:` fork-form refusal, and a stale doc (`references/manage/merge.md` Accepted cost).
- Changed: Scope (docs, model impls), criteria 4, 6, and 7, tagged (respec 1).
- Existing branch work: none yet.

## Re-spec 2 - 2026-12-23

- Underspecified: ENG-284's header-equality test (`rebase.py` docstring equals the `old_scripts` `rebase.sh` header) breaks when this ticket rewrites the fork-form and refusal header text, and neither Scope nor criterion 8 said what it does then.
- Changed: Scope gains a Header-equality test line with its rule (compare everything but the rewritten statements); a new criterion for that test and criterion 8's exceptions, tagged (respec 2).
- Existing branch work: none yet.
