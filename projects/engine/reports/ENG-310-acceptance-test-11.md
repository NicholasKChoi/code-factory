# ENG-310 acceptance-test 11

Tip checked: `192e98b1048ac60f070404e54f0d086921e0db13` (the reviewed tip). Harness: `tests/acceptance`, run with `python3 -m unittest discover -s tests/acceptance -p <file>`. `acceptanceSetup` is empty. The run was not root (uid 1000).

## Tests written

None, and no commit. The implementer's spec files already cover every ticket criterion through the real boundary. I read `test_allow.py` (`AllowPruneTest`) and `test_prune_sh_rules_migration.py` and found no uncovered criterion or public surface. I added no test, so I ran no mutation checks, and nothing was committed. I changed no files, so the `tree-record.py` and `mutate-<id>` scratch steps did not apply.

Coverage the existing specs give, by criterion:
- 1, 2, 3 (`test_allow.py` `AllowPruneTest`):
  - removal only while the `.sh` is missing;
  - order and content of kept entries;
  - the symlinked scripts dir;
  - the `pruned N rule(s)` output;
  - `--print`;
  - `--user`;
  - rerun idempotence with no `.tmp` file;
  - an absent or empty file;
  - invalid JSON and a non-git repo dir;
  - the wrong-type exit 1 rows;
  - `--prune` with an adding flag exits 2.
- 4 to 8 (`test_prune_sh_rules_migration.py`):
  - the settings-file contents case;
  - the result and rerun case;
  - the not-writable cases (permission bits), the rerun after the owner's command, and a file with nothing to prune beside a stale one;
  - the root-safe failed-write case;
  - the unreadable selected file;
  - the unresolvable code repo or missing script;
  - the wrong argument count;
  - the `state-version` and `upgrade-plan` case.
- 9 (docstring): review reads it. `test_allow_coverage.py` and `test_load_budget.py` pass.

## Results

| Spec file | Tests | Result |
|---|---|---|
| `test_allow.py` | 33 | OK |
| `test_prune_sh_rules_migration.py` | 10 | OK |
| `test_python_allow_rules_migration.py` (existing, same component) | 17 | OK |
| `test_allow_coverage.py` | 20 | OK |
| `test_load_budget.py` | 8 | OK |

The harness ran. Every test passed.

## Skipped tests

None skipped. The permission-bit tests carry `skipIf(IS_ROOT)` ("root ignores permission bits", a permitted condition). The run was not root, so they ran and passed. The root-safe failed-write case ran too.

## Mutation checks

None. I added no tests, rows, or assertions. The implementer's own mutation record on these specs is review's to check.

## Criteria not expressible

None. The pre-write writability check is tested only by permission bits, as the ticket's Unverified assumption states.

## Verdict
verdict: PASS
tip: 192e98b1048ac60f070404e54f0d086921e0db13
