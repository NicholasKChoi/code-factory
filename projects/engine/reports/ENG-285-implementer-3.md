# ENG-285 implementer report 3

- Ticket: ENG-285 (Port babysit-start.sh to babysit-start.py)
- Branch: eng-285-port-babysit-start, base origin/main f04bd5d8268c5ed5bad76cb76831b33077750831
- Tip: e22e77cca13be6390a0ca12998e00f32ea7a0453
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-285-port-babysit-start

## Files touched

- `scripts/babysit-start.py`: new port; docstring is the old header with `.sh` changed to `.py` (the header already said `graph.py`); graph call via `plugin.script_cmd("graph", ...)` with stderr merged into stdout.
- `scripts/babysit-start.sh`: deleted.
- `scripts/rebases.py`: docstring mentions and the `issue:` and `needs-you:` failure lines name `babysit-start.py`. The call already used the resolver base name.
- `commands/upgrade.md`: denied-call list line names `babysit-start.py`.
- `tests/acceptance/models/babysit-start.json`: model, 21 states, 21 inputs, 101 transitions, `origin.commit` f04bd5d. It was generated once from a throwaway script, and the JSON is the source.
- `tests/acceptance/test_babysit_start_model.py`: `ModelCase` subclass. States are the bytes of REPO.md, TASK-GRAPH.md, and checkpoint.json (or their absence); every predicate compares all three, so each transition also checks the call wrote nothing. Plus a test that the `.sh` is gone and the `.py` exists.
- `tests/acceptance/test_babysit_start.py`: `start()` runs `scripts/babysit-start.py`; all assertions kept.
- `tests/acceptance/test_babysit_start_graph.py`: message assertion expects `babysit-start.py:`; added `ResolverTest` (scratch plugin dir with only `babysit-start.py`, `plugin.py`, `graph.py`; and one without `graph`).
- `tests/acceptance/test_rebases.py`: new test for a failing babysit-start (REPO.md `babysit: yes` makes the real script exit 1).

## Tests run

- Model, before the `.py` and the delete: all 202 transition tests passed on the live `.sh` and the `.py` (the only failure was the not-yet-true "`.sh` is gone" test).
- After the delete: the model passes with `sh` from `origin.commit` and with `py`.
- Full suite `python3 scripts/test-parallel.py`: 119/119 modules passed.
- Lint command (py_compile, bash -n, shellcheck, allow-coverage, load-budget, migration-check): ran with no failure.
- `commands.unit` (bot tests): not run. Nothing in `bot/` changed.
- Acceptance spec files edited (each run alone before the full suite): `python3 -m unittest discover -s tests/acceptance -p 'test_babysit_start*.py'` (214 tests OK); `-p test_rebases.py` (OK).

## Pre-existing tests edited

- `test_babysit_start.py:start`: script path now `.py`. Ticket Scope 3 allows it.
- `test_babysit_start_graph.py:test_an_unreadable_graph_fails_with_a_message_naming_graph_py`: expected text `babysit-start.sh:` becomes `babysit-start.py:`. This is the changed message text, which the ticket's rule gives a new expected value.

## Doc claims

- `scripts/babysit-start.py` module docstring: the old header with names changed, true to `parse`, `read_babysit`, `skip_reason`, `decide`.
- `commands/upgrade.md`: "`babysit-start.py`: the babysitting start ... is denied" (name only).
- `scripts/rebases.py` docstring: "the babysitting step (`babysit-start.py`)" and the call line; `babysit_step` calls `run_script("babysit-start", ...)`.

## Pinned outputs

None (the model pins what the `.sh` printed; both impls pass the same patterns).

## Mutation checks

