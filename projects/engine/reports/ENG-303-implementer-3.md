# ENG-303 implementer report 3

- Ticket: ENG-303 (Port mutation-items to Python), first implementation pass.
- Branch: `eng-303-port-mutation-items`, base `origin/main` 2c1610790a35209e655113371b8a35fe4e1da1ad.
- Tip: 69c515745e6948cad7e0835310b257448925b835 (two commits).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-303-port-mutation-items`

## Files touched

- `scripts/mutation-items.py`: new port. Module docstring is the old header with `.sh` changed to `.py`. The two heredoc bodies are the module body, and the shell wrapper is now `resolve`, `check_mode`, and `main`. `check` calls `listing()` as a function (no second process).
- `scripts/mutation-items.sh`: deleted.
- `tests/acceptance/models/mutation-items.json`: total model, 8 states x 22 inputs, 99 transitions, `exits` `[0,1,2]`, `origin.commit` 2c161079 (the PR base). Generated with a throwaway script, not committed.
- `tests/acceptance/test_mutation_items_model.py`: `ModelCase` for it, plus an origin test (`.sh` gone, `.py` present).
- `tests/acceptance/test_mutation_items_port.py`: new. Compares the port with the archived `.sh` at the base, hash included, and tests the sibling-module isolation and the failed-git case.
- `tests/acceptance/test_mutation_items.py`, `test_mutation_items_check.py`, `test_mutation_items_stamp.py`: `SCRIPT` constant changed to `scripts/mutation-items.py`. Nothing else changed.
- `agents/implementer.md`, `agents/review.md`, `commands/manage.md`: call lines now `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py ...`, and the "run the table was built from" mention names the `.py`. No `mutation-items.sh` is left in `agents/`, `commands/`, `pipelines/`, or `references/`. `commands/upgrade.md` held no mention.

## Tests run

- `test_mutation_items_model.py`: 199 tests, OK. The `sh` impl ran the live `.sh` before it was deleted, and the `py` impl ran the new `.py`. After deletion the `sh` impl runs the archive at `origin.commit`, which needs history; it was not run in a deleted-`.sh` state before the final suite.
- `test_mutation_items.py` 16, `test_mutation_items_check.py` 17, `test_mutation_items_stamp.py` 7, `test_mutation_items_port.py` 4: all OK against the `.py`.
- `test_allow_coverage.py` 20 OK, `test_load_budget.py` 8 OK.
- Full suite `python3 scripts/test-parallel.py`: 151/151 modules passed.
- `commands.unit` (`bot/tests`): 163 run, OK, 66 skipped (discord.py absent locally).
- Invariants encoded: output, hash, and exit code equal to the archived `.sh` for a tracked edit, a staged-only edit, an untracked file, a deleted file, a moved line, and a non-test change; every `check` problem line equal; a failed `git diff` exits 1 with nothing on stdout; a stdlib-named module beside the script is not imported; messages name the `.py`.
- Acceptance specs added or edited: none in the `acceptanceHarness` sense beyond the unit-style files above (no `commands.acceptanceSetup` is set; each file was run alone with `python3 -m unittest discover -s tests/acceptance -p <file>`).

## Pre-existing tests edited

- `test_mutation_items.py`, `test_mutation_items_check.py`, `test_mutation_items_stamp.py`: only the `SCRIPT` constant, from `.sh` to `.py`. Ticket Scope 3 "Tests" allows it. No assertion changed.

## Doc claims

- `scripts/mutation-items.py` docstring: the old header with `.sh` changed to `.py`. The one behavior difference from the header's wording is listed under Out-of-scope findings.
- Comment in `scripts/mutation-items.py`: "Run as a script, sys.path[0] is this directory; a sibling module named like a stdlib module must not shadow it." True by the `del sys.path[0]` under `__main__`, and tested by `test_a_stdlib_named_module_beside_the_script_is_not_imported`.
- Docstring of `run_git`: "(exit code, stdout bytes) of git with `argv`; a git that cannot start counts as a failed command." True by the `OSError` branch returning 127.

## Pinned outputs

None. The port test compares against the archived `.sh`, and the model pins regexes.

## Mutation checks

`at 69c515745e6948cad7e0835310b257448925b835 9514b1986c9a2dac`

Source: `mutation-items.sh . origin/main` at that tip. Breaks ran in the `mutate-ENG-303` scratch (`checkout.sh scratch`, no dependency install needed: stdlib only; no provisioning command). The `tree-record.py` output of the task checkout before and after matched: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. The scratch was removed. Each break was reset with `git checkout -- <file>` plus `git diff --exit-code`.

| item | break | failing line |
|------|-------|--------------|
| `tests/acceptance/test_mutation_items_model.py:192` | claim of the test below: both `.sh` gone and `.py` present, see next two rows | `test_mutation_items_model.py:193` |
| `tests/acceptance/test_mutation_items_model.py:193` | created `scripts/mutation-items.sh` in the scratch | `test_mutation_items_model.py:193` |
| `tests/acceptance/test_mutation_items_model.py:194` | moved `scripts/mutation-items.py` away | `test_mutation_items_model.py:194` |
| `tests/acceptance/test_mutation_items_port.py:41` | `scripts/mutation-items.py` main: `sys.exit(5)` after the print (an exit code the original lacks) | `test_mutation_items_port.py:41` |
| `tests/acceptance/test_mutation_items_port.py:42` | `print(listing(top, sha))` becomes `print(listing(top, sha) + " ")` (exit 0, output differs) | `test_mutation_items_port.py:42` |
| `tests/acceptance/test_mutation_items_port.py:44` | state_hash digest separator `b"\0"` becomes `b"\1"` (hash differs) | `test_mutation_items_port.py:42` |
| claim `tests/acceptance/test_mutation_items_port.py:44` the listing matches | print adds a trailing space | `test_mutation_items_port.py:42` |
| claim `tests/acceptance/test_mutation_items_port.py:44` the hash matches | digest separator changed | `test_mutation_items_port.py:42` |
| claim `tests/acceptance/test_mutation_items_port.py:44` tracked edit | `git diff` gets `--cached` (unstaged edit lost) | `test_mutation_items_port.py:42` (state tracked only) |
| claim `tests/acceptance/test_mutation_items_port.py:44` staged-only edit | `git diff` runs without `base` (staged edit lost) | `test_mutation_items_port.py:42` (state staged only) |
| claim `tests/acceptance/test_mutation_items_port.py:44` untracked file | untracked files skipped in `listing` (`or True`) | `test_mutation_items_port.py:42` (state untracked only) |
| claim `tests/acceptance/test_mutation_items_port.py:44` deleted file | deletion marker `"deleted"` becomes `"gone"` | `test_mutation_items_port.py:42` (state deleted only) |
| claim `tests/acceptance/test_mutation_items_port.py:44` moved line | `unpaired(removed, added)` becomes `added` | `test_mutation_items_port.py:42` (state moved only) |
| claim `tests/acceptance/test_mutation_items_port.py:44` non-test change | `if language(p) is not None` becomes `if True` in `state_hash` | `test_mutation_items_port.py:42` (state non_test only) |
| `tests/acceptance/test_mutation_items_port.py:66` | the six state breaks above, one per subTest | `test_mutation_items_port.py:42` |
| `tests/acceptance/test_mutation_items_port.py:70` | `sys.exit(5)` after the print | `test_mutation_items_port.py:41` (reached through line 70) |
| `tests/acceptance/test_mutation_items_port.py:72` | claim of the test: check matches for each problem; the six rows below | `test_mutation_items_port.py:42` |
| `tests/acceptance/test_mutation_items_port.py:85` | the five row breaks below | `test_mutation_items_port.py:41`, `:42` |
| claim `tests/acceptance/test_mutation_items_port.py:85` complete record | `quoted.group(2) != listed_hash` becomes `==` | `test_mutation_items_port.py:41` (report complete) |
| claim `tests/acceptance/test_mutation_items_port.py:85` none row | `("", "none", "gap")` becomes `("", "gap")` | `test_mutation_items_port.py:41` (report none) |
| claim `tests/acceptance/test_mutation_items_port.py:85` stale hash | `"stale record: "` becomes `"stale: "` | `test_mutation_items_port.py:42` (report stale) |
| claim `tests/acceptance/test_mutation_items_port.py:85` no item row | `"%s: missing item row"` becomes `"%s: missing row"` | `test_mutation_items_port.py:42` (report no-rows) |
| claim `tests/acceptance/test_mutation_items_port.py:85` missing at line | `no \`at <sha> <hash>\` line` text changed | `test_mutation_items_port.py:42` (report no-at) |
| `tests/acceptance/test_mutation_items_port.py:90` | the same five breaks | `test_mutation_items_port.py:41`, `:42` through line 90 |
| `tests/acceptance/test_mutation_items_port.py:92` | the two row breaks below | `test_mutation_items_port.py:42` |
| claim `tests/acceptance/test_mutation_items_port.py:92` missing section | `"no ## Mutation checks section in"` text changed | `test_mutation_items_port.py:42` (report no section) |
| claim `tests/acceptance/test_mutation_items_port.py:92` unreadable report | `err.strerror` becomes `str(err)` | `test_mutation_items_port.py:42` (report unreadable) |
| `tests/acceptance/test_mutation_items_port.py:99` | unreadable-report exit `sys.exit(1)` becomes `sys.exit(3)` | `test_mutation_items_port.py:41` |
| `tests/acceptance/test_mutation_items_port.py:101` | claim of the test: sibling stdlib-named modules are not imported; rows 109 and 110 | `test_mutation_items_port.py:109` |
| `tests/acceptance/test_mutation_items_port.py:109` | `del sys.path[0]` becomes `pass` (the sibling `hashlib.py` raises on import) | `test_mutation_items_port.py:109` |
| `tests/acceptance/test_mutation_items_port.py:110` | print appends `"\nx"` (exit 0, stderr empty, two lines) | `test_mutation_items_port.py:110` |
| `tests/acceptance/test_mutation_items_port.py:112` | claim of the test: a failed git is not an empty diff; rows 114, 121, 122 | `test_mutation_items_port.py:121` |
| `tests/acceptance/test_mutation_items_port.py:114` | untracked files skipped in `listing` (control run has one item, not two) | `test_mutation_items_port.py:114` |
| `tests/acceptance/test_mutation_items_port.py:121` | `git()` failure test `if code:` becomes `if False:` (a failed diff is treated as empty) | `test_mutation_items_port.py:121` |
| `tests/acceptance/test_mutation_items_port.py:122` | message `git %s failed` becomes `git %s broke` | `test_mutation_items_port.py:122` |
| claim `tests/acceptance/test_mutation_items_model.py:192` `.sh` gone | scratch got a `.sh` | `test_mutation_items_model.py:193` |
| claim `tests/acceptance/test_mutation_items_model.py:192` `.py` exists | `.py` moved away | `test_mutation_items_model.py:194` |

