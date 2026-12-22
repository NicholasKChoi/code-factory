# ENG-300 implementer report 3

- Ticket: ENG-300 (Port simplify-proof.sh to simplify-proof.py)
- Branch: eng-300-port-simplify-proof (new, from origin/main f04bd5d8268c5ed5bad76cb76831b33077750831)
- Tip: bb87e5f0a7e9722cae973af254e6e9d52bbb6f27
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-300-port-simplify-proof
- Commits: 43900d3 (the port), 10c6dc8 (test fix found by mutation), bb87e5f (model state found by mutation).

## Files touched

- `scripts/simplify-proof.py` (new, mode 644 like `batch-risk.py`): module docstring is the `.sh` header with the name changed; heredoc logic is the module body (`read_members`, `read_proofs`, `verified`, `main`); argument and usage checks are Python with the same exits.
- `scripts/simplify-proof.sh`: deleted.
- `scripts/gate.py`: docstring `simplify-proof.sh first` -> `.py`. The call already goes through `run_script`/`script_cmd`; no call edit.
- `agents/simplify.md`, `commands/upgrade.md`: `simplify-proof.sh` -> `simplify-proof.py` (one mention each).
- `tests/acceptance/models/simplify-proof.json` (new): one-shot, `origin.commit` f04bd5d (the PR base tip), exits 0/2/3/4, 7 states (report contents), 12 inputs, 31 transitions.
- `tests/acceptance/test_simplify_proof_model.py` (new): `ModelCase` subclass plus a check that the live `.sh` is gone and the `.py` exists.
- `tests/acceptance/test_simplify_proof.py`: switched to the `.py`; see edits below.

## Search for readers of a line naming the script

Re-ran the search over scripts/, bot/, hooks/, commands/, references/, agents/, pipelines/, docs/, templates/, README, CLAUDE.md, tests/. Mentions found: `gate.py` docstring, `agents/simplify.md`, `commands/upgrade.md`, `allow.py` table (base name only, left as is), `test_gate.py` and `test_plugin_callers.py` (they use the report-format `simplify-proof:` line or the base name, no file name). Readers of a printed line naming the script: none. `gate.py` shows the last stderr line of the script in a needs-you text (`last_line(err, out)`) and parses nothing from it.

## Tests run

- `test_simplify_proof.py`: 16 pass. `test_simplify_proof_model.py`: 63 pass (31 transitions on the `py` impl, the same on the `sh` impl from the archive at f04bd5d, plus the origin test). `test_gate.py` 21 pass, `test_plugin_callers.py` 3, `test_allow_coverage.py` 20, `test_load_budget.py` 8, `test_allow.py` 23, `test_modelcheck.py` 35: all pass.
- Full acceptance suite (`scripts/test-parallel.py`): started once and killed by the 580 s timeout, so NOT confirmed complete. Only the files above ran. CI must run the rest.
- `commands.unit` (`bot/tests`) not run; no bot code changed.
- Invariants encoded: the proof-check decision table (pass, relaunch range from the lowest missing member, stop on relaunch); a commit proof verified by ancestry, not presence (`test_sha_proof_cases`, model `bad-commit`); content-free proof values count as none; a `skip` member needs no proof; every usage and error path exits 2 and names the `.py`; the docstring equals the archived header with the name changed.
- Acceptance spec files added or edited: none (the unit and model tests are `tests/acceptance` unit-style tests, no `commands.acceptance` spec was written for a criterion).

## Pre-existing tests edited

- `test_simplify_proof.py:SCRIPT`: path `.sh` -> `.py` (ticket Scope item 3).
- `test_simplify_proof.py:header_exits`: reads the `Exits:` line of the module docstring (`ast.get_docstring`) instead of splitting at `set -euo` (ticket Scope item 3).
- `test_simplify_proof.py:test_bad_arguments_are_error`: each row now also asserts stdout empty and stderr names `simplify-proof.py`, never `.sh` (added assertions; the exit assertion is kept as is).
- `test_simplify_proof.py:SimplifyProofAllowTest.test_plain_allow_adds_the_simplify_proof_rule`: asserts the `python3 <scripts>/simplify-proof.py *` rule and that no rule naming `simplify-proof.sh` is in the settings (ticket Scope item 3).
- Added: `test_usage_errors_print_the_usage_line_naming_the_py`, `HeaderTest.test_docstring_is_the_archived_sh_header_with_the_name_changed`.

## Doc claims

