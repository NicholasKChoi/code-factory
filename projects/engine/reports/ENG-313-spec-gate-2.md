# ENG-313 spec-gate report 2

Checked against origin/main. ticket-lint printed no errors or warnings. The base has `check_run` (scripts/merge.py:161) and `check_decline` (:167) rejecting only `\n`. `check_qualify` (:154) rejects both characters. The model rows `usage-trailer-newline` and `usage-detail-newline` exist in tests/acceptance/models/merge.json. Their inputs are in tests/acceptance/test_merge_model.py (`input_usage_trailer_newline`, `input_usage_detail_newline`). A `\r` row for `checks` (`usage-checks-newline`) is a ready template. Scope, criteria, risk (standard), docs, and invariants all hold up. Tests that pin the changed behavior are only the model rows the ticket names, so no other test depends on it.

## Notes

- The Scope sentence "search the file for `"\n" not in`" is a search over code. It is harmless here because the only hits are lines 154, 161 and 167, and the criteria are proven by the model rows.

## Spec gaps

- Dependencies - `Depends on: ENG-278` names the stale-body port, which merge.py does not touch. The code this ticket changes comes from ENG-280, which is integrated (TASK-GRAPH row ENG-280). The graph row repeats ENG-278, which is still in_review, so the ticket would wait on an unrelated task - the implementer would not know which one is meant - set Depends on to `ENG-280` in the ticket and the TASK-GRAPH row, or to `none` since ENG-280 is integrated.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
