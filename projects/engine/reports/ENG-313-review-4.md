# ENG-313 review 4

- Branch eng-313-merge-trailer-cr, tip cc924c4343a8f601aac890c49c7d2aa41dbaf395, base origin/main (not stacked). Full review (first review of this ticket).
- Diff: scripts/merge.py (2 lines), tests/acceptance/models/merge.json (2 inputs, 2 transitions), tests/acceptance/test_merge_model.py (2 input methods, removal of the two generated `test_sh_*_cr` tests).

## Blocking findings

None.

## Acceptance criteria

1. `run` with a CR trailer exits 2, trailer usage error plus usage text, no gh call, no `declined` line: **pass**. scripts/merge.py:161 now rejects `\r` with the same message as line 154 (`check_qualify`). Transition merge.json:107 asserts exit 2, `stdout: []` (so no `declined` line), the stderr message and usage lines, and `to: "="` from `idle`, where `is_idle` is `holds([])`: the gh stub logged no call and the project tree equals FILES (test_merge_model.py:139-162). The base behavior is in the implementer's record: the base check restored fails at tests/acceptance/modelcheck.py:371 (the exit-code assertion) with `3 != 2`. That matches the base's `check_run` (origin/main scripts/merge.py:161, `"\n" not in trailer` only), after which `prepare` fails and `run` exits 3 with `declined ... merge-failed`.
2. `decline` with a CR detail exits 2, detail usage error, writes no file: **pass**. scripts/merge.py:167. Transition merge.json:111 asserts the same, and `is_idle` checks that the tree is unchanged, so no run-log line was written. The base break fails at modelcheck.py:371 with `0 != 2` (accepted at the base).
3. Existing line-feed rows keep their assertions and pass: **pass**. The diff leaves the `usage-trailer-newline` and `usage-detail-newline` inputs and transitions untouched. The implementer ran test_merge_model.py with 101 passing. I ran no acceptance tests (role rule).
4. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Merging stays gated (scripts/**): **holds**. The change only rejects more input in the arg check, before any gh call. It adds no new `gh pr` call.
- Rules agree across agents: the diff touches no agents/, commands/, pipelines/, or references/ path. references/manage/prs.md:105-118 handles a `run` exit other than 0 or 3 (an `issue:` line, then the exit-3 path), so callers already cover exit 2. No prompt states a character rule for the trailer or detail. The module docstring (scripts/merge.py:40 area, "a trailer holding a line break") stays true. **Holds.**
- Plugin paths stay portable: not touched. **Holds.**

## Spec-checklist

- No new gh pr create, ready, or merge call: confirmed.
- Scope: merge-message.py and the `qualify` and `refresh` checks are unchanged, as the ticket requires. No other `"\n" not in` site for trailer or detail exists in merge.py (grep: lines 154, 161, 167 only, and 154 already checked `\r`).
- No open questions answered with a constant. Names match their siblings (`usage-*-cr` next to `usage-*-newline`).

## Bug record

The implementer's report records each regression row failing at the base behavior, on the exit-code assertion that names the bug (modelcheck.py:371), with the base's own one-sided check restored. The fix lands at the cause the ticket names (`check_run` and `check_decline`), not in `prepare` or in `Run.main`.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-313-implementer-3.md` exited 0. Its only output was `skipped tests/acceptance/models/merge.json: unrecognized test file kind`, and it printed no stale-hash line. Checked by reading:
- The added items are the two transition rows (merge.json:107 and :111). Each has a break (the base check restored) whose failing line is the row's own exit-code assertion. The two input methods are fixtures that these rows drive.
- The generated test names (`test_py_usage_trailer_cr`, `test_py_usage_detail_cr`) claim a usage error on a CR value. The exit-2 assertion that fails under each break checks that claim.

## Doc claims

The test-file comment at test_merge_model.py:271-272 says the historical merge.sh accepts a CR in the trailer and the detail. That is true: at the model's origin commit, merge.sh:143 and :148 test only `$nl`, while :136 (checks) tests both. This comment explains why the two sh tests are removed, which a reader would otherwise put back, so it meets the comment bar.

## Lint

I ran the full `commands.lint` in the scratch: bash -n, py_compile, shellcheck (present, no output), test_allow_coverage (20 OK), test_load_budget (8 OK), and migration-check. All clean.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Conventions

- merge.py:161 and :167 match the existing `\r` check at merge.py:154 word for word.
- The new rows and inputs match their `-newline` siblings (merge.json:106/110, test_merge_model.py:222-230).

## Non-blocking notes

- test_merge_model.py:271-274 removes the generated `test_sh_*_cr` methods with a module-level `delattr` loop. No other model test does this, and modelcheck.py:300-310 has no per-impl exclusion. It works, and the comment states why. If more ported-script fixes need py-only rows, a modelcheck-level way to mark a transition py-only (for example a field in the model JSON) would be cleaner than repeating the loop. This is a follow-up, not a finding.
- The first cell of each row in the implementer's mutation table carries the item `file:line` plus a description, not the `file:line` alone. The script did not parse it, because it skips the JSON kind. Reading the table is enough here.
- mutation-items.sh does not recognize model JSON files, so model rows always fall back to a hand check. This is a possible engine follow-up (scripts/mutation-items.sh).

## Coverage

- Reviewed: scripts/merge.py (diff plus the check_* functions and docstring), tests/acceptance/models/merge.json, tests/acceptance/test_merge_model.py (whole file), tests/acceptance/modelcheck.py (generation and transition runner), the historical merge.sh at the model's origin commit, scripts/merge-message.py's trailer check, and references/manage/prs.md (the `run` and `decline` callers).
- No REVIEW.md in the repo. REPO.md Review checklist: I applied Every diff and Scripts. The diff changes no REPO.md field and no state format, and it adds no destructive step.
- UI inspection did not run: `commands.preview` is empty, and there is no browser UI.
- LSP was not available, so I found callers with grep.

## Verdict

verdict: APPROVE
tip: cc924c4343a8f601aac890c49c7d2aa41dbaf395
