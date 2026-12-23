# ENG-279 review 8

Branch `eng-279-port-pr`, tip `6bc38130e2ffbc72f770ae693aac0981d69225cd`, base `origin/main`
`5351180519d178bd78d64707de780835537982d9`. This is a rework of the tip I bounced in review 6
(`0cb70d55`). That rework was not text-only. I reviewed the delta `0cb70d55..6bc38130`, which has one
commit and touches only `tests/acceptance/test_pr.py` and `tests/acceptance/test_pr_model.py`. I also
re-checked the test files across the whole branch, re-ran the lint and the mutation-items check, and
re-checked criteria 2 and 4, the two that failed in review 6.

## Blocking findings

None.

## Required fixes landed

1. Review 6 asked for a model-inputs test at `test_pr_model.py:403`. It landed:
   `ModelFileTest.test_inputs_cover_every_subcommand_and_a_usage_error` (`test_pr_model.py:404-417`). It
   has the shape of `test_checkout_model.py:540-558`. It builds a `PrModel` on a fresh `Scratch` and
   calls `world()`. It collects `input_*()[0]` for every `load_model(MODEL).inputs` id, then asserts the
   subset of first arguments and `[] in argv.values()`.
   - The break I dictated in review 6 cannot run. Deleting the `footer` inputs and transitions from
     `pr.json` makes `load_model` fail (`footer-spliced` becomes unreachable), and that happens at import,
     before the assertion. My direction was wrong there.
   - The implementer's replacement break is a realistic wrong model: `input_footer` and
     `input_footer_without_marker` return a `base` argv. It fails :416. The `[]` claim has its own break
     (`input_no_arguments` returns `["frob"]`), which fails :417.
   - Both the item row and the claim row are recorded in implementer-7.
2. Review 6 asked for the saved-file assertion at `test_pr.py:195`. It landed at `test_pr.py:203-204`
   with the exact text I dictated. The stub never creates `path`, so the assertion fails when the file is
   absent or lacks the head line. The break (drop the head-line prefix at `pr.py:238`) is recorded as
   failing :204.

## Acceptance criteria

1. pass - unchanged since review 6. `pr.py` and `pr.json` are untouched by the delta.
2. pass - the new `ModelFileTest` covers the first clause (see Required fixes landed, item 1). The
   transition and mutation part was verified in review 6.
3. pass - unchanged (`pr.json` untouched).
4. pass - the stub-path clause now asserts the saved file's bytes (`test_pr.py:204`), along with the
   exit, the output line, and the stub argv. The exit 4 cases are unchanged.
5. pass - unchanged.
6. pass - the delta adds one assertion to the pre-existing-in-branch test
   `test_the_stale_body_path_is_next_py_called_with_the_report_arguments`, which the branch itself added.
   No pre-existing `origin/main` assertion changed.
7. pass - unchanged.
8. pass - `test_allow_coverage.py`: 20 OK in my lint run.
9. pass - unchanged (the delta touches no prose).
10. pass - unchanged (`pr.py` untouched).
11. pass - unchanged. origin.commit `5351180…` still equals `origin/main`.
12. pass - I ran the full `commands.lint` and it passed: `bash -n`, `py_compile`, shellcheck, allow
    coverage (20 OK), load budget (8 OK), and `migration-check`, exit 0. The suite result comes from the
    implementer's records: implementer-5 has the full suite, and implementer-7 has `test_pr.py` (32 OK) and
    `test_pr_model.py` (130 OK). Only test files changed since the full run.
13. pass - see Invariants.

## Invariants touched

- Merging stays gated: holds. `pr.py` is unchanged since review 6, and its only PR-opening call is
  `gh pr create --draft`.
- Rules agree across agents: holds (no prose in the delta).
- Plugin paths stay portable: holds (no prose in the delta).

## Mutation record

- I ran `mutation-items.sh check` over `origin/main` with the implementer-5 and implementer-7 reports.
  It printed no missing items and no stale hash, and skipped `pr.json` as an unrecognized kind. The model
  rows are covered by implementer-5's table, which review 6 read.
- By reading: the failing lines for the new items (:204, :416, :417) are each item's own assertion.
- The implementer-7 paragraph that covers test_pr.py:430-438 "by the same driver run" is prose, not
  table rows. The script accepted these items through the rows that implementer-5 kept. That code and
  those tests did not change after the record.

## Bot reconciliation

`REPO.md` has no `reviewBot` block; skipped.

## Non-blocking notes

- These notes from review 6 still stand, unchanged:
  - the `failed: <OS error>` change for an unreadable graph;
  - the `refused` state name;
  - no regression test for criterion 3's pattern rule (the checkout sibling has
    `test_no_pattern_names_an_interpreter_or_the_script_extension`);
  - the `cond or usage(...)` style.
- `ModelFileTest.input_argv` inlines `load_model(MODEL)`, where the sibling keeps it in `setUp`. With a
  single test in the class, this is fine.

## Coverage

- Reviewed the delta in full: `test_pr.py` and `test_pr_model.py`.
- Re-checked the branch's test-file diffs against the Bar; nothing outside the delta changed since
  review 6.
- I ran no acceptance tests.
- No UI inspection: `commands.preview` is empty and there is no UI.
- REPO.md checklist: applied "Every diff". "Scripts" and "Engine prompts" do not apply to the delta,
  since no script or prompt changed.

## Verdict
verdict: APPROVE
tip: 6bc38130e2ffbc72f770ae693aac0981d69225cd
