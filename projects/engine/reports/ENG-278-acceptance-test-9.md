# ENG-278 acceptance-test 9

Task checkout: `.claude/code-factory/worktrees/eng-278-port-stale-body`, tip before my work 5e4370c.

## Tests written

The implementer's spec files already cover the model, the usage matrix, the check/sweep/resolve/unsaved lines, the automerge detail text and the old-`.sh` decline line. I added only what they leave uncovered, in `tests/acceptance/test_stale_body_port.py`:

- `test_script_cmd_resolves_stale_body_to_the_python_script` pins that `script_cmd("stale-body", ...)` returns the `.py` argv and that `scripts/stale-body.sh` is gone (criterion 7).
- `test_script_runs_directly_through_its_shebang_and_exits_2_on_a_usage_error` pins that `scripts/stale-body.py` is executable and exits 2 when run directly (criterion 2, no exec of anything).

## Results

- Run: `test_stale_body_port`, `test_stale_body`, `test_stale_body_model`, `test_automerge`, `test_merge` and `test_plugin`, through `run.sh`. 324 tests, OK, 0 skipped. `commands.acceptanceSetup` is empty.
- Lint pieces: `py_compile` of the new file, `test_allow_coverage` and `test_load_budget` all OK.
- Commit: 91e9df27dc8f562c9e20c9fcf3173ce29fd1485b (test file only).

## Skipped tests

None.

## Mutation checks

Every break ran in the scratch `mutate-ENG-278`. The scratch needed no provisioning (stdlib only), and I copied the new test file into it. Each break was reset with `git checkout -- <file>` followed by `git diff --exit-code`, and the scratch was then removed.

| Break | Test or assertion | Failing assertion |
|---|---|---|
| `scripts/stale-body.sh` created beside the `.py` | `test_script_cmd_resolves...`, the `assertFalse(exists(.sh))` | `True is not false` |
| `scripts/plugin.py:45` returns `"python3"` instead of `sys.executable` (the rejected alternative) | `test_script_cmd_resolves...`, the `assertEqual(cmd, ...)` | list differs |
| `chmod -x scripts/stale-body.py` | `test_script_runs_directly...`, `assertTrue(os.access(.., X_OK))` | `False is not true` |
| `scripts/stale-body.py:54` `sys.exit(2)` changed to `sys.exit(1)` | `test_script_runs_directly...`, `assertEqual(returncode, 2)` | `1 != 2` |
| `scripts/stale-body.py:52` prefix changed to `stale-body: ` | a draft `assertIn("stale-body.py", stderr)` | still passed, because the usage lines print the name |

The draft `assertIn` could not be failed by any break, so I deleted it. `UsageTest` in `test_stale_body.py` already covers that criterion.

`tree-record.py` on the task checkout before the scratch:
- Listing: `?? tests/acceptance/test_stale_body_port.py`.
- Hash: 791de7272c13460a04c097145c52738510abc970.

After the checks and removing the scratch:
- Listing: the same.
- Hash: c9c1e7eae0ca036f351cccf4cecc6c07b88463c6.

The two hashes differ only because I deleted the `assertIn` line in the task checkout between the two records. The scratch breaks never touched it. After the commit the tree-record hash is 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f.

## Failures

None.

## Criteria not expressed

- The `could not start` branch of `automerge.stale_body` (`stale-body.py check could not start`). The `.py` runs under `sys.executable`, so no fixture makes the `OSError` happen through the real boundary. Its `exited <code>` sibling is covered by `test_automerge.py`.
- The criterion that no prompt or doc names `stale-body.sh`, and that call lines use the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/stale-body.py"` form. CLAUDE.md forbids tests that assert wording in command, agent or pipeline files. A grep of the tree finds `stale-body.sh` only in `test_merge.py` (the old-name decline row) and in the model JSON.

## Verdict
verdict: PASS
tip: 91e9df27dc8f562c9e20c9fcf3173ce29fd1485b
