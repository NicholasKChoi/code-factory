# ENG-279 implementer report 7 (Rework 1)

- Ticket ENG-279, branch `eng-279-port-pr`, tip `6bc38130e2ffbc72f770ae693aac0981d69225cd`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-279-port-pr`.
- One commit on top of `0cb70d55`: `test: check pr model inputs and the saved body text`.

## Files touched
- `tests/acceptance/test_pr_model.py`: new `ModelFileTest` (builds a `PrModel` on a fresh `Scratch`, calls `world()`, collects every model input's argv); imports `Scratch` and `load_model`; adds a `MODEL` path constant.
- `tests/acceptance/test_pr.py`: `test_the_stale_body_path_is_next_py_called_with_the_report_arguments` now also asserts the file at `path` reads `<!-- stale-body head: {SHA} -->\n## Summary\nhello\n`.

## Checklist done
- [x] test_pr_model.py: `ModelFileTest.test_inputs_cover_every_subcommand_and_a_usage_error` asserts `{"title","create","body","footer","base"} <=` the first argv elements and `[]` among the argv values.
- [x] test_pr.py:204: the saved-file text assertion.

## Tests run
- `python3 -m unittest discover -s tests/acceptance -p test_pr_model.py`: 130 tests OK.
- `-p test_pr.py`: 32 tests OK. `-p test_allow_coverage.py`: OK. `py_compile` of the changed files and `scripts/pr.py`: OK.
- Full `commands.lint` and the full suite were not rerun; only test files changed, and pr.py is untouched.

## Pre-existing tests edited
- `test_pr.py:test_the_stale_body_path_is_next_py_called_with_the_report_arguments`: one assertion added, none changed or removed; the ticket's Rework 1 asks for it.

## Doc claims
None added. The new test has no docstring or comment.

## Pinned outputs
None.

## Deviation from the Rework text
The recorded break in the fix (delete the `footer` and `footer-without-marker` inputs, transitions, and `impossible` entries from `pr.json`) cannot reach the subset assertion. The model then fails `load_model` ("not reachable from initial: footer-spliced") before the test body runs, and the module cannot even import since the model classes are generated at import. I broke the same claim another way: the `input_footer` and `input_footer_without_marker` methods return a `base` argv. The set drops `footer`, and the assertion at `test_pr_model.py:416` fails with `{'create','frob','body','base','title'}`.

## Mutation checks
`at 6bc38130e2ffbc72f770ae693aac0981d69225cd 3fbeb086d44e4f98` (from `mutation-items.sh`). `pr.json` is skipped by it ("unrecognized test file kind"); the model rows were covered in implementer-5. Breaks ran in the `mutate-279` scratch (stdlib only, no install or codegen), each reset with `git checkout --` plus `git diff --exit-code`, scratch removed. `tree-record.py` on the task checkout before and after: status listing empty, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (the before-record was taken after the commit).

Breaks run at this tip:

