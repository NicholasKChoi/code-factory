# ENG-171 acceptance-test 11

Tip 31cdda28bbb35daa1416fc55ce329226a808a1f6, task checkout eng-171-merge-pass-retries-open-prs. Harness: `tests/acceptance` (unittest on `fixture.py`), run as subprocesses of the real scripts.

## Tests written

None added. The implementer's spec files already cover every criterion observable through the script boundary, so I added no duplicates and committed nothing (no new SHA; tip unchanged).

Covered by the diff's own tests (judged against the criteria):
- `tests/acceptance/test_next.py` `MergePickTest`: firing rows (retryable, `awaiting_merge`, final at a new head, malformed `openPRs`), non-firing rows, the `maxMergeRisk` reader table (incl. exit 1 on `hgh`, and not read with no firing candidate), ordering over earlier picks, `then:` equals the rule-off pick in six states (plain and lean), `why:` naming every firing PR, convergence, shared parsing table.
- `tests/acceptance/test_merge.py` `MergeDeclineHeadTest`: head suffix, bad head exit 2, `head moved` kept, head-ending detail dropped with `issue:` line (with and without head, printed even when the line is suppressed), repeat-rule table.
- `tests/acceptance/test_drive_loop.py` `MergePickTest`: unforced `merge` pick, unchanged pass ends the loop, no "skipped next.sh pick".

## Run results (harness ran)

- test_next.py: 50 tests OK
- test_merge.py: 20 OK
- test_drive_loop.py: 42 OK
- test_allow_coverage.py: 19 OK
- test_rebase.py (ForkTest guard tests, unchanged): 24 OK

No failures. `commands.acceptanceSetup` is empty.

## Mutation checks

Run in scratch `mutate-ENG-171` (`checkout.sh scratch`, no provisioning needed: stdlib python and bash only). `tree-record.sh` on the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (no status lines); match. Each break reset with `git checkout -- .` and `git diff --exit-code`; scratch removed. These cover the implementer's tests (I added none), as a coverage judgment.

- `scripts/declines.py` `fires`, final branch: head comparison replaced by `True`. Failed `test_next.MergePickTest` `test_declines_that_cannot_change_on_a_retry_keep_the_base_pick` ([final at the same head], [carried abbreviated]) and the convergence test (`'merge' != 'continue'`).
- `scripts/declines.py` `prints`, final classes: head comparison replaced by `False` (the rejected "class only" rule). Failed `test_convergence_a_final_retry_at_a_new_head_stops_firing` (`[] != [line]`) and `test_merge.MergeDeclineHeadTest.test_repeat_rule_compares_heads_for_final_classes_only` rows for risk and gate at a new head.
- `scripts/declines.py` `CARRIED` unanchored (head anywhere in the line). Failed `test_a_detail_with_a_head_not_at_its_end_is_kept` [head deadbee moved].
- `scripts/declines.py` `CARRIED` as "any trailing hex token" (the realistic `head moved ... to <b>` mis-parse). Failed `test_shared_parsing_merge_and_next_agree` [head moved in the detail].
- `scripts/next.sh` lean `drained` made unconditional (merge not before it). Failed `test_then_is_the_pick_with_the_rule_off` [lean with nothing else] (`('drained','no') != ('merge','no')`).
- `scripts/next.sh` candidate statuses reduced to `in_review`. Failed `test_retryable_and_new_head_declines_pick_merge` [awaiting_merge row].
- `scripts/next.sh` `then=` fixed to `"continue"`. Failed `test_then_is_the_pick_with_the_rule_off` for the blocked-milestone rows (`'continue' != 'wait'`, `'continue' != 'milestone M2'`).

Every break was failed by its own assertion; no unmatched item.

## Not expressed in this harness

Criteria 11, 12, 13 (Mode `merge` prose, log and close, statement agreement) are review-checked prose; no script exposes them, and CLAUDE.md forbids tests that assert prompt wording.

## Verdict
verdict: PASS
tip: 31cdda28bbb35daa1416fc55ce329226a808a1f6
