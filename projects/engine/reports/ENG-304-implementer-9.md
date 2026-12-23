# ENG-304 implementer report 9 (rework 1)

- Ticket ENG-304, branch `eng-304-port-pull-main`, tip `2ce4ad22e417e9c12621a3236bc7a53f9ca23e4f`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-304-port-pull-main`. `checkout.sh task` reused the checkout; no `origin/eng-304-port-pull-main` ref existed, so no own-commit check applied; the tip stayed 38a9bfd before my commit.

## Checklist done

- [x] `tests/acceptance/test_pull_main_model.py:6` module docstring sentence replaced with the exact text (the sentence spans source lines 6-7; now one line 6).
- [x] `tests/acceptance/test_pull_main_model.py:69` `build` docstring replaced with the exact text.
- [x] Two claim rows added below. The ticket's line numbers :258/:259/:260 are off by one against `mutation-items.sh` (test def is :257, assertions :258 and :259), so the rows use :257, :258, :259.

## Files touched

- `tests/acceptance/test_pull_main_model.py`: the two docstrings only. No code change.

## Tests run

- `test_pull_main_model.py` (`python3 -m unittest discover -s tests/acceptance -p test_pull_main_model.py`): 45 pass, after the docstring edit.

## Doc claims

- Module docstring: "...makes origin's main one commit (remote.txt) ahead (except `ahead`, which instead commits local.txt to the checkout and leaves origin as it is)..." and `build` docstring: "Origin's main gets remote.txt unless `relation` is `ahead`; ..." Both are the exact text the ticket gave; `build` in `test_pull_main_model.py` is the code they describe (the `relation == "ahead"` branch).

## Mutation checks

`mutation-items.sh` line: `at 2ce4ad22e417e9c12621a3236bc7a53f9ca23e4f 3e3331ac23a51b98`. Only the docstrings changed since the table in report 7; every other row stands (same lines, same text), repeated here. The model JSON is listed by the script as "unrecognized test file kind".

The two new claim rows were run in scratch `mutate-ENG-304` (provisioned only by `checkout.sh scratch`; stdlib only, no install or codegen), each break reset before the next. `tree-record.py` on the task checkout before and after the scratch: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing both times; they match. The rows from report 7 ran in the same way at the earlier tip.

| item | break (file:change) | failing line |
|------|---------------------|--------------|
| tests/acceptance/test_pull_main.py:85 | `scripts/pull-main.py` current check drops the `--is-ancestor` branch, so ahead is not current | tests/acceptance/test_pull_main.py:90 |
| claim tests/acceptance/test_pull_main.py:85 is current | same break | tests/acceptance/test_pull_main.py:90 |
| claim tests/acceptance/test_pull_main.py:85 changes nothing | `git branch extra` before printing `current` | tests/acceptance/test_pull_main.py:91 |
| tests/acceptance/test_pull_main.py:90 | `old[:7]` in the current line | tests/acceptance/test_pull_main.py:90 |
| tests/acceptance/test_pull_main.py:91 | `git branch extra` before printing `current` | tests/acceptance/test_pull_main.py:91 |
| tests/acceptance/test_pull_main.py:93 | `git()` returns None on failure instead of exiting (maps a guard failure into the pull) | tests/acceptance/test_pull_main.py:101 |
| claim tests/acceptance/test_pull_main.py:93 exits with git's status | `sys.exit(1)` in `git()` (rejected alternative: exit 1) | tests/acceptance/test_pull_main.py:101 |
| claim tests/acceptance/test_pull_main.py:93 prints no line | `git()` prints `skipped: tracked changes` then exits with git's status | tests/acceptance/test_pull_main.py:102 |
| tests/acceptance/test_pull_main.py:101 | `sys.exit(1)` in `git()` | tests/acceptance/test_pull_main.py:101 |
| tests/acceptance/test_pull_main.py:105 | usage branch returns 1 | tests/acceptance/test_pull_main.py:118 |
| claim tests/acceptance/test_pull_main.py:105 exits 2 | usage branch returns 1 | tests/acceptance/test_pull_main.py:118 |
| claim tests/acceptance/test_pull_main.py:105 names the script | `die` prefix `pull-main.sh:` | tests/acceptance/test_pull_main.py:120 |
| claim tests/acceptance/test_pull_main.py:105 no stdout | `die` prints to stdout | tests/acceptance/test_pull_main.py:119 |
| tests/acceptance/test_pull_main.py:116 | row (argv=[]) usage returns 1; row bad name: `check-ref-format` check removed; row nowhere: `isdir` check removed; row outside: `find_repo` failure returns the path | tests/acceptance/test_pull_main.py:118, :118, :120, :118 |
| tests/acceptance/test_pull_main.py:118 | usage branch returns 1 | tests/acceptance/test_pull_main.py:118 |
| tests/acceptance/test_pull_main.py:119 | `die` prints to stdout | tests/acceptance/test_pull_main.py:119 |
| tests/acceptance/test_pull_main.py:120 | `die` prefix `pull-main.sh:`; `isdir` check removed | tests/acceptance/test_pull_main.py:120 |
| tests/acceptance/test_pull_main.py:126 | create `scripts/pull-main.sh`; shebang `#!/usr/bin/python3` | tests/acceptance/test_pull_main.py:127, :130 |
| claim tests/acceptance/test_pull_main.py:126 sh is gone | create `scripts/pull-main.sh` | tests/acceptance/test_pull_main.py:127 |
| claim tests/acceptance/test_pull_main.py:126 py starts with the shebang | shebang `#!/usr/bin/python3` | tests/acceptance/test_pull_main.py:130 |
| tests/acceptance/test_pull_main.py:127 | create `scripts/pull-main.sh` | tests/acceptance/test_pull_main.py:127 |
| tests/acceptance/test_pull_main.py:130 | shebang `#!/usr/bin/python3` | tests/acceptance/test_pull_main.py:130 |
| tests/acceptance/test_pull_main.py:132 | docstring usage line `pull-main`; `(was pull-main.sh)` appended; `code-repo.sh` in docstring | tests/acceptance/test_pull_main.py:135, :136, :137 |
| claim tests/acceptance/test_pull_main.py:132 names the py | docstring usage line `pull-main` | tests/acceptance/test_pull_main.py:135 |
| claim tests/acceptance/test_pull_main.py:132 no sh script | `(was pull-main.sh)` appended; `code-repo.sh` in docstring | tests/acceptance/test_pull_main.py:136, :137 |
| tests/acceptance/test_pull_main.py:135 | docstring usage line `pull-main` | tests/acceptance/test_pull_main.py:135 |
| tests/acceptance/test_pull_main.py:136 | `(was pull-main.sh)` appended to the docstring | tests/acceptance/test_pull_main.py:136 |
| tests/acceptance/test_pull_main.py:137 | `code-repo.sh` in the docstring | tests/acceptance/test_pull_main.py:137 |
| tests/acceptance/test_pull_main.py:205 | `skip()` returns 3 | tests/acceptance/test_pull_main.py:205 |
| tests/acceptance/test_pull_main.py:207 | per skip row: detached text, each of the six markers removed from `MARKERS`, tracked-changes text, not-fast-forwardable text, fetch check removed | tests/acceptance/test_pull_main.py:207 |
| tests/acceptance/test_pull_main_model.py:257 | create `scripts/pull-main.sh`; move `pull-main.py` away | tests/acceptance/test_pull_main_model.py:258, :259 |
| claim tests/acceptance/test_pull_main_model.py:257 the live sh is gone | create `scripts/pull-main.sh` | tests/acceptance/test_pull_main_model.py:258 |
| claim tests/acceptance/test_pull_main_model.py:257 the py exists | move `scripts/pull-main.py` away | tests/acceptance/test_pull_main_model.py:259 |
| tests/acceptance/test_pull_main_model.py:258 | create `scripts/pull-main.sh` | tests/acceptance/test_pull_main_model.py:258 |
| tests/acceptance/test_pull_main_model.py:259 | move `scripts/pull-main.py` away | tests/acceptance/test_pull_main_model.py:259 |
| choice: untracked files do not block (rejected alternative) | status with `--untracked-files=normal` | tests/acceptance/test_pull_main.py `test_untracked_files_do_not_block` `assertTrue(... "pulled")` |
| choice: fast-forward, no merge commit (rejected alternative) | `merge --no-ff` | tests/acceptance/test_pull_main.py `test_fast_forwards_a_clean_checkout_behind_origin` HEAD equals new |
| choice: act on the code repo, not the argument's (rejected alternative) | `repo = path` | `test_a_checkout_path_resolves_to_the_main_checkout`, `test_the_factory_dir_acts_on_the_code_repo` |
| model transition pull-detached (py) | skip text `skipped: detached` | `test_py_pull_detached` stdout regex |
| model transition pull-untracked-in-the-way (py) | pull-failed skip replaced by `pass` | `test_py_pull_untracked_in_the_way` stdout regex |

## Build, lint

Docstring-only change; no code, codegen, or build step touched. The full-branch results in report 7 stand.

## Invariant check

Unchanged from report 7; this pass edits two docstrings.

## Verdict
verdict: needs_review
tip: 2ce4ad22e417e9c12621a3236bc7a53f9ca23e4f
