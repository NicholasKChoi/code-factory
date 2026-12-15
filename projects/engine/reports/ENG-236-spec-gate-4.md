# ENG-236 spec gate (report 4)

Read at origin/main. The dependency ENG-234 has no branch; I read its ticket (respec 1) for overlap.
ticket-lint: no errors. The 13 sibling-overlap warnings (ENG-224 to 228, 233) are answered by the ticket's Ordering bullet (their edits are in other sections, and the no-growth byte rule holds the shared budget in any merge order). The one review-only warning (criterion 106) is on doc and prompt text, which a reviewer may confirm.

## Notes

- All five gaps of report 2 are closed in respec 1. The row selection, the failed-at-base-tip dedupe and the head record now live in `merge.sh refresh`, with criteria 98 to 105 naming tests. The wait bound is stated and overridable by environment. The tests to change are named. The byte budget names what to cut. ENG-237 is ordered after this ticket.
- Grounding holds. `declines.py` (`CLASSES`, `FINAL`, `RETRYABLE`, `prints`, `fires`, the header text), the `merge.sh` header and `CLASSES`, `rebase.sh` using `graph.sh list`, the `manage.md` sites (Behind PRs at 0.5, the `next` step 2 merge bullet, Repeat rule, Accepted cost, Recorded PR head), `docs/guide.md` (Fresh-session loop, `PR` row), `allow.sh` `--with-merge`, `init.md` and `upgrade.md` all exist and match what the ticket quotes.
- Search for stale statements that `checks-failed` never fires or is head-blind finds exactly Scope's list, outside the tests: the `declines.py` header, the `merge.sh` decline header, the `manage.md` Repeat rule sentence, the `next` step 2 class list, and the guide sentence. Tests: `test_merge.py` lines 127 and 217; `test_next.py` lines 587, 590, 594, 747, 771; line 559 is unaffected. Scope names all of them. Nothing else is missing.
- `declines.py` `FINAL` is used only inside `declines.py`, so moving `checks-failed` into the head-comparing set changes only `prints` and `fires`. `test_next_property.py` models no decline class.
- Item 15: Unverified assumptions cover update-branch, compare, `gh pr view` fields, the 202 delay, and the push-triggered run. Item 17: no new exception clause is added against a rule stated elsewhere. Item 12: the checkpoint read is internal state and the inputs are flat, so the library threshold is not met.
- `merge.sh` dedupe reads `refresh: #<pr>` lines; a test with PR 12 and PR 123 would show that `#12` does not match `#123`. The implementer should match the number exactly.

## Spec gaps

- Acceptance criteria / item 16 (high risk) - Scope states two behaviors with no criterion naming a test that fails when they break: (a) a checkpoint write that fails after a successful PUT must print `failed` naming the pushed head and that it was not recorded (exit 1, no second PUT); (b) the write creates `openPRs` or the PR's entry when absent. Criterion 98 covers only an existing entry, and criterion 101 lists no failed write. (a) is an unrecoverable case: the push is done, the head is unrecorded, so `next.sh` never fires on it and a revert does not undo the push. An implementer could skip the case or pick other behavior. Fix: add a criterion that a fake `gh` PUT success followed by an unwritable `checkpoint.json` (a read-only directory) prints the `failed` line naming the new head, exits 1 and sends one PUT; and a criterion that with `checkpoint.json` absent, or holding no `openPRs` or no entry for the PR, a pushed refresh creates them and leaves every other key unchanged. [mechanical]
- Scope Tests / ENG-234 interaction - ENG-234 (this ticket's dependency) has acceptance criterion 2 that pins a milestone row with a `checks-failed` decline as not firing, and its tests extend `MergePickTest`. After this ticket, `checks-failed` carrying a head that differs from the recorded head fires. Scope says it describes `MergePickTest` "as ENG-234 leaves them" but names only the `milestone none` row. Any `checks-failed` row ENG-234 adds with a carried head (for example a milestone variant) would flip. Fix: add to the `test_next.py` bullet that any `MergePickTest` row ENG-234 adds with a `checks-failed` decline carrying a head and a different recorded head moves to the firing expectation, and the no-head, same-head and no-recorded-head rows keep non-firing. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2
