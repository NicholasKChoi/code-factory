# ENG-314 implementer report 2

Ticket ENG-314, branch eng-314-stale-body-repo-no-slash, tip 69dc45e3044014c18ee510d77b31b1c866ad9161,
checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-314-stale-body-repo-no-slash.
Base origin/main fadc959 (ENG-278 and ENG-279 are merged there).

## Result

The fix and the `UsageTest` rows are done and pass. The model input cannot be finished as the ticket
requires. Scope item 2 says to raise a spec gap if the model format cannot mark an input that only the
`py` impl satisfies. It cannot, so the verdict is `needs_spec`.

## Files touched

- `scripts/stale-body.py`: in the `check` arm of the argument validation, `usage("repo is not host/owner/repo: " + argv[1])` when `argv[1]` has no `/`. The later `repo.split("/", 1)` is untouched.
- `tests/acceptance/models/stale-body.json`: new input `usage-check-repo` and transition `usage-check-repo` (`from: *`, exit 2, stderr names the script and the bad repo, then the usage lines). Inserted in id order.
- `tests/acceptance/test_stale_body_model.py`: `input_usage_check_repo` builds `check repo <project> <log>`.
- `tests/acceptance/test_stale_body.py`: two rows in the `UsageTest` table (slash-less repo with no PR, and with PR 57).

## Tests

- `python3 -m unittest test_stale_body test_stale_body_model` (in `tests/acceptance`): 262 tests, 9 failures.
  All 9 are `test_sh_usage_check_repo` for the 9 states. Every other test passes, including `test_py_usage_check_repo` for all states and the `UsageTest` table.
- The 9 failures are the `sh` impl, which `ModelCase._sh_path` runs from `origin.commit` 0e8336a. At main the live `scripts/stale-body.sh` is gone, so it falls back to the history copy, which is still present. That copy crashes on the new input with exit 1 and `ValueError: not enough values to unpack` (traceback from `<stdin>` line 109), not exit 2.
- Invariants encoded: a slash-less repo exits 2 before any `gh` call; stdout is empty; stderr names `stale-body.py`; the reports dir is unchanged (the existing table assertions); the same holds with a PR argument.
- Pre-existing tests edited: none. Two rows were added to the `UsageTest` table, and the existing rows and assertions are unchanged.

## Spec gap

The ticket says the implementer records how the model marks a py-only input, and raises a spec gap if the format has no way. The format (`tests/acceptance/modelcheck.py` `load_model`, `_generate`) has none:
- `_generate` always creates a `test_sh_<id>` for every transition.
- `sh` is absent only when `origin.commit` is ahead of the `.sh` deletion. Here `origin.commit` is 0e8336a, which still holds `scripts/stale-body.sh`, so `sh` is present.
- The only retire mechanism is design M7's per-model `"origin": {"retired": true}` (design/M7.md line 249), which is not built.

I did not weaken the row. Options for the owner or spec step:
1. Add a per-input or per-transition marker to the model format, such as `"impls": ["py"]` on a transition.
2. Build the `retired` flag from design M7.
3. Advance `origin.commit` to a commit after the `.sh` deletion. That drops the `sh` impl for the whole model, and the other 9 model rows' `sh` coverage with it.

The branch tip carries the failing `sh` tests until one of these lands.

## Bug regression at base

The regression test is `test_stale_body.UsageTest.test_usage_errors_name_the_script_and_touch_nothing`. The two new rows are `check with a repo without a slash` and `check with a repo without a slash and a PR`. I ran it in the `mutate-ENG-314` scratch with the check disabled (the base behavior) rather than in a separate `regress-` checkout. Result: `AssertionError: 1 != 2` on both rows. The model test `test_py_usage_check_repo` showed `ValueError: not enough values to unpack (expected 2, got 1)` at `host, slug = repo.split("/", 1)`.

## Mutation checks

`mutation-items.sh` printed `at fadc959fd51955bc61cfbe038e9ed04e1d6d23ce 170ca3cf5fb2aa4e` and listed no items. It said `skipped tests/acceptance/models/stale-body.json: unrecognized test file kind`, and it did not list the added table rows. I built the table by hand.

| item | break | alternative | failing line |
|------|-------|-------------|--------------|
| `tests/acceptance/test_stale_body.py:179` (row: no slash, no PR) | `scripts/stale-body.py` check changed to `if False:` | | the exit-code assertion (`assertEqual(done.returncode, 2, ...)`) at `test_stale_body.py:192` fails with `1 != 2` for the row `[check with a repo without a slash]` |
| `tests/acceptance/test_stale_body.py:180` (row: no slash, with PR 57) | same | check applied only when `n == 4` (no PR arguments) | `test_stale_body.py:192`: `1 != 2` for `[check with a repo without a slash and a PR]` under both breaks |
| `claim tests/acceptance/test_stale_body_model.py:134` (py transition exits 2 with the stderr pattern, for every state) | same `if False:` | | `modelcheck.py:371` `assertEqual(done.returncode, t.exit)`: `1 != 2` for states idle, matching, stale |
| `tests/acceptance/models/stale-body.json:159` (transition `usage-check-repo`) | same `if False:` | | `modelcheck.py:371` |

The model test run covered `test_py_usage_check_repo` only; the break output listed states idle, matching, and stale among its failures. I did not mutate the stderr text patterns of the JSON row separately. The `sh` impl fails on the row as shown above.

Scratch: `mutate-ENG-314`, created with `checkout.sh scratch`, no provisioning needed (stdlib only, no codegen). Each break was reset with `git checkout -- scripts/stale-body.py`, then `git diff --exit-code` was clean. The scratch was removed.

`tree-record.py` before the commit: status listed the 4 modified files, `hash 942f88e3491dac0a9081b40a2c78a25b2152cc8f`. I committed before creating the scratch, so the task checkout was clean afterwards (hash differs from before by the commit). The task checkout was never edited by the breaks.

## Clean checks

- Codegen and build: not set.
- Lint: `py_compile` of `scripts/stale-body.py` and `tests/acceptance/*.py` passed. The full `commands.lint` was not run; I did not run `test_allow_coverage` or `test_load_budget` either (no `commands/`, `agents/`, `pipelines/`, or `references/` change).
- `commands.unit` (`bot/tests`) was not run; the change touches no bot code.
- Diff stat: 4 files, 7 insertions, no other file touched.

## Doc claims

None added. The script's docstring is unchanged, and it already states `<host/owner/repo>` and exit 2 for a usage error. The stderr message `repo is not host/owner/repo: <arg>` is made true by `scripts/stale-body.py` (the check in the `check` arm).

## Invariant check

Merging stays gated: the change adds a rejection before any `gh` call and makes no PR open, ready, or merge call. No other invariant applies.

## Unverified assumptions added

None.

## Out-of-scope findings

None.

## Verdict
verdict: needs_spec
tip: 69dc45e3044014c18ee510d77b31b1c866ad9161
reason: the model format has no way to mark an input only the py impl satisfies, so the sh impl from origin.commit fails the new usage-check-repo transition on all 9 states
