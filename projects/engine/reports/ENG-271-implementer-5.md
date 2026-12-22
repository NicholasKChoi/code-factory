# ENG-271 implementer report 5

- Ticket ENG-271, branch `eng-271-port-small-three`, tip `2b0aa969c1970a29089e739e7a7725b873e3fdba`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-271-port-small-three`. Base `origin/main` c4a1099. Three commits: models (edb6588, passing on the live `.sh`), ports plus caller switch plus `.sh` deletion (9b63cbc), one assertion cleanup (2b0aa96).

## Files touched
- `tests/acceptance/models/{agent-foreground-guard,tree-record,pr-comments}.json` and `tests/acceptance/test_{agent_foreground_guard,tree_record,pr_comments}_model.py`: total models, `origin.commit` = base tip.
- `scripts/agent-foreground-guard.py`, `scripts/tree-record.py`, `scripts/pr-comments.py`: the ports (docstring = old header with own name `.py`; the guard's header still names `agent-cap-guard.sh`).
- Deleted `scripts/agent-foreground-guard.sh`, `scripts/tree-record.sh`, `scripts/pr-comments.sh`.
- `references/common.md`, `agents/implementer.md`, `agents/acceptance-test.md`, `agents/retro.md`: call line is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tree-record.py" <task checkout>`; mentions renamed.
- `scripts/retro-gather.sh`: header comment `pr-comments.sh output` to `.py`.
- `tests/acceptance/test_agent_foreground_guard.py`, `test_tree_record.py`: run the `.py`; new archived-`.sh` comparison tests; usage test checks the line text.
- `tests/acceptance/test_retro_gather.py`, `test_drive_loop.py`: see edits below.

## Tests run
- Full suite `bash scripts/test-parallel.sh`: 105/105 modules passed. `test_allow_coverage.py` 20 OK, `test_load_budget.py` 8 OK, `commands.unit` 163 OK (66 skipped, discord.py absent), full `commands.lint` string rc=0 (`bash -n`, `py_compile`, shellcheck, `migration-check.sh`).
- Models: 24 generated tests (both `sh` from archive at origin.commit and `py`) pass. Invariants: guard denies only non-false, exact deny bytes; tree-record fails closed with no `hash` line; pr-comments call order and argv, stop at first gh failure.
- No acceptance spec file added outside the harness's own unit-style module tests; none needs the acceptanceSetup.

## Pre-existing tests edited
- `test_drive_loop.py:session_hooks` (+ new helper `guard_command`): expected guard command is `python3 <.py>` when the file exists, else `bash <.sh>` (ticket item 3).
- `test_drive_loop.py:PluginUpdateTest.script` returns the form the copy holds; new `as_form`; `test_lock_and_guards_serve_in_either_form` uses `as_form` for the `sh` and `py` rows; `test_guard_hooks_are_built_per_session` swaps `agent-cap-guard` (sh to py) and expects the foreground guard's `python3 .py` command in both sessions (respec 1 rule).
- `test_retro_gather.py:RetroCase.setUp` copies `pr-comments.py`; `test_a_pr_comments_py_alone_runs_and_its_output_is_the_source` drops the `os.remove` (respec 1 rule).
- `test_agent_foreground_guard.py` and `test_tree_record.py`: `SCRIPT`, subprocess interpreter, `test_usage_error` renamed `test_usage_error_names_the_script` with a stderr assertion (ticket item 3 / criterion 50).

## Doc claims
- Module docstrings are the old headers with own name changed (`scripts/*.py`). The ported `pr-comments.py` prints `usage: pr-comments.py <host/owner/repo> <pr>...` and exits 1 for no arguments (bash printed its unbound-variable message; exit code unchanged). `common.md:223`/`:246`, agents lines: only the script name/call form changed.

## Pinned outputs
- Model `pr-comments` stdout patterns pin the six exact `gh api` argv/jq lines for PRs 11 and 12 (the fake gh prints its argv). `tree-record` model pins `^hash [0-9a-f]{40}$` and git status lines ` M README.md`, `?? new.txt`.

