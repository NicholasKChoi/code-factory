# ENG-269: Port code-repo.sh to code-repo.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: high
- **Invariants**: No owner answer is lost (Paths bot/**; the search of bot/ for a reader of the changed message found none, and no bot code changes); Merging stays gated (Paths include scripts/**; the port opens no PR); Rules agree across agents (the call line changes in agents/, commands/); Plugin paths stay portable (prompt call lines keep `${CLAUDE_PLUGIN_ROOT}`); State upgrades are never skipped (Paths include scripts/init-state.sh; only a comment there changes, no state format or layout)
- **Unverified assumptions**: `git rev-parse --path-format=absolute --git-common-dir` and `git config --get` print and fail the same way when run from Python `subprocess` as from bash (git 2.31 or later for `--path-format`; a failed `rev-parse` prints `fatal: ...` on stderr and nothing on stdout); a shell caller finds `python3` on its `PATH` (the design's calling convention for a not-yet-ported shell caller, and the form the allow rules cover)
- **LOC estimate**: 20 (`scripts/code-repo.py` about 15 lines of logic; a few call-line edits in seven shell scripts; models, tests, docstring, and prompt edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-312
- **On merge**: none
- **Source**: `design/M7.md` Behavior rules "port of `<name>`" and "port, a caller is a not-yet-ported `.sh`", Contracts "Script names in other scripts' output", criteria M7.1, M7.2, M7.6; `plans/M7.md` row F and the port recipe

## Context

`scripts/code-repo.sh` prints the code repo's main checkout for any path inside the code repo, its worktrees, or the state dir and task or scratch clones (reading `code-factory.repo` from the clone's git config, else the parent of `git rev-parse --git-common-dir`). It is a leaf of the call graph that seven shell scripts, three prompts, the hook, and several Python scripts call, so porting it early lets later ports (`checkout`, `lock`, `discovery`, `locate`, `pull-main`, `upgrade-plan`, `drive-loop`) depend on it. Risk is `high` and not the planner's `standard`: the ticket edits a call line in `scripts/lock.sh`, a `REPO.md` `criticalPaths` entry with no `symbols`, so any non-test change to that file applies.

## Scope

Follow the milestone design's port recipe in its order: model and model test first (passing on the live `.sh`), then the `.py`, then every caller, then delete the `.sh`. Names are the design's: `ModelCase`, `load_model`, `tests/acceptance/models/<name>.json`.

1. **Model** (both files new). `tests/acceptance/models/code-repo.json` (`kind` `one-shot`, `origin.path` `scripts/code-repo.sh`, `origin.commit` the PR's base tip) and `tests/acceptance/test_code_repo_model.py`, a `ModelCase` subclass. The model records the `.sh` behavior as it is. Cases it must cover (state and input ids are the implementer's):
   - the clone's git config holds `code-factory.repo`: that value is printed, whatever the git common dir is;
   - an empty `code-factory.repo` value, or none: the parent of `git rev-parse --path-format=absolute --git-common-dir` is printed (main checkout, and a linked worktree of the code repo, which prints the main checkout, not the worktree);
   - a value is printed as stored, with only the trailing newline removed (a value with surrounding spaces keeps them);
   - the path argument is used when given, and the current directory when not;
   - a path that is not in a git repo, or does not exist, with no `code-factory.repo` config: nothing on stdout, git's `fatal:` text on stderr, and exit 128 (under `set -euo pipefail` the failed `rev-parse` assignment aborts the script before `dirname` runs). Callers rely on the failure: `lock.sh`, `upgrade-plan.sh`, and `locate.sh` fail, `link.py` raises `Exit`, `reconcile.py` raises `ReadFailed`. (respec 1)
   - `exits` is every code the header documents: the header's `Exit 128:` line, so the model's `exits` holds `128` and `0`. (respec 1)
2. **Port** (new file). `scripts/code-repo.py`: `#!/usr/bin/env python3`, stdlib only, the module docstring is the old header with `code-repo.sh` changed to `code-repo.py` (usage line included). Arguments, the single stdout line on success, passing git's stderr through (the config read's stderr is discarded, as today), and the failure case (empty stdout, exit 128) stay as the model records. The docstring keeps the `Exit 128:` line. (respec 1)
3. **Callers.**
   - Shell callers, each call line changed to call the new `scripts/code-repo.py` (Scope item 2) in `python3 "$here/code-repo.py"` form (respec 2) (keep each file's own `$scripts`/`$here`/`dirname` spelling and its `$(...)` capture, `2>/dev/null`, and `||` handling): `scripts/checkout.sh` (`load_factory`), `scripts/discovery.sh`, `scripts/drive-loop.sh`, `scripts/lock.sh`, `scripts/locate.sh`, `scripts/pull-main.sh`, `scripts/upgrade-plan.sh`. In `scripts/drive-loop.sh` the plugin-updated check's list of literal-path files (written by ENG-266) names the new `scripts/code-repo.py` (Scope item 2) instead of `code-repo.sh`, next to the call line.
   - Prompt call lines: `agents/spec-gate.md`, `agents/ticket.md`, `commands/manage.md` (low-risk spec check) call the new `scripts/code-repo.py` (Scope item 2) as `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.py" "$PROJECT_DIR"`; the `code-repo.sh` entry in `commands/upgrade.md`'s allow-rule check list becomes the new `code-repo.py`. (respec 2) Rule: every statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, and `README.md` that names the script changes (the search found only these four files naming `code-repo.sh`). (respec 4)
   - `docs/guide.md` "Where state lives" (added by ENG-312, integrated before this ticket, so the order is fixed: ENG-312 first, then this port) describes the script as "the plugin's `code-repo` script", with no extension, and states its resolution order (the `code-factory.repo` config first, then the parent of the git common dir), its empty stdout and git's fatal text on stderr for a missing path or a path outside any git repo, and its non-zero exit. The implementer reads that paragraph against the new `scripts/code-repo.py` (Scope item 2) and changes any statement the port makes untrue; if it gains a file name for the script, the name is `code-repo.py`. The paragraph's mentions of `init-state.sh` and `checkout.sh` belong to those scripts' own ports and stay. (respec 4)
   - Other mentions of the old name in scripts, as a rule: comments, docstrings, and messages that name `code-repo.sh` change to the new `scripts/code-repo.py` (Scope item 2). Found: `scripts/init-state.sh` header, `scripts/pull-main.sh` header, `scripts/upgrade-plan.sh` header (two places), `scripts/reconcile.py` docstring (two places) and the `ReadFailed` message that begins `code-repo.sh:`, `scripts/run-pass.py` docstring. Per the owner's answer, a message that names the script changes to the `.py` name; a grep for a parser of the `code-repo.sh:` message found none (it is only printed), and the implementer repeats the grep over `scripts/`, `bot/`, and `tests/` before the change and accepts both forms in any reader it finds.
   - Python and hook callers (`scripts/link.py`, `scripts/reconcile.py`, `scripts/run-pass.py`, `hooks/register.ts`) already call through the resolver after ENG-265, so their call code needs no edit; verify that at the base before assuming it, and if one still names the file literally, switch it to the resolver.
   - Tests, as a rule: every test that names `code-repo.sh` as a file (a copy into a fake plugin dir, a stub, a path to run, header text) changes to the new `scripts/code-repo.py` (Scope item 2). (respec 2) `tests/acceptance/test_code_repo.py` stays alongside the model test: its `SCRIPT` and run path become `code-repo.py`; `header_exit_code` reads the docstring instead of splitting on `set -euo`, keeping the assertion that the header's exit code equals the real one; the `ReadFailed` prefix assertion becomes `code-repo.py: `. Other files found, as examples (respec 1): `test_drive_end_sweep.py`, `test_take_request.py`, `test_drive_loop.py` (`LITERAL` and its fake plugin copy loop), `test_python_allow_rules_migration.py` (`COPIED` and the "no code-repo script" row; the migration itself stays frozen), `bot/tests/test_discord.py` (its copy of `lock.sh` and `code-repo.sh`). The `test_allow_coverage.py` test that builds a `code-repo.sh` allow rule from the real plugin root is run at the base and kept green; edit it only if it fails. Also found, as examples: `tests/acceptance/test_upgrade_plan.py` `COPIED` (its copied `lock.sh` also calls `code-repo`, so the copy list holds `code-repo.py`); `tests/acceptance/test_checkout.py` `test_code_repo_header_names_task_and_scratch_checkouts_and_resolves_them`, which splits the header on `set -euo` and must read the docstring instead, with the same assertion on its text; any fake plugin root a caller's test builds (such as `driver_plugin` in `test_drive_loop.py`, and ENG-266's `plugin-updated` file-removal rows). The synthetic call-line strings inside `tests/acceptance/test_allow_coverage.py`'s lint tests are inputs to the linter and stay as they are; the plugin-wide coverage test over the real tree must stay green.
4. **Delete** `scripts/code-repo.sh`. The `allow` table needs no edit (ENG-267 emits the `.py` rule always and the `.sh` rule only while the file exists).

**Out of scope:** `migrations/*.sh` and `migrations/*.md` (frozen; migrations 001 and 005 reach the script through the resolver ENG-267 adds); the `allow` table; porting any caller; changing the failure exit code.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The model passes for the `sh` impl on the live `.sh` before the `.py` is added, and for both impls after; it covers each case in Scope item 1, and loads without `ModelError`. `origin.commit` is the PR's base tip.
- [ ] A linked worktree of the code repo prints the main checkout (the parent of the common dir), and a clone whose git config holds `code-factory.repo` prints that value instead of the common-dir parent; a test fails if the config is ignored or if an empty value is printed instead of falling back.
- [ ] A path outside any git repo, or a missing path, prints nothing on stdout, git's `fatal:` text on stderr, and exits 128, and a stored config value with surrounding whitespace is printed unchanged apart from the trailing newline; a test fails under a port that prints a line or exits 0 for the first case or strips the value for the second. (The `.sh` does both, so a model written on it holds; `test_code_repo.py` already asserts the first.) (respec 1)
- [ ] The missing-model check of ENG-264 passes with `scripts/code-repo.sh` gone (it requires `models/code-repo.json` then), and a test asserts `scripts/code-repo.sh` does not exist while `scripts/code-repo.py` does.
- [ ] `scripts/code-repo.py` starts with `#!/usr/bin/env python3`; its docstring names `code-repo.py` and does not name `code-repo.sh` (respec 3); a test run of `python3 scripts/code-repo.py` succeeds without the exec bit.
- [ ] With `scripts/code-repo.sh` absent, each of the seven shell callers (checkout, discovery, drive-loop, lock, locate, pull-main, upgrade-plan) reaches its code-repo call through `code-repo.py`: for each, a test (existing, or added in that caller's own test file) runs a command that reaches the call and fails when the call line still names the `.sh`. The implementer lists which test covers which caller in the report.
- [ ] `drive-loop`'s plugin-updated check treats `code-repo.py` as the required file: a fake plugin root holding only `code-repo.py` runs a pass, and one with it removed ends the loop with `plugin-updated` and no further session. At the base (with only `code-repo.sh` listed) the second case does not end for that reason.
- [ ] When the code-repo step of `reconcile.py` fails, it exits 1 with a message naming `code-repo.py`, and no reader of that message in `scripts/`, `bot/`, or `tests/` fails on the new name.
- [ ] No statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, or `README.md` names `code-repo.sh`, and every prompt call line for the script uses the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.py"` form. (review-checked text)
- [ ] `docs/guide.md` "Where state lives" describes the ported script truly: its resolution order, its empty stdout and stderr text on failure, and its non-zero exit match `scripts/code-repo.py`, and any file name it gives the script is `code-repo.py`. (review-checked text) (respec 4)
- [ ] Every other pre-existing test keeps its assertions; the edits are the file-name and call-line changes in Scope item 3. `test_load_budget.py`, `test_allow_coverage.py`, and `commands.lint` pass, and `bash -n` and `shellcheck -S warning` pass on each edited shell script.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: the ticket described a `.` and exit 0 for a path outside a repo, but the `.sh` prints nothing and exits 128 (documented in its header); `tests/acceptance/test_code_repo.py` had no disposition.
- Changed: model, port, and criterion 3 now record empty stdout and exit 128 with `Exit 128:` kept in the docstring; the BACKLOG follow-up is dropped; `test_code_repo.py` and the other tests naming the `.sh` are listed.
- No branch work exists yet.

## Re-spec 2 - 2026-12-22

- Underspecified: Scope items 3 and 4 named `code-repo.py` as a call target without saying it is the new file of Scope item 2, so lint reported it as missing at the base.
- Changed: each of those Scope lines now names "the new `scripts/code-repo.py` (Scope item 2)" at its first mention; no behavior or criterion changed.
- No branch work exists yet.

## Re-spec 3 - 2026-12-22

- Underspecified: criterion 5 said the docstring names no `.sh`, but Scope item 2 keeps a header that also names `init-state.sh` and `checkout.sh`.
- Changed: criterion 5 now requires the docstring to name `code-repo.py` and not name `code-repo.sh`; no Scope change.
- No branch work exists yet.

## Re-spec 4 - 2026-12-22

- Underspecified: the ticket did not name ENG-312, which adds a `docs/guide.md` paragraph describing the script, so the merge order and the guide's disposition were unknown.
- Changed: ENG-312 (already integrated, commit f04bd5d) is in Depends on; Scope item 3 names the guide paragraph and has the implementer keep it true against the port; a review-checked criterion covers it.
- No branch work exists yet.
