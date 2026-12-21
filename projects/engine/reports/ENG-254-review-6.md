# ENG-254 review 6

- Ticket: ENG-254 (Feature, risk standard), full review
- Branch: eng-254-rework-py-append, tip 78bb6cee54f1807b104aac5a408cdb98516ee16c, base origin/main (3ddccee5)
- Diff: `commands/manage.md`, `scripts/rework.py` (new), `scripts/run-pass.py`, `tests/acceptance/test_rework.py` (new), `tests/acceptance/test_run_pass.py`

## Blocking findings

1. `tests/acceptance/test_rework.py:267` - test - The ticket's criterion 7 requires "verdict.py's reason on stderr", and the implementer's claim row for `test_unparsed_report` ("reason on stderr") points at this assertion. But the needles are `"unparsed"`, a literal that rework.py writes itself (`scripts/rework.py:237`), and `"none.md"`, the report path, which rework.py also prints whatever happens. Neither one is verdict.py's reason. If `scripts/rework.py:237` is broken to `raise UsageError(f"{report}: unparsed")` (verdict.py's reason dropped), both rows still pass. Why it matters: the claim row's assertion does not check the claim, so dropping the reason the manager needs to fix the call would not fail any test. Direction: make the needles verdict.py's own reasons, `"no ## Verdict heading"` for the "no verdict block" row and `"cannot read report"` for the "missing file" row. Precondition: at the tip, stderr contains `no ## Verdict heading` (`scripts/verdict.py:264`) and `cannot read report: ...` (`scripts/verdict.py:333`). Under the break above, stderr holds only `<path>: unparsed` and both rows fail. Add a mutation row for the break.
2. `scripts/rework.py:13-16` - contract (text) - The header says "Checks, all before anything is written: the row exists and its ticket file reads; --text agrees with the gate and the report; the report parses; ...". The run-pass.py header the diff adds (`scripts/run-pass.py:98`) says this header "states ... the order of its checks". The code's order is different. First comes the gate and `--text`-with-non-review check (`scripts/rework.py:249-252`), then the row and ticket, then the parse, then the word check (`:238`). The `--text` agreement with the report's `text-only` key comes only after the word check (`:240`). So a review APPROVE report with `--text` exits 3, while the header's order says 2. Why it matters: a doc sentence the diff adds that the code contradicts. Facts to keep: all checks run before anything is written; the row exists and its ticket file reads; --text agrees with the gate and the report; the report parses; its word is the gate's bounce word; a Required fixes item for the task (suite: under `### <id>`); each `criterion: <n>:` is within the list. Direction: replace lines 13-16 with exactly:
   "Checks, in this order, all before anything is written: the gate is review, acceptance-test, or
   suite, and --text comes only with review; the row exists and its ticket file reads; the report
   parses; its word is the gate's bounce word; for review, --text agrees with the report's `text-only`
   key; it has a Required fixes item for the task (for suite, under `### <id>`); each `criterion: <n>:`
   is within the Acceptance criteria list."

## Acceptance criteria

1. N = K + 1 outside fences, not reworkCount: pass. `rework.py:271` uses `rework_sections`, which is fence-aware. `test_n_counts_headings_outside_fences_not_reworkcount` uses reworkCount=7 with two headings plus a fenced one, expects N=3, and has the rejected-alternative break recorded.
2. Source line and checklist: pass. Code is at `rework.py:272-286`. The `test_passed_tips` rows cover none, acceptance-test recording branchTip as review, carry-and-drop, and the Re-spec void. `test_review_section_and_row` covers the verbatim copy and the `tip:` source. The branchTip fallback for a missing `tip:` is in the code (`:278`) but no test reaches it: `verdict.parse` requires `tip` on REQUEST_CHANGES and IMPL_DEFECT and `sha` on FAIL, which the implementer also notes. Accepted as unreachable.
3. Suite group only, passed tips none, bounced tip from `sha:`: pass (`:267`, `:273`, `:278`; `test_suite_copies_only_its_group`).
4. criterion rewrites and past-the-list: pass. `apply_criteria` validates every edit before applying any. `test_criteria_rewrites`, `test_new_criterion_without_anchor_goes_last`, and `test_criterion_past_list_writes_nothing` (byte-identical check) cover it.
5. --text bookkeeping: pass (`:299-303`, `test_text_flag`). The lint really runs for both heading forms.
6. Flag agreement and --rebase: pass (`:251`, `:240`, argparse; `test_flag_must_agree_with_report`, 5 rows, byte-identical check).
7. Unparsed exits 2, non-bounce word exits 3, no fixes exits 3: the code passes (`:234-243`, `:268`). The test does not check verdict.py's reason (finding 1).
8. Missing ticket or row exits 2; a lint error exits 4 with the section kept and the row unchanged: pass (`test_missing_ticket_and_row`, `test_lint_error_keeps_section_and_row`).
9. Driver unchanged: pass, by reading. The handoff texts match the base: `str(CriterionError(k))` gives "criterion k past the list", and the lint text is `ticket-lint after Rework {n}: {first}`. The no-fixes, cap, and threshold handoffs still come first. Warnings go through `warn=self.log` before `set_row`, the same order as `lint_ticket`. The row is set once through `Pass.set_row`. The suite bounced tip is now `v.keys["sha"]`, which on_suite has already checked against branchTip, the value it passed before. The new `test_bounce_sets_row_once` and `test_no_required_fixes_hands_off_before_the_cap` are present, and no existing assertion is edited. I did not run test_run_pass.py (review runs no acceptance tests); the implementer's record shows 112 OK.
10. manage.md: pass. Rework in place calls `rework.py append` with the 0/2/3/4 table and points to the header. The hand-written path stays. `test_allow_coverage.py` (19 OK) and `test_load_budget.py` (4 OK) pass in my lint run. The prose agrees with the header except the gap noted below (non-blocking).
11. No INVARIANTS.md regressions: pass (see below).

