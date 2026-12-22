# ENG-267 implementer report (Rework 1)

- Ticket: ENG-267 (Port allow.sh to allow.py with both rule forms; resolve the script calls in migrations 001 and 005)
- Branch: `eng-267-allow-py`
- Tip: `e2a4dc832a7f967c395330cfce457f6bb55033f1` (one commit on top of the reviewed tip fcd2b0b)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-267-allow-py`
- Base: `origin/main` 7394354966d968f245c2a1d55e315537588ea7e6 (unchanged; the model's `origin.commit` stays correct)

Checkout: `checkout.sh task` reused the checkout at fcd2b0b. The checkout has no `origin/eng-267-allow-py` ref, so the own-commit check is skipped (common.md Checkouts, Skips). The tip stayed at fcd2b0b.

## Required fixes (Rework 1), each ticked in the ticket

- [x] `tests/acceptance/test_allow.py:298`: added `self.assertIn(f"Bash(bash {SCRIPTS}/lock.sh *)", allow[len(kept):])` as the new line 299. The preconditions hold: `scripts/lock.sh` exists, and `kept` holds no lock.sh rule. With `scripts/allow.py:111` changed to `if False:`, the test fails at test_allow.py:299 (see the table).
- [x] `scripts/allow.py:6`: replaced docstring lines 6-7 with the given text, word for word.

## Files touched (this pass)

- `scripts/allow.py`: docstring lines 6-7 only.
- `tests/acceptance/test_allow.py`: one assertion added in `AllowMergeTest`.

The other files listed in ENG-267-implementer-3.md are unchanged.

## Tests run

- `python3 -m unittest test_allow` (from tests/acceptance): 23 tests, OK.
- `commands.lint`, through run.sh: LINT-OK. That covers `bash -n`, `py_compile`, `shellcheck -S warning`, test_allow_coverage, test_load_budget, and migration-check.
- The new assertion encodes this invariant: a merge adds the `bash` rule of a script whose `.sh` exists, beside the `python3` rule.
- The full suite was not rerun for this two-line change. Its last full run was 100/100 modules at 327ce3b (report 3).

## Pre-existing tests edited

- `tests/acceptance/test_allow.py:AllowMergeTest.test_merge_keeps_existing_entries_adds_both_forms_and_a_rerun_is_byte_identical`: one assertion added, none changed. This test was added on this branch. The Rework 1 Required fixes call for the change.

## Doc claims

- `scripts/allow.py` docstring: "The base group, always allowed, is the plugin's bookkeeping scripts in the BASE table below and Read/Write/Edit inside the factory state dir. `--print` lists it." Each part holds against the code:
  - The base group is `BASE`, used in `rule_set`.
  - The Read/Write/Edit rules on `/{factory}/**` come from `rule_set`.
  - `--print` lists them because `main` prints `rule_set`.
- No other doc claims changed.

## Pinned outputs

None.

## Mutation checks

The table was built from this `mutation-items.sh` run (task checkout against `origin/main`), at the final tip: `at e2a4dc832a7f967c395330cfce457f6bb55033f1 5a13897b23e280e1`.

How the checks ran:
- Every break was re-run at e2a4dc8 in the scratch `mutate-ENG-267`, created with `checkout.sh scratch ... mutate-ENG-267 eng-267-allow-py eng-267-allow-py`. That covers the unshifted items too.
- The task checkout was clean and committed, so nothing was copied into the scratch.
- Provisioning: none. Everything is stdlib and there is no codegen.
- The breaks were applied by `/tmp/implementer-ENG-267-5/mutate.py`. It runs each test, records the innermost test-file frame of each FAIL, then runs `git checkout -- <file>` and `git diff --exit-code`. The model break (restore `scripts/allow.sh` from origin/main) was run by hand, then the file was removed and the tree checked clean.
- `tree-record.sh` on the task checkout gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, with an empty status listing, both before the scratch was created and after it was removed. The two records match.

All paths are under `tests/acceptance/`, except production files.

| item | break (file:line, change) | rejected alternative | failing assertion |
|---|---|---|---|
| tests/acceptance/test_allow.py:170 | scripts/allow.py:parse, message `allow.py:` -> `allow.sh:` | | tests/acceptance/test_allow.py:170 |
| tests/acceptance/test_allow.py:244 | scripts/allow.py:110 python3 rule append -> `pass` | | tests/acceptance/test_allow.py:252 |
| claim tests/acceptance/test_allow.py:244 every archived rule has its counterparts | scripts/allow.py:110 python3 rule append -> `pass` | | tests/acceptance/test_allow.py:252 |
| claim tests/acceptance/test_allow.py:244 nothing else is printed | scripts/allow.py:rule_set, extra `Glob(...)` state rule | | tests/acceptance/test_allow.py:252 |
| tests/acceptance/test_allow.py:247 | scripts/allow.py `WITH_MERGE = ()` | | tests/acceptance/test_allow.py:252 |
| tests/acceptance/test_allow.py:251 | scripts/allow.py:110 `{plugin.RENAMES.get(name, name)}.py` -> `{name}.py` | | tests/acceptance/test_allow.py:251 |
| tests/acceptance/test_allow.py:252 | scripts/allow.py:111 `.sh` check -> `if True:` | both forms always | tests/acceptance/test_allow.py:252 |
| tests/acceptance/test_allow.py:254 | scripts/allow.py:111 `.sh` check -> `if True:` | | tests/acceptance/test_allow.py:264 |
| claim tests/acceptance/test_allow.py:254 a bash rule is printed only while its sh exists | scripts/allow.py:111 -> `if True:` | | tests/acceptance/test_allow.py:264 |
| tests/acceptance/test_allow.py:264 | scripts/allow.py:111 -> `if True:` | | tests/acceptance/test_allow.py:264 |
| tests/acceptance/test_allow.py:265 | scripts/allow.py:111 -> `if False:` | | tests/acceptance/test_allow.py:265 |
| tests/acceptance/test_allow.py:266 | scripts/allow.py:111 -> any `.sh` in the dir | bash rule when any `.sh` exists | tests/acceptance/test_allow.py:266 |
| tests/acceptance/test_allow.py:268 | scripts/allow.py:47 `abspath` -> `realpath` | resolve() the symlink | tests/acceptance/test_allow.py:278 |
| claim tests/acceptance/test_allow.py:268 rules name the invocation path through a symlink | scripts/allow.py:47 `abspath` -> `realpath` | resolve() the symlink | tests/acceptance/test_allow.py:278 |
| tests/acceptance/test_allow.py:277 | scripts/allow.py:rule_set `script_rules(BASE)` -> `script_rules(())` | | tests/acceptance/test_allow.py:277 |
| tests/acceptance/test_allow.py:278 | scripts/allow.py:47 `abspath` -> `realpath` | resolve() the symlink | tests/acceptance/test_allow.py:278 |
| tests/acceptance/test_allow.py:287 | scripts/allow.py:merge `allow.extend(added)` -> `allow[:] = added` | | tests/acceptance/test_allow.py:296 |
| claim tests/acceptance/test_allow.py:287 merge keeps existing entries | scripts/allow.py:merge `allow[:] = added` | replace instead of merge | tests/acceptance/test_allow.py:296 |
| claim tests/acceptance/test_allow.py:287 adds both forms (python3) | scripts/allow.py:110 python3 rule append -> `pass` | | tests/acceptance/test_allow.py:298 |
| claim tests/acceptance/test_allow.py:287 adds both forms (bash) | scripts/allow.py:111 -> `if False:` (no bash rule emitted) | python3 rules only | tests/acceptance/test_allow.py:299 |
| claim tests/acceptance/test_allow.py:287 a rerun is byte identical | scripts/allow.py:merge, writes `data["runs"] += 1` | | tests/acceptance/test_allow.py:307 |
| tests/acceptance/test_allow.py:295 | scripts/allow.py:read_settings, keep only `permissions` | | tests/acceptance/test_allow.py:295 |
| tests/acceptance/test_allow.py:296 | scripts/allow.py:merge `allow[:] = added` | replace instead of merge | tests/acceptance/test_allow.py:296 |
| tests/acceptance/test_allow.py:297 | scripts/allow.py:merge `added = list(rules)` | | tests/acceptance/test_allow.py:297 |
| tests/acceptance/test_allow.py:298 | scripts/allow.py:110 python3 rule append -> `pass` | | tests/acceptance/test_allow.py:298 |
| tests/acceptance/test_allow.py:299 | scripts/allow.py:111 -> `if False:` | python3 rules only | tests/acceptance/test_allow.py:299 |
| tests/acceptance/test_allow.py:300 | scripts/allow.py:merge count `len(added)` -> `len(rules)` | | tests/acceptance/test_allow.py:300 |
| tests/acceptance/test_allow.py:301 | scripts/allow.py:merge `for r in added` -> `for r in rules` | | tests/acceptance/test_allow.py:301 |
| tests/acceptance/test_allow.py:305 | scripts/allow.py:merge, Read rules re-added on each run | | tests/acceptance/test_allow.py:305 |
| tests/acceptance/test_allow.py:307 | scripts/allow.py:merge, `runs` counter written | | tests/acceptance/test_allow.py:307 |
| tests/acceptance/test_allow.py:308 | scripts/allow.py:merge `os.replace` -> copy tmp to path | copy, not atomic replace | tests/acceptance/test_allow.py:308 |
| tests/acceptance/test_allow.py:316 | scripts/allow.py:read_settings `Exit(1` -> `Exit(2` | | tests/acceptance/test_allow.py:323 |
| claim tests/acceptance/test_allow.py:316 exits 1 | scripts/allow.py:read_settings `Exit(1` -> `Exit(2` | | tests/acceptance/test_allow.py:323 |
| claim tests/acceptance/test_allow.py:316 with no stdout | scripts/allow.py:read_settings, prints `added 0 rule(s)` before raising | | tests/acceptance/test_allow.py:323 |
| tests/acceptance/test_allow.py:319 | scripts/allow.py:read_settings, only `sandbox` type-checked | | tests/acceptance/test_allow.py:324 |
| tests/acceptance/test_allow.py:323 | scripts/allow.py:read_settings `Exit(1` -> `Exit(2` | | tests/acceptance/test_allow.py:323 |
| tests/acceptance/test_allow.py:324 | scripts/allow.py:read_settings, drop `; nothing written` | | tests/acceptance/test_allow.py:324 |
| tests/acceptance/test_allow.py:326 | scripts/allow.py:parse `Exit(2` -> `Exit(1` | | tests/acceptance/test_allow.py:330 |
| claim tests/acceptance/test_allow.py:326 exits 2 | scripts/allow.py:parse `Exit(2` -> `Exit(1` | | tests/acceptance/test_allow.py:330 |
| claim tests/acceptance/test_allow.py:326 writes nothing | scripts/allow.py:parse, writes `.claude/settings.local.json` before raising | | tests/acceptance/test_allow.py:330 |
| tests/acceptance/test_allow.py:328 | scripts/allow.py:parse, unknown flag accepted beside `--print` | | tests/acceptance/test_allow.py:330 |
| tests/acceptance/test_allow.py:330 | scripts/allow.py:parse `Exit(2` -> `Exit(1` | | tests/acceptance/test_allow.py:330 |
| tests/acceptance/test_allow.py:333 | scripts/allow.py:read_settings, invalid JSON -> `data = {}` | | tests/acceptance/test_allow.py:337 |
| claim tests/acceptance/test_allow.py:333 invalid json exits non zero | scripts/allow.py:read_settings, invalid JSON -> `data = {}` | | tests/acceptance/test_allow.py:337 |
| claim tests/acceptance/test_allow.py:333 leaves the file | scripts/allow.py:read_settings `open(path, "w+")` | | tests/acceptance/test_allow.py:340 |
| tests/acceptance/test_allow.py:337 | scripts/allow.py:read_settings, invalid JSON -> `data = {}` | | tests/acceptance/test_allow.py:337 |
| tests/acceptance/test_allow.py:338 | scripts/allow.py:read_settings, message without the path | | tests/acceptance/test_allow.py:338 |
| tests/acceptance/test_allow.py:340 | scripts/allow.py:read_settings `open(path, "w+")` | | tests/acceptance/test_allow.py:340 |
| tests/acceptance/test_allow.py:341 | scripts/allow.py:read_settings, creates `<path>.tmp` before parsing | | tests/acceptance/test_allow.py:341 |
| tests/acceptance/test_allow.py:343 | scripts/allow.py:output_of, failure -> `return ""` | | tests/acceptance/test_allow.py:347 |
| claim tests/acceptance/test_allow.py:343 not a git repo exits non zero | scripts/allow.py:output_of `return ""` | | tests/acceptance/test_allow.py:347 |
| claim tests/acceptance/test_allow.py:343 creates nothing | scripts/allow.py:main `os.makedirs(".claude")` after chdir | | tests/acceptance/test_allow.py:349 |
| tests/acceptance/test_allow.py:347 | scripts/allow.py:output_of `return ""` | | tests/acceptance/test_allow.py:347 |
| tests/acceptance/test_allow.py:348 | scripts/allow.py:101 `stderr=subprocess.DEVNULL` | | tests/acceptance/test_allow.py:348 |
| tests/acceptance/test_allow.py:349 | scripts/allow.py:main `os.makedirs(".claude")` after chdir | | tests/acceptance/test_allow.py:349 |
| tests/acceptance/test_allow.py:366 | scripts/allow.py:main locate -> `["bash", locate.sh]` | the base's fixed `bash locate.sh` | tests/acceptance/test_allow.py:377 |
| claim tests/acceptance/test_allow.py:366 locate runs from repo dir | scripts/allow.py:main `os.chdir(SCRIPTS)` before locate | | tests/acceptance/test_allow.py:379 |
| claim tests/acceptance/test_allow.py:366 as py or sh | scripts/allow.py:main locate -> `["bash", locate.sh]` | the base's fixed `bash locate.sh` | tests/acceptance/test_allow.py:377 |
| claim tests/acceptance/test_allow.py:366 names the state dir rules | scripts/allow.py:rule_set, drop the leading slash | | tests/acceptance/test_allow.py:380 |
| tests/acceptance/test_allow.py:369 | scripts/allow.py:main locate always `[sys.executable, locate.py]` (fails the sh row) | | tests/acceptance/test_allow.py:377 |
| tests/acceptance/test_allow.py:377 | scripts/allow.py:main locate -> `["bash", locate.sh]` (fails the py row) | the base's fixed `bash locate.sh` | tests/acceptance/test_allow.py:377 |
| tests/acceptance/test_allow.py:379 | scripts/allow.py:main `os.chdir(SCRIPTS)` before locate | | tests/acceptance/test_allow.py:379 |
| tests/acceptance/test_allow.py:380 | scripts/allow.py:rule_set `(/{factory}/**)` -> `({factory}/**)` | | tests/acceptance/test_allow.py:380 |
| tests/acceptance/test_allow.py:382 | scripts/allow.py:output_of `Exit(done.returncode)` -> `Exit(1)` | | tests/acceptance/test_allow.py:386 |
| claim tests/acceptance/test_allow.py:382 ends the run with its code | scripts/allow.py:output_of `Exit(1)` | | tests/acceptance/test_allow.py:386 |
| claim tests/acceptance/test_allow.py:382 writes nothing | scripts/allow.py:output_of `return ""` (failure ignored) | | tests/acceptance/test_allow.py:386 |
| tests/acceptance/test_allow.py:386 | scripts/allow.py:output_of `Exit(1)` | | tests/acceptance/test_allow.py:386 |
| tests/acceptance/test_allow.py:387 | scripts/allow.py:101 `stderr=subprocess.DEVNULL` | | tests/acceptance/test_allow.py:387 |
| tests/acceptance/test_allow_coverage.py:218 | scripts/allow.py:110 python3 serve tail ` *` | | tests/acceptance/test_allow_coverage.py:223 |
| claim tests/acceptance/test_allow_coverage.py:218 pinned shapes hold in both interpreters | scripts/allow.py:110 python3 serve tail ` *` (python3 row); scripts/allow.py:112 bash serve tail ` *` (bash row) | | tests/acceptance/test_allow_coverage.py:223 |
| tests/acceptance/test_allow_coverage.py:221 | scripts/allow.py:112 bash serve tail ` *` (fails the bash row) | | tests/acceptance/test_allow_coverage.py:223 |
| tests/acceptance/test_allow_coverage.py:223 | scripts/allow.py BASE, drop `("serve", " status *")` | | tests/acceptance/test_allow_coverage.py:223 |
| tests/acceptance/test_allow_coverage.py:225 | scripts/allow.py `WITH_RUN`, drop serve start | | tests/acceptance/test_allow_coverage.py:225 |
| tests/acceptance/test_allow_coverage.py:227 | scripts/allow.py BASE question-bot tail `" *"` | | tests/acceptance/test_allow_coverage.py:227 |
| tests/acceptance/test_allow_coverage.py:228 | scripts/allow.py BASE locate tail `" *"` | | tests/acceptance/test_allow_coverage.py:228 |
| tests/acceptance/test_allow_model.py:103 | scripts/allow.sh restored from origin/main | | tests/acceptance/test_allow_model.py:104 |
| claim tests/acceptance/test_allow_model.py:103 the live allow sh is gone | scripts/allow.sh restored | | tests/acceptance/test_allow_model.py:104 |
| tests/acceptance/test_allow_model.py:104 | scripts/allow.sh restored | | tests/acceptance/test_allow_model.py:104 |
| tests/acceptance/test_drive_loop.py:997 | scripts/drive-loop.sh printf -> `run bash %s/scripts/allow.sh` | the base line | tests/acceptance/test_drive_loop.py:997 |
| tests/acceptance/test_drive_loop.py:999 | scripts/drive-loop.sh printf, appends `(or bash %s/scripts/allow.sh)` | | tests/acceptance/test_drive_loop.py:999 |
| tests/acceptance/test_state_clone_migration.py:71 | migrations/001-state-clone.sh resolve, always `.sh` | the base | tests/acceptance/test_state_clone_migration.py:82 |
| claim tests/acceptance/test_state_clone_migration.py:71 each call runs the form that exists | 001 resolve, always `.py` (fails the sh-only row) | | tests/acceptance/test_state_clone_migration.py:82 |
| claim tests/acceptance/test_state_clone_migration.py:71 the py wins | 001 resolve, `.sh` checked first | `.sh` wins | tests/acceptance/test_state_clone_migration.py:83 |
| tests/acceptance/test_state_clone_migration.py:74 | 001 resolve: always `.sh` (py-only row fails at 82), always `.py` (sh-only row fails at 82), `.sh` wins (both row fails at 83) | | tests/acceptance/test_state_clone_migration.py:82 |
| tests/acceptance/test_state_clone_migration.py:82 | 001 resolve, always `.py` | | tests/acceptance/test_state_clone_migration.py:82 |
| tests/acceptance/test_state_clone_migration.py:83 | 001 resolve, `.sh` checked first | `.sh` wins | tests/acceptance/test_state_clone_migration.py:83 |
| tests/acceptance/test_state_clone_migration.py:85 | 001 init-state call -> `[[ -f py ]] && python3 py \|\| bash sh` | `&& \|\|` falls through to the `.sh` | tests/acceptance/test_state_clone_migration.py:93 |
| claim tests/acceptance/test_state_clone_migration.py:85 stops the migration with its code | same `&& \|\|` break | `&& \|\|` | tests/acceptance/test_state_clone_migration.py:93 |
| claim tests/acceptance/test_state_clone_migration.py:85 no sh runs | 001 init-state -> retry with `.sh`, keep the code | retry with the `.sh` | tests/acceptance/test_state_clone_migration.py:95 |
| tests/acceptance/test_state_clone_migration.py:87 | 001 `set -euo pipefail` -> `set -uo pipefail` (fails the migrate-state row) | | tests/acceptance/test_state_clone_migration.py:93 |
| tests/acceptance/test_state_clone_migration.py:93 | 001 init-state `&& \|\|` | `&& \|\|` | tests/acceptance/test_state_clone_migration.py:93 |
| tests/acceptance/test_state_clone_migration.py:95 | 001 init-state retry with `.sh` | retry with the `.sh` | tests/acceptance/test_state_clone_migration.py:95 |
| tests/acceptance/test_task_clones_migration.py:826 | migrations/005-task-clones.sh resolve, always `.sh` | the base | tests/acceptance/test_task_clones_migration.py:837 |
| claim tests/acceptance/test_task_clones_migration.py:826 each call runs the form that exists | 005 resolve, always `.py` (fails the sh-only row) | | tests/acceptance/test_task_clones_migration.py:837 |
| claim tests/acceptance/test_task_clones_migration.py:826 the py wins | 005 resolve, `.sh` checked first | `.sh` wins | tests/acceptance/test_task_clones_migration.py:838 |
| tests/acceptance/test_task_clones_migration.py:829 | 005 resolve: always `.sh` (py-only row fails at 837), always `.py` (sh-only row fails at 837), `.sh` wins (both row fails at 838) | | tests/acceptance/test_task_clones_migration.py:837 |
| tests/acceptance/test_task_clones_migration.py:837 | 005 resolve, always `.py` | | tests/acceptance/test_task_clones_migration.py:837 |
| tests/acceptance/test_task_clones_migration.py:838 | 005 resolve, `.sh` checked first | `.sh` wins | tests/acceptance/test_task_clones_migration.py:838 |
| tests/acceptance/test_task_clones_migration.py:840 | 005 `cleanup:` echo -> `bash '$scripts/allow.sh'` | the base's fixed text | tests/acceptance/test_task_clones_migration.py:845 |
| claim tests/acceptance/test_task_clones_migration.py:840 a failing allow py runs no sh | 005, runs `bash allow.sh` after the cleanup echo | fall back to the `.sh` | tests/acceptance/test_task_clones_migration.py:847 |
| claim tests/acceptance/test_task_clones_migration.py:840 its cleanup names the py | 005 `cleanup:` echo -> `bash '$scripts/allow.sh'` | the base | tests/acceptance/test_task_clones_migration.py:845 |
| tests/acceptance/test_task_clones_migration.py:844 | 005, `exit 1` after the cleanup echo | | tests/acceptance/test_task_clones_migration.py:844 |
| tests/acceptance/test_task_clones_migration.py:845 | 005 `cleanup:` echo -> `bash '$scripts/allow.sh'` | the base | tests/acceptance/test_task_clones_migration.py:845 |
| tests/acceptance/test_task_clones_migration.py:847 | 005, runs `bash allow.sh` after the cleanup echo | fall back to the `.sh` | tests/acceptance/test_task_clones_migration.py:847 |

## Codegen, build, lint

- `codegen` and `build` are not set.
- `lint` passed (LINT-OK). No stage was skipped.
- This pass touches only `scripts/allow.py` and `tests/acceptance/test_allow.py`, against fcd2b0b.

## Invariant check

All four invariants are upheld, as in report 3. This pass changes one docstring sentence and adds one test assertion.

## Unverified assumptions added to the ticket

None.

## Defects fixed in code this ticket adds or changes

None in this pass.

## Out-of-scope findings

None new. The two findings in `migrations/001-state-clone.sh` from report 3 still stand.

## Verdict
verdict: needs_review
tip: e2a4dc832a7f967c395330cfce457f6bb55033f1