| item | break | alternative / claim | failing line |
|------|-------|---------------------|--------------|
| tests/acceptance/test_pr.py:204 | `scripts/pr.py:238` writes `f.read()` without the head-line prefix | the saved file lacks `<!-- stale-body head: <sha> -->` | tests/acceptance/test_pr.py:204 |
| tests/acceptance/test_pr_model.py:413 | `input_footer` and `input_footer_without_marker` return a `base` argv | claim: every subcommand has an input | tests/acceptance/test_pr_model.py:416 |
| claim tests/acceptance/test_pr_model.py:413 a usage error has an input | `input_no_arguments` returns `["frob"]` instead of `[]` | an empty argv is an input | tests/acceptance/test_pr_model.py:417 |
| tests/acceptance/test_pr_model.py:416 | same as the 413 break | every subcommand | tests/acceptance/test_pr_model.py:416 |
| tests/acceptance/test_pr_model.py:417 | `input_no_arguments` returns `["frob"]` | usage error | tests/acceptance/test_pr_model.py:417 |
| tests/acceptance/test_pr.py:33 | `scripts/pr.py` create runs `gh pr ready 57` after the create | a gh call other than create/view/api | tests/acceptance/test_pr.py:33 |
| tests/acceptance/test_pr.py:413 | `gh_call_problem` returns None for every call | the test's rows | tests/acceptance/test_pr.py:425 |
| tests/acceptance/test_pr.py:424 | `gh_call_problem` always flags `pr create` (flags the draft create) | row 1 (draft create passes) | tests/acceptance/test_pr.py:425 |
| tests/acceptance/test_pr.py:425 | `gh_call_problem` returns None for a create without `--draft` | row 2 (create without draft is flagged) | tests/acceptance/test_pr.py:425 |
| claim tests/acceptance/test_pr.py:413 views and api calls pass | drop the `pr view` allowance; separately drop the `api` allowance | views pass; api passes | tests/acceptance/test_pr.py:425 |
| claim tests/acceptance/test_pr.py:413 `pr ready` and `pr merge` fail | allow `pr ready`; separately allow `pr merge` | each is flagged | tests/acceptance/test_pr.py:425 |
| claim tests/acceptance/test_pr.py:413 other subcommands fail | `gh_call_problem` returns None for the fallthrough (`issue list`) | `issue list` flagged | tests/acceptance/test_pr.py:425 |
| tests/acceptance/test_pr.py:429 | create `scripts/pr.sh` | pr.sh absent | tests/acceptance/test_pr.py:430 |
| tests/acceptance/test_pr.py:437 | `usage()` prints the usage block with `pr.py` replaced by `pr.sh` | `usage: pr.py` block | tests/acceptance/test_pr.py:437 |
| tests/acceptance/test_pr.py:440 | `pr.json` origin.commit = a root-less orphan commit (not an ancestor of HEAD) | ancestor of HEAD | tests/acceptance/test_pr.py:448 |
| claim tests/acceptance/test_pr.py:440 the origin tree has pr.sh | origin.commit = the repo's root commit | tree holds pr.sh | tests/acceptance/test_pr.py:450 |
| claim tests/acceptance/test_pr.py:440 the origin tree has no next.sh | origin.commit = `d967e1e4^` (holds next.sh) | no next.sh | tests/acceptance/test_pr.py:451 |
| tests/acceptance/test_pr.py:450 | origin.commit = the root commit | pr.sh in origin tree | tests/acceptance/test_pr.py:450 |
| tests/acceptance/test_pr.py:451 | origin.commit = `d967e1e4^` | no next.sh | tests/acceptance/test_pr.py:451 |
| tests/acceptance/test_pr_model.py:130 | `footer()` first runs `gh issue list` (`test_py_footer_from_patch_down`) | gh call rule over the model log | tests/acceptance/test_pr_model.py:130 |
| tests/acceptance/test_pr_model.py:421 | create `scripts/pr.sh` and remove `scripts/pr.py` (two breaks) | pr.sh gone, pr.py exists | tests/acceptance/test_pr_model.py:422 and :423 |
| tests/acceptance/test_pr_model.py:422 | create `scripts/pr.sh` | pr.sh gone | tests/acceptance/test_pr_model.py:422 |
| tests/acceptance/test_pr_model.py:423 | rename `scripts/pr.py` away | pr.py exists | tests/acceptance/test_pr_model.py:423 |

The remaining items of the list (test_pr.py:430, 432, 434, 436, 438; claims on 432) are covered by the same driver run: `pr.sh` created fails 430; `usage()` exit 1 fails 434; a `pr.sh:` message prefix fails 436; the `pr.sh` block fails 437; a `gh pr view` inside `usage()` fails 438 (and 33). The break driver was `/tmp/implementer-279/mut.py`, run in `mutate-279`; its output matched each failing line above. Rows from implementer-5 for these items are kept at their new line numbers.

## Codegen, build, lint
No codegen or build. `py_compile` OK, `test_allow_coverage.py` OK; the full lint was not rerun (see Tests run).

## Invariant check
Merging stays gated, rule agreement, and portable paths: unchanged, since only test files changed.

## Unverified assumptions
None added.

## Defects, out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 6bc38130e2ffbc72f770ae693aac0981d69225cd