## Invariants touched

- Merging stays gated: holds. rework.py calls only `ticket-lint.py` and `graph.sh set`, and makes no gh calls.
- Rules agree across agents: holds. A grep of agents/, commands/, pipelines/, references/, docs/, and README found no other statement of the Source line or passed-tips format. manage.md's Text-only, Rebase, and ESCALATE hand paths are unchanged and still consistent.
- Plugin paths stay portable: holds. The call uses `${CLAUDE_PLUGIN_ROOT}/scripts/rework.py`, and `allow.sh:91` has the rule.
- State upgrades are never skipped: not touched. No state format changes.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section is skipped.

## Non-blocking notes

- `commands/manage.md:898-899`: "Exit 2 (...): nothing is written; fix the call, or write the section by hand". This leaves out the failed-`graph.sh set` exit 2, after which the section stays (the rework.py header states this). In that case a manager following the prose could write a second, hand-made section. graph.sh refuses the set only when the copied items are all ticked, which a gate's `- [ ]` Required fixes do not produce, so I found no production-reachable trigger. Consider adding "(a failed `graph.sh set` keeps the section; set the row by hand)".
- `commands/manage.md:881-890`: step 1 still opens with the generic "Append `## Rework N` ... Findings ..." paragraph, and the review/acceptance-test/suite call comes after it. It stays true as the exit-2 fallback, but putting the call first would make it harder to misread as two writes.
- `scripts/rework.py:208-209`: a `criterion: new:` on a ticket with no Acceptance criteria items raises CriterionError("no criteria list"). That gives exit 2 with "criterion no criteria list past the list". This was moved unchanged from run-pass.py.
- Out of scope (implementer's finding, confirmed by reading): `scripts/ticket-lint.py` does not skip fences when numbering `## Rework` sections, while graph.sh and `verdict.fence_map` do.

## Coverage

- Read all of rework.py, all of test_rework.py, and the full run-pass.py, manage.md, and test_run_pass.py diffs. Read the run-pass.py `Pass` helpers (`set_row`, `write_ticket`, `lint_ticket`, `on_review`, `on_acceptance`, `on_suite`), verdict.py's header and Unparsed sites, graph.sh's set refusals, and design M6's rework.py contract, behavior rules, and caller table.
- Lint: `commands.lint` passed. shellcheck is not installed locally, so the command skipped it (REPO.md Tooling gaps). migration-check passed.
- `mutation-items.sh check` over origin/main with implementer report 5: exit 0, nothing printed, hash current. No acceptance-test report exists, so no `--skip-hash`. Claim rows read: all match their assertions except the test_rework.py:262 "reason on stderr" row (finding 1).
- No UI in the diff, so no inspection. REVIEW.md does not exist. REPO.md Review checklist: I applied Every diff (no REPO.md field or state format change, plugin paths, rule consistency), Engine prompts (the manage.md call runs from the manager, and its inputs are the report path and gate it holds), and Scripts (usage header vs argparse and exits, which repo each subprocess runs in; no destructive step).
- Tests not run: test_rework.py and test_run_pass.py are acceptance tests. I judged them by reading and by the implementer's record.

## Required fixes

- [ ] tests/acceptance/test_rework.py:267 - Assert verdict.py's own reasons: needle `"no ## Verdict heading"` for the "no verdict block" row and `"cannot read report"` for the "missing file" row. Breaking `scripts/rework.py:237` to `raise UsageError(f"{report}: unparsed")` must fail both rows: before the break stderr holds the reason, after it holds only `<path>: unparsed`. Record the break in Mutation checks.
- [ ] scripts/rework.py:13 - (text) Replace header lines 13-16 with exactly:
  "Checks, in this order, all before anything is written: the gate is review, acceptance-test, or
  suite, and --text comes only with review; the row exists and its ticket file reads; the report
  parses; its word is the gate's bounce word; for review, --text agrees with the report's `text-only`
  key; it has a Required fixes item for the task (for suite, under `### <id>`); each `criterion: <n>:`
  is within the Acceptance criteria list."

## Verdict
verdict: REQUEST_CHANGES
tip: 78bb6cee54f1807b104aac5a408cdb98516ee16c
text-only: no
