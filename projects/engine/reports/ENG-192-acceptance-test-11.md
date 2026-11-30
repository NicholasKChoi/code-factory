# ENG-192 acceptance-test 11

Harness: `tests/acceptance` (unittest on fixture.py). Ran in the task checkout.

## Tests written

Commit acc927eed8579a7ca6254b53719e85f29c0bba6a, file `tests/acceptance/test_mutation_items_stamp.py`. The implementer's spec files already cover the `at` first line, commit-equality, deletion, and the verdict.py rules, so these only fill the gaps.

- `test_hash_covers_the_path_not_only_the_content`: the same content under a different test path changes the hash. Pass.
- `test_untracked_non_test_file_leaves_the_hash_alone`: untracked non-test files do not change it. Pass.
- `test_directory_symlink_under_a_test_dir_follows_its_target`: a directory symlink under `tests/` exits 0, and its target change changes the hash. Pass.

## Runs

- `test_mutation_items*.py`: 19 tests, OK.
- `test_verdict.py`: 23 tests, OK.
- Lint: only `py_compile` of my file ran (OK). The full `commands.lint` was not run.

## Mutation checks

All three ran in the `mutate-ENG-192` scratch. Provisioning: none needed (no dependencies, no acceptanceSetup). I copied my test file in and committed it there.

| break | test | failing assertion | reset |
|---|---|---|---|
| `scripts/mutation-items.sh` `state_hash` digest line, path dropped from the digest | path test | `assertNotEqual`: '8d73d9ca5ee8a6dc' == '8d73d9ca5ee8a6dc' | yes |
| `scripts/mutation-items.sh` `state_hash` set comprehension, `language(p) is not None` replaced by `True` (the alternative: hash every changed file) | non-test test | `assertEqual`: 'cd26edee2098f0e1' != 'c99cf4af32d7b9e1' | yes |
| `scripts/mutation-items.sh` `directory_state`, symlink target dropped (marker only) | symlink test | `assertNotEqual`: 'f59a37a3add8f52d' == 'f59a37a3add8f52d' | yes |

Each break failed only its own test. Each reset was checked with `git diff --exit-code`.

`tree-record.sh` on the task checkout, before the scratch and after removing it:
```
?? tests/acceptance/test_mutation_items_stamp.py
hash 842457b3039828784d2bdde18db08dba9137ce0b
```
The two outputs match.

## Not expressed in this harness

The agent-prose criteria (implementer.md and review.md wording, the guide.md row) are review-checked prose. Per CLAUDE.md I do not test wording.

## Verdict

verdict: PASS
tip: acc927eed8579a7ca6254b53719e85f29c0bba6a
