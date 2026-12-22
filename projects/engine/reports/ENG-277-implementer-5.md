# ENG-277 implementer report 5

- Ticket ENG-277, branch `eng-277-port-merge-message`, tip `9e0abb2f74d998f1bfb316342f5833947b126931`, base `origin/main` 0e8336a309514a54f8bae3713463d3d0242f6799.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-277-port-merge-message` (created fresh; no own-commit check needed).

## Files touched

- `tests/acceptance/models/merge-message.json` (new): 13 states, 13 inputs, 25 transitions, `origin.commit` = base tip, `kind` one-shot, exits 0/1/2.
- `tests/acceptance/test_merge_message_model.py` (new): `ModelCase`; a state is the whole world (gh stub and PR, project files, reports names and mode).
- `scripts/merge-message.py` (new): the port. The body builder is the old Python heredoc, with `fail` as a `Failure` exception. The `next` call goes through `plugin.script_cmd`.
- `scripts/merge-message.sh`: deleted.
- `scripts/merge.sh`: two call lines now `python3 "$here/merge-message.py"`, docstring lines, and the two fallback texts name `.py`.
- `commands/manage.md`: the Auto-merge statement and the reconcile `integrated` row call `python3 ".../merge-message.py"`.
- `commands/upgrade.md`: the cost-list entry names `merge-message.py`.
- `tests/acceptance/test_merge_message.py`: script path, `sys.executable` in `prepare_utf8`, `plugin.py` copied in both copies, header test reads the docstring (same substrings), allow rule is the `python3` form.

## Tests run

- `test_merge_message` 22 OK; `test_merge_message_model` 50 OK (25 transitions x sh and py); `test_merge` 33 OK; `test_modelcheck` 35 OK (missing-model check); `test_allow_coverage` 20 OK; `test_load_budget` 8 OK; `test_plugin`, `test_allow`, `test_automerge`, `test_upgrade_plan` 62 OK.
- The model passed on the live `.sh` before the `.py` existed (25 tests). After deletion the `sh` impl runs the original from history at `origin.commit`, and all 50 pass.
- `commands.unit` (bot tests) not run: discord.py is absent locally, and the change touches no bot code.
- No acceptance spec file added beyond the model test. `allow.py --print` lists the `python3` rule for `merge-message.py` and no `bash` rule. No remaining `merge-message.sh` in the tree except the model's `origin.path`.

## Pre-existing tests edited

- `test_merge_message.py`: `MergeMessageCase.setUp` (script path), `prepare_utf8` (interpreter), `full_device_body` and `counter_copy` (copy `plugin.py`), `test_usage_errors...` and `CleanTest.clean` (path), `HeaderTest` (docstring, same substrings), `MergeMessageAllowTest` (`python3` rule). The ticket's Scope item 3 allows each. No assertion was weakened.

## Doc claims

- The module docstring is the old header with the name changed. Every sentence is checked by the unchanged `test_merge_message.py` cases and by the model.
- Comment in `build`: "Raise here, as a body-build failure, on text the file cannot hold (a trailer that is not UTF-8)." True: `title.encode`/`text.encode` raise `UnicodeEncodeError`, which `prepare` maps to `body build failed`.
- Model docstring, "sitecustomize that silences Python's traceback" and "PYTHONUTF8": see `call()` in `test_merge_message_model.py`.

## Pinned outputs

None pinned from the engine.

## Mutation checks

`mutation-items.sh` at `9e0abb2f74d998f1bfb316342f5833947b126931 4f2699755a1360e7` lists no item: the diff adds or changes no `test_` method, table row, or assertion line. The edits to `test_merge_message.py` are path, interpreter, and setup changes, and the model test defines state and input methods, which the model checker runs as transitions. No `mutate-<id>` scratch was created and no break was made, so there is no tree-record before and after. I did not mutation-check the model's transitions.

## Quirks kept (for BACKLOG.md follow-ups)

- `body build failed: python3 exited 1` is printed for any unexpected exception, though no `python3` subprocess runs now. Kept so the text matches the `.sh`.
- The `printed no path` counter failure cannot be reached with the real `next`, so the model covers only `counter call failed: next.py exited N`. `test_a_failed_counter_names_next_py` covers both texts.
- The model silences Python tracebacks (`sitecustomize` through `PYTHONPATH`) so the `.sh`'s stderr traceback and the `.py`'s empty stderr compare equal for `body build`.
- The model's reports-mode states (0o300, 0o500) need a non-root user.
- Ticket and graph reads use the locale's default encoding, as before.

## Codegen, build, lint

No codegen or build set. Lint stages run: `bash -n`, `py_compile`, `test_allow_coverage`, `test_load_budget`, `migration-check.sh` all pass. `shellcheck` is not installed (the lint command prints a skip).

## Invariant check

- Merging stays gated: the script only reads a PR and writes a message file, with no `gh pr create`, `ready`, or `merge`.
- Rules agree across agents: `manage.md` and `upgrade.md` have no `merge-message.sh`.
- Plugin paths stay portable: both prompt calls keep `${CLAUDE_PLUGIN_ROOT}`.

## Unverified assumptions added

None.

## Defects fixed

None found in the touched code.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 9e0abb2f74d998f1bfb316342f5833947b126931