- `scripts/simplify-proof.py` module docstring: the header of `simplify-proof.sh` at f04bd5d with `.sh` -> `.py`; checked equal by `HeaderTest`.
- `scripts/gate.py` docstring: "Else `simplify-proof.py first` (or `relaunch` over the stored range)": `gate.py:simplified` runs `run_script("simplify-proof", kind, ...)` and `scripts/simplify-proof.py` exists.
- `agents/simplify.md` and `commands/upgrade.md`: the script is named `simplify-proof.py`, which is the file this commit adds.
- Model state and input descriptions, test docstring of `test_simplify_proof_model.py`: "A predicate compares the report to the text its builder wrote": `holds` reads the report and compares it to `self.texts[kind]`.

## Pinned outputs

None pinned from an engine; model transitions pin the `.sh`'s own output, run against the archived `.sh` on the `sh` impl. Recorded quirk: an empty-string report argument is usage (exit 2), the same as a missing one; a `first` run with `skip` on the lowest missing member never lists it (only trimmed members are `missing`).

## Mutation checks

`mutation-items.sh` line: `at bb87e5f0a7e9722cae973af254e6e9d52bbb6f27 b1f9fa4895c3721a`. It also prints `skipped tests/acceptance/models/simplify-proof.json: unrecognized test file kind` (the JSON model is covered by the generated model tests, mutated below).

Checks ran in the `mutate-300` scratch (created with `checkout.sh scratch`, files synced and committed there, removed after). Provisioning: none beyond the scratch (stdlib only, no codegen). `tree-record.py` on the task checkout before the scratch (`hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty listing) and after it was removed (`hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty listing): they match. The scratch was created a second time for the "no arguments" row; the record after the second removal is the same hash.

All breaks are in `scripts/simplify-proof.py` unless stated. Failing line is in the named test file.

| item | break | alternative or note | failing line |
|------|-------|---------------------|--------------|
| tests/acceptance/test_simplify_proof.py:150 | `fail()` `sys.exit(1)` | | test_simplify_proof.py:150 |
| tests/acceptance/test_simplify_proof.py:151 | `fail()` also prints the message on stdout | | test_simplify_proof.py:151 |
| tests/acceptance/test_simplify_proof.py:152 | `fail()` prefix `simplify-proof.sh:` | the old name | test_simplify_proof.py:152 |
| tests/acceptance/test_simplify_proof.py:153 | `fail()` prints `simplify-proof.py: simplify-proof.sh <message>` | | test_simplify_proof.py:153 |
| tests/acceptance/test_simplify_proof.py:155 | `USAGE` text `usage: simplify-proof.sh ...` (the test as a whole) | | test_simplify_proof.py:165 |
| claim tests/acceptance/test_simplify_proof.py:155 usage line printed | `if not args or ...` -> `if len(args) % 3:` (no members falls through to the report read) | | test_simplify_proof.py:165 |
| claim tests/acceptance/test_simplify_proof.py:155 naming the py | `USAGE` text `usage: simplify-proof.sh ...` | | test_simplify_proof.py:165 |
| tests/acceptance/test_simplify_proof.py:162 | row no arguments: `run = argv[0]` (IndexError, exit 1) | | test_simplify_proof.py:164 `[no arguments]` |
| claim tests/acceptance/test_simplify_proof.py:162 row empty report | drop `or not report` | an empty report is read as a path | test_simplify_proof.py:165 `[empty report]` |
| claim tests/acceptance/test_simplify_proof.py:162 row no members | `if not args or` dropped | | test_simplify_proof.py:165 `[no members]` |
| tests/acceptance/test_simplify_proof.py:164 | `usage()` `sys.exit(1)` | | test_simplify_proof.py:164 |
| tests/acceptance/test_simplify_proof.py:165 | `USAGE` names `.sh` | | test_simplify_proof.py:165 |
| tests/acceptance/test_simplify_proof.py:169 | docstring drops the `range).` line | | test_simplify_proof.py:176 |
| claim tests/acceptance/test_simplify_proof.py:169 archived header | docstring drops the `range).` line | | test_simplify_proof.py:176 |
| claim tests/acceptance/test_simplify_proof.py:169 name changed | docstring `Usage: simplify-proof.sh` | the unchanged name | test_simplify_proof.py:176 |
| tests/acceptance/test_simplify_proof.py:176 | same two breaks | | test_simplify_proof.py:176 |
| tests/acceptance/test_simplify_proof.py:189 | `scripts/allow.py` `allow.extend(added)` filters out `simplify-proof` rules (printed, not written) | | test_simplify_proof.py:189 |
| tests/acceptance/test_simplify_proof.py:190 | `scripts/simplify-proof.sh` present in the scratch, so `allow` also emits the `.sh` rule | | test_simplify_proof.py:190 |
| tests/acceptance/test_simplify_proof_model.py:141 | `scripts/simplify-proof.sh` present | | test_simplify_proof_model.py:142 |
| claim tests/acceptance/test_simplify_proof_model.py:141 live sh is gone | `scripts/simplify-proof.sh` present | | test_simplify_proof_model.py:142 |
| claim tests/acceptance/test_simplify_proof_model.py:141 the py exists | `simplify-proof.py` renamed away | the test failed; the printed line was cut off, and line 142 holds there (no `.sh`), so the failing line is 143 by elimination | test_simplify_proof_model.py:143 |
| tests/acceptance/test_simplify_proof_model.py:142 | as above | | test_simplify_proof_model.py:142 |
| tests/acceptance/test_simplify_proof_model.py:143 | as above | | test_simplify_proof_model.py:143 |