Extra breaks on the model (not listed items): `sorted(reports, key=number)` to `sorted(reports)` fails `test_py_check_newest_tracked_edit` (0 != 1); dropping the `--skip-item` filter fails `test_py_check_skip_item_tracked_edit` (1 != 0); dropping `not skip_hash` fails `test_py_check_skip_hash_tracked_edit` (1 != 0). The numeric `-10` over `-9` rule is the rejected alternative, string order.

Rows 41, 42, 70, 85, 90, 92 and 99 reach the failure through the helper `assert_same`; the line named is the assertion inside it, which the call line triggers.

## Codegen, build, lint

- codegen, build: not set.
- lint: `python3 -m py_compile scripts/*.py tests/acceptance/*.py bot/*.py` OK; `test_allow_coverage.py`, `test_load_budget.py` OK; `python3 scripts/migration-check.py` exit 0. The shell part of `commands.lint` (`bash -n`, shellcheck) covers `migrations/*.sh` and `scripts/*.sh`, none changed here.

## Invariant check

- Rules agree across agents: the three prompt call lines and the one mention name the `.py` in the same form.
- Plugin paths stay portable: the calls keep `${CLAUDE_PLUGIN_ROOT}`.
- Merging stays gated: the script reads a work tree and report files only.
- Allow table not edited; `test_allow_coverage.py` passes.

## Unverified assumptions added

None. The ticket's `git` subprocess assumption is exercised by the real-git tests (port test and model).

## Defects fixed

None found in code this ticket adds.

## Out-of-scope findings

- Deliberate non-replication: when `--skip-item` is given the value `--`, the `.sh` passed it into the heredoc argv, where `rest.index("--")` mis-split the arguments and the heredoc crashed with a traceback (exit 1). The port holds the skips and reports in separate lists, so `--` is an ordinary skip value. Reported for review; no test pins the old crash.
- `models/mutation-items.json` is 1058 lines because it is written with one field per line; the other models are compact. Content is the same.

## Verdict

verdict: needs_review
tip: 69c515745e6948cad7e0835310b257448925b835
