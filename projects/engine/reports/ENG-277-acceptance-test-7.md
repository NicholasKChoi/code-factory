# ENG-277 acceptance-test 7

## Tests written
- `tests/acceptance/test_merge_message.py` `MergeMessageAllowTest.test_script_resolves_to_the_python_file_and_only_its_rule_is_listed`: pins criterion 9. `scripts/merge-message.sh` is absent, `plugin.script_cmd("merge-message", "clean")` resolves to `merge-message.py`, and `allow.py --print` lists exactly one merge-message rule, the `python3` one.

## Results
- Ran `test_merge_message*.py` (73 tests, OK) and `test_allow*.py` (64 tests, OK) through `run.sh`. `commands.acceptanceSetup` is empty.
- Commit: 136b90994a460aacb7f97c64814531a1ea6f553d.
- Lint: `py_compile` on the edited file passed. I did not run the full `commands.lint`.

## Skipped tests
None seen in the runs.

## Mutation checks
All in scratch `mutate-eng-277`, provisioned with no commands (stdlib only). I copied the test file in and committed it there. Each break was reset with `git checkout -- <file>` and `git diff --exit-code`.
- `scripts/plugin.py:32` `RENAMES` maps `merge-message` to `decided` (a working wrong resolution). The `script_cmd` equality assertion failed: `decided.py` != `merge-message.py`.
- `scripts/allow.py:111` the `.sh` file-exists condition became `if True`, so a `.sh` rule is always emitted. The rules-list equality failed because a `bash ... merge-message.sh` rule was extra.
- `scripts/allow.py` BASE entry `("merge-message", " *")` removed. The rules-list equality failed: `[]` != the python rule.
- A stub `scripts/merge-message.sh` was added. The `assertFalse(os.path.exists(...))` assertion failed with `True is not false`. I removed the stub afterwards.
- Two earlier attempts at the first break used an alternative whose target file did not exist (`merge`, `stale-body`, `graph`). They raised FileNotFoundError, not an assertion failure, so I discarded them. The `decided` break is the one that counts.
- `tree-record.sh` on the task checkout before and after: ` M tests/acceptance/test_merge_message.py`, hash `7d086c6a53a24ecb0c786bb6222aa2b8501a9301`. The two match. The scratch was removed.

## Failures
None. One first-draft failure was my own filter: it matched `merge-message` in the worktree path. I fixed it to match `/merge-message.`.

## Criteria not expressible
None.

## Verdict
verdict: PASS
tip: 136b90994a460aacb7f97c64814531a1ea6f553d