## Mutation checks
`at 2b0aa969c1970a29089e739e7a7725b873e3fdba c41b51177f31e0cb`

| item | break (in `scripts/`) | alternative / note | failing line |
|------|-----------------------|--------------------|--------------|
| tests/acceptance/test_agent_foreground_guard.py:68 | agent-foreground-guard.py: reason text gets `"x"` appended | deny bytes must equal archived `.sh` | tests/acceptance/test_agent_foreground_guard.py:77 |
| tests/acceptance/test_agent_foreground_guard.py:73 | allow when flag is the string `"false"` (row 4); absent allowed (row 2); null allowed (rows 2,3) | rejected alternative: lenient flag parse | tests/acceptance/test_agent_foreground_guard.py:77 |
| tests/acceptance/test_agent_foreground_guard.py:77 | same breaks | | tests/acceptance/test_agent_foreground_guard.py:77 |
| claim tests/acceptance/test_agent_foreground_guard.py:68 deny output is byte-equal to the shell original | reason text altered (deny line differs) | | tests/acceptance/test_agent_foreground_guard.py:77 |
| tests/acceptance/test_tree_record.py:59 | tree-record.py: `diff --binary HEAD` becomes `diff HEAD` | | tests/acceptance/test_tree_record.py:80 |
| claim tests/acceptance/test_tree_record.py:59 clean tree | clean-only digest reversed (`digest[::-1]` when status empty) | | tests/acceptance/test_tree_record.py:80 |
| claim tests/acceptance/test_tree_record.py:59 tracked edit | status lines starting ` M` not printed | | tests/acceptance/test_tree_record.py:80 |
| claim tests/acceptance/test_tree_record.py:59 binary tracked edit | `--binary` dropped | | tests/acceptance/test_tree_record.py:80 |
| claim tests/acceptance/test_tree_record.py:59 untracked file / name with a space | path cut at first whitespace (`.split()[0]`) | space row fails | tests/acceptance/test_tree_record.py:80 |
| tests/acceptance/test_tree_record.py:75 | breaks above, each failing its own subTest | | tests/acceptance/test_tree_record.py:80 |
| tests/acceptance/test_tree_record.py:80 | same breaks | | tests/acceptance/test_tree_record.py:80 |
| tests/acceptance/test_tree_record.py:107 | usage line says `tree-record.sh` | | tests/acceptance/test_tree_record.py:110 |
| claim tests/acceptance/test_tree_record.py:107 exit code 2 | usage returns 1 | | tests/acceptance/test_tree_record.py:109 |
| tests/acceptance/test_tree_record.py:109 | usage returns 1 | | tests/acceptance/test_tree_record.py:109 |
| tests/acceptance/test_tree_record.py:110 | usage line says `.sh` | | tests/acceptance/test_tree_record.py:110 |

Breaks ran in the `mutate-271` scratch (created at the final tip by `checkout.sh scratch`; no provisioning needed, stdlib only), with my own runner under `/tmp/implementer-271`. `tree-record.py` on the task checkout before and after: status listing empty, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match). Two assertions that could not fail on any production break (archived `.sh`'s own output/exit) were deleted before the final run; the breaks were rerun at the final tip.

The listing does not list the model files' methods nor my `test_drive_loop.py` helper edits (no `test`/`row`/`assertion` lines); the model tests were run through the `sh` and `py` impls instead.

## Codegen, build, lint
No codegen/build set. Lint string: rc=0. `python3 -m py_compile` and `bash -n`/`shellcheck -S warning` on `retro-gather.sh`: clean.

## Invariant check
Rules agree across agents: all four prompt files now say `.py`; no `.sh` name remains (grep). Plugin paths portable: call uses `${CLAUDE_PLUGIN_ROOT}`. Merging stays gated: `pr-comments.py` only calls `gh api` reads.

## Unverified assumptions
None added to the ticket. Quirk notes: the port maps a signal-killed `gh` to 128+n and a missing `gh` to exit 127 with a one-line stderr, matching bash.

## Defects fixed / Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 2b0aa969c1970a29089e739e7a7725b873e3fdba