`at f04bd5d8268c5ed5bad76cb76831b33077750831 a1e221e4c84d1fc6` (mutation-items.sh; the hash is unchanged at the tip, `at e22e77c ... a1e221e4c84d1fc6`).
Ran in the `mutate-ENG-285` scratch (provisioned by copying the task checkout's files and committing them; stdlib only, no install). `tree-record.py` of the task checkout before and after: the same status listing and `hash 6a4e45c39f99dd13a755c01c0eb4a15ff6fa1134`. Scratch removed. Breaks listed as `m<n>` were made in `scripts/babysit-start.py` unless noted. The model JSON is an unrecognized kind for mutation-items.sh, so its transitions are not items; I broke the `.py` against them too (m1, m8, m14, m15, m21).

| Item | Break | Failing line |
|------|-------|--------------|
| tests/acceptance/test_babysit_start_graph.py:22 | m22c: `fail("graph list: " + rows)` (drops `.py`) | test_babysit_start_graph.py:22 |
| tests/acceptance/test_babysit_start_graph.py:26 | claim "graph reached through the resolver": m16 hard-codes `bash graph.sh` | test_babysit_start_graph.py:34 |
| claim test_babysit_start_graph.py:26 "graph.py alone suffices" | same m16 (alternative: a fixed `graph.sh` path instead of the resolver) | test_babysit_start_graph.py:34 |
| tests/acceptance/test_babysit_start_graph.py:31 | m25: the copy list gains `rebases.py` | test_babysit_start_graph.py:31 |
| tests/acceptance/test_babysit_start_graph.py:34 | m16 | test_babysit_start_graph.py:34 |
| tests/acceptance/test_babysit_start_graph.py:36 | claim "fails": m22b exits 2 on the missing-graph path | test_babysit_start_graph.py:43 |
| claim test_babysit_start_graph.py:36 "naming graph" | m22: message says `graph:` not `graph.py list:` | test_babysit_start_graph.py:44 |
| tests/acceptance/test_babysit_start_graph.py:43 | m22b | test_babysit_start_graph.py:43 |
| tests/acceptance/test_babysit_start_graph.py:44 | m22 | test_babysit_start_graph.py:44 |
| tests/acceptance/test_babysit_start_model.py:209 | claim "sh is gone": create `scripts/babysit-start.sh` | test_babysit_start_model.py:210 |
| claim test_babysit_start_model.py:209 "py exists" | move `babysit-start.py` away | test_babysit_start_model.py:211 |
| tests/acceptance/test_babysit_start_model.py:210 | create `scripts/babysit-start.sh` | test_babysit_start_model.py:210 |
| tests/acceptance/test_babysit_start_model.py:211 | move `babysit-start.py` away | test_babysit_start_model.py:211 |
| tests/acceptance/test_rebases.py:153 | claim "issue line": m23a (`.sh` in `r.issue` only) | test_rebases.py:163 |
| claim test_rebases.py:153 "needs-you line" | m23b (`.sh` in `r.needs_you` only) | test_rebases.py:164 |
| claim test_rebases.py:153 "naming the py" | m23a and m23b | test_rebases.py:163, test_rebases.py:164 |
| claim test_rebases.py:153 "a failing start" starts no babysit | m23c: the failure path returns `action: babysit 11` | test_rebases.py:165 |
| tests/acceptance/test_rebases.py:163 | m23a | test_rebases.py:163 |
| tests/acceptance/test_rebases.py:164 | m23b | test_rebases.py:164 |
| tests/acceptance/test_rebases.py:165 | m23c | test_rebases.py:165 |

Break results for the ticket's criteria, run against the existing and model tests (failing test names in parentheses):

- m1 graph read before the skip rules: fails the model's `*__in_flight_direct` rows of the broken graph and checkpoint states.
- m2 only the first entry checked: fails `test_every_entry_is_checked` and the read-failure test.
- m3 `fixed` skipped on babysit false: fails `test_babysit_false_skips_only_the_automatic_callers`.
- m4 in-flight skip removed: fails `test_in_flight_skips_direct` and `test_a_skip_reads_neither_graph_nor_checkpoint`.
- m5, m6, m7, m9 each drop one usage check: fail `test_usage_errors_exit_2_before_any_read`.
- m8 uppercase sha accepted: fails the model's `sha_uppercase` rows.
- m10 stale exit 3 becomes 1: fails `test_every_entry_is_checked`.
- m11 PR-number check removed, m12 `len(mine) < 1`, m13 headSha type check removed: fail `test_start_path_read_failures`.
- m14 and m15 (entry and `openPRs` object checks removed): the old test passes because the traceback is still a non-empty stderr with exit 1; the model fails them (`ckpt_entry_not_object`, `ckpt_open_prs_array` rows).
- m19 start line prints the last entry: fails 15 existing tests.
- m21 REPO.md read before usage checks: fails 66 model rows, including `usage_before_read`.

## Codegen, build, lint

No codegen or build. Lint command ran clean. A stage I could not reproduce: `commands.unit` (not run, see above).

## Invariant check

- Rules agree across agents: the only prompt edit is the `upgrade.md` name; no other doc names the `.sh` (grep over the listed dirs, migrations excluded).
- Merging stays gated: the script only reads state.
- Plugin paths stay portable: `upgrade.md` line unchanged in form.
- State upgrades: no REPO.md field, state file format, or layout change; no migration.
- Owner answers: `bot/` untouched.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds

None.

## Out-of-scope findings

- A traceback from a Python `.py` caller on bad input (as in m14) is invisible to the old `test_start_path_read_failures`, which only checks exit 1 with non-empty stderr. The model now pins the exact messages. No change needed.
- Quirk kept from the `.sh`: `git check-ref-format --branch` runs in the caller's cwd, so an entry like `@{-1}=<sha>` depends on that repo's history. No model case; not added to BACKLOG.md.

## Verdict
verdict: needs_review
tip: e22e77cca13be6390a0ca12998e00f32ea7a0453