Model transitions (the generated tests of `test_simplify_proof_model.py`, each break run against the model on the `py` impl; failing check is `modelcheck.py:_run_transition`'s exit or stdout check, named by the test that failed):

| break | failing tests |
|-------|---------------|
| relaunch `return 3` -> `return 0` | `test_py_bad_commit_first`, `test_py_empty_value_first`, and the other first-run relaunch transitions (exit code) |
| stop `return 4` -> `return 3` | `test_py_*_relaunch` for `bad-commit`, `empty-value`, `gap-middle` (exit code) |
| usage and `fail` exit 1 | `test_py_bad_run`; `test_py_bad_mark` (exit code) |
| pass `return 0` -> `return 3` | `test_py_all_proved_first`, `_first_top_skipped`, `_relaunch` |
| drop `verdict relaunch` line | `test_py_bad_commit_first`, `test_py_empty_value_first` (stdout) |
| `rerun` for every range member | `test_py_bad_commit_first` (a rebase-only member printed `rerun`) |
| commit verified by presence (the rejected alternative) | `test_py_bad_commit_first`, `_relaunch` |
| empty value counts as a proof | `test_py_empty_value_first`, `_relaunch` |
| any proof line satisfies every member | `test_py_bad_commit_first` |
| a `skip` member needs a proof | `test_py_gap_top_first_top_skipped`, `test_py_stray_first_top_skipped` |
| `no-change` accepted without `/simplify` | `test_py_unnamed_no_change_first`, `_relaunch`, `_first_top_skipped` (this break first passed, so the `unnamed-no-change` state was added in bb87e5f) |
| bad mark / duplicate branch / checkout check dropped / unreadable report ignored / bad run accepted | `test_py_bad_mark`, `test_py_duplicate_branch`, `test_py_checkout_not_a_directory`, `test_py_missing_report`, `test_py_bad_run` |
| `missing <branch>` line not printed | `test_py_bad_commit_first`, `_first_top_skipped`, `_relaunch` |

Two findings from the checks: the empty-report usage row first passed under the break (the call had no members, so usage came from the member check), so its args now include a member (10c6dc8); the `assertNotIn("simplify-proof.sh", doc)` line was deleted, since the equality assertion before it already implies it.

## Codegen, build, lint

- Codegen, build: not set.
- Lint (`commands.lint` pieces run): `py_compile bot/*.py scripts/*.py tests/acceptance/*.py`, `bash -n` over `scripts/*.sh migrations/*.sh`, `migration-check.sh`, `test_allow_coverage.py`, `test_load_budget.py`: pass. `shellcheck` not run (absent locally; no `.sh` added).
- Full acceptance suite not completed locally (see Tests run).

## Invariant check

- Merging stays gated: the script reads a report and runs `git merge-base`; no PR call.
- Rules agree across agents: `agents/simplify.md`, `commands/upgrade.md`, and `gate.py` name the `.py`; grep finds no other prompt naming the `.sh`.
- Plugin paths stay portable: no absolute path added to a prompt.
- State upgrades and owner answers: no state format, migration, or bot change.

## Unverified assumptions added

None added. The ticket's two (`git merge-base --is-ancestor` exit codes, history at `origin.commit` in CI) are exercised for real by the model test on the `sh` impl and the `bad-commit` and `all-proved` states.

## Defects fixed in code this ticket adds

Two in my own tests, both found by mutation: the empty-report usage row (10c6dc8) and a missing `no-change` state in the model (bb87e5f).

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: bb87e5f0a7e9722cae973af254e6e9d52bbb6f27
