# ENG-304: Port pull-main.sh to pull-main.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (Paths include commands/**; the call line in manage.md and the allow-check entry in upgrade.md change together); Plugin paths stay portable (the prompt call line keeps `${CLAUDE_PLUGIN_ROOT}`); Merging stays gated (Paths include scripts/**; the port opens no PR and runs no `gh`); State upgrades are never skipped (Paths include templates/**; the search of `templates/` found no mention, and no state format or layout changes); No owner answer is lost (Paths bot/**; the search of `bot/` found no mention, and no bot code changes)
- **Unverified assumptions**: a Python `subprocess` run of `git` prints and fails the same way as the shell's (`symbolic-ref -q` exits 1 with no output on a detached HEAD; `rev-parse --path-format=absolute --git-path` needs git 2.31 or later); killing the fetch's process group after 60 s ends `git fetch` and its `git-remote-*` helper the way `timeout --kill-after=5 60` does, which a test cannot wait out
- **LOC estimate**: 60 (`scripts/pull-main.py` about 60 lines of logic; models, tests, docstring, and prompt edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-269
- **On merge**: REPO.md Conventions not captured in styleSources: change `pull-main.sh` to `pull-main.py` in the plugin-main-checkout bullet
- **Source**: `design/M7.md` Behavior rules "port of `<name>`", Contracts "Ported script" and "Script names in other scripts' output", criteria M7.1, M7.2, M7.6; `plans/M7.md` row AN and the port recipe

## Context

`scripts/pull-main.sh` fast-forwards the code repo's main checkout to origin's base branch when that is safe and prints one status line (`pulled`, `current`, or `skipped: <reason>`); reconcile runs it after a merge that changed a plugin directory. It runs against the owner's own checkout, so every guard (wrong branch, detached HEAD, tracked changes, operation in progress, not fast-forwardable) must still skip without touching anything. The merge that deletes `pull-main.sh` is pulled by the old script, which bash keeps reading from its open inode.

## Scope

Follow the milestone design's port recipe in its order: model and model test first (passing on the live `.sh`), then the `.py`, then every caller, then delete the `.sh`. Names are the design's: `ModelCase`, `load_model`, `tests/acceptance/models/<name>.json`.

1. **Model** (both files new). `tests/acceptance/models/pull-main.json` (`kind` `one-shot`, `origin.path` `scripts/pull-main.sh`, `origin.commit` (respec 1) a commit reachable from the base branch at which `scripts/pull-main.sh` is a file with the behavior the model records; the `sh` impl is replayed from it after the `.sh` is deleted, so it is not the PR's own base tip) and `tests/acceptance/test_pull_main_model.py`, a `ModelCase` subclass. The model records the `.sh` behavior as it is. State and input ids are the implementer's; cases it must cover, each a (state, input) pair with a transition or an `impossible` entry:
   - the checkout is behind origin and clean: `pulled <old> -> <new>` (12-character shas), checkout at origin's tip, exit 0;
   - at origin's tip, and ahead of origin: `current <tip>`, nothing changes, exit 0;
   - every `skipped:` reason in the header: wrong branch, detached HEAD, tracked changes (staged and unstaged), each operation marker the script checks (`MERGE_HEAD`, `CHERRY_PICK_HEAD`, `REVERT_HEAD`, `BISECT_LOG`, `rebase-merge`, `rebase-apply`), not fast-forwardable (diverged), fetch failed (origin unreachable), pull failed (an untracked file would be overwritten); a skip changes nothing in the checkout;
   - untracked files alone do not block the pull;
   - bad arguments (not two), an invalid branch name, a path that is not a directory, and a path with no resolvable code repo: exit 2 with the script's message on stderr and nothing on stdout;
   - `exits` holds every code the header documents that a model can reach (`0`, `2`). The header's "git's own nonzero status when a guard command fails" is not a model state; a unit test in `test_pull_main.py` covers it (see criteria).
2. **Port** (new file). `scripts/pull-main.py`: `#!/usr/bin/env python3`, stdlib only, the module docstring is the old header with two name changes and no other: `pull-main.sh` becomes `pull-main.py` (usage line and every message prefix included), and the header's "anything code-repo.sh accepts" names `code-repo` instead of `code-repo.sh` (respec 2). Arguments, the single stdout line, the skip reasons' text, exit codes, the 60-second fetch bound (`--no-auto-maintenance`, the same refspec, stderr discarded), and the "never merges, rebases, resets, stashes, or touches another branch" guarantee stay as the model records. It finds the code repo by calling `code-repo` as a subprocess through `plugin.script_cmd` (never by import), keeping the old fallback: an empty result, a non-directory, or a path that is not a git dir is exit 2 with the "no code repo found" message. Where a guard git command fails, the script exits with git's status, as `set -e` does today.
3. **Callers.**
   - Prompt call line: `commands/manage.md` Reconcile (the sentence that runs `pull-main.sh "$FACTORY_DIR" <baseBranch>`) becomes `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.py" "$FACTORY_DIR" <baseBranch>` (the file is the new one from item 2), with the Plugin script calls shape unchanged. The `pull-main.sh` entry in `commands/upgrade.md`'s allow-rule check list becomes `pull-main.py`. Rule: every statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, and `README.md` that names the script changes (the search found only these two files).
   - Shell callers: none (the search of `scripts/` found no shell script that calls `pull-main`, and `reconcile.py` and the other Python scripts do not name it). The `code-repo` call inside `pull-main.sh` is already `python3 "$here/code-repo.py"` after ENG-269, and the whole file is replaced here.
   - Other mentions of the old name: comments, docstrings, and messages in scripts, `bot/`, `hooks/`, and tests that name `pull-main.sh` change to the `.py` name; the search found none besides the script itself and `scripts/allow.py`'s `("pull-main", " *")` table entry, which needs no edit (it emits the `.py` rule always and the `.sh` rule only while the file exists). Per the owner's answer, a message that names the script changes to the `.py` name; the search found no reader that parses a `pull-main.sh:` message, and the implementer repeats the grep over `scripts/`, `bot/`, and `tests/` before the change and accepts both forms in any reader it finds.
   - Tests, as a rule: every test that names `pull-main.sh` as a file or in a string changes to the `.py`. Found, as examples: `tests/acceptance/test_pull_main.py` (`SCRIPT`), and the `pull-main.sh` call line among the prompt calls in `tests/acceptance/test_allow_coverage.py`'s test of the base rules, which is parsed against rules printed from the live `allow` and so must name the `.py` once the `.sh` is gone (that test's count of calls and its other lines belong to their own ports and stay). Python callers need nothing.
4. **Delete** `scripts/pull-main.sh`.

Ordering with ENG-283 (respec 1): ENG-283's Scope lists `scripts/pull-main.sh` in a comment edit. This ticket deletes that file, so ENG-283 drops it from its comment list; this ticket does not edit ENG-283's files.

**Out of scope:** `migrations/*.sh` and `migrations/*.md` (frozen; the search found no migration that calls the script); the `allow` table; the reconcile prompt's handling of the status line; fixing any `.sh` quirk the model exposes (it goes to BACKLOG.md as a `[follow-up ENG-304]` item in the report, not fixed here).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) The model test passes for both the `sh` impl (run from `origin.commit`, with `scripts/pull-main.sh` gone from the working tree) and the `py` impl; the model covers each case in Scope item 1 and loads without `ModelError`.
- [ ] A checkout behind origin on the base branch with no tracked changes is fast-forwarded to origin's tip with no merge commit, and an untracked file alone does not stop it; a test fails under a port that skips on untracked files or makes a merge commit.
- [ ] Each skip case (wrong branch, detached HEAD, staged change, unstaged change, each operation marker the script checks, diverged local branch, unreachable origin, an untracked file in the way of the pull) prints one `skipped:` line naming its reason, exits 0, and leaves HEAD, the index, the working tree, and every branch unchanged; a test fails under a port that skips with a different first word or alters any of them. `test_pull_main.py` derives its skip rows from the loaded model's transitions via `load_model`, so a marker or reason in the model without a row fails. (respec 1)
- [ ] At origin's tip, and with local commits ahead of origin's tip, the first word is `current` and nothing changes; a test fails under a port that reports `pulled` or `skipped` for the ahead case.
- [ ] A bad argument count, an invalid branch name, a non-directory path, and a path with no resolvable code repo each exit 2 with a message naming `pull-main.py` on stderr and no stdout; a test fails under a port that exits 1 or prints to stdout.
- [ ] When a guard git command fails (a corrupt index under `status`, for example), the script exits with git's own nonzero status and prints no status line; a test fails under a port that maps it to a `skipped:` line or to exit 1.
- [ ] The path argument may be the code repo, one of its checkouts, or the state dir, and the script acts on the code repo's main checkout in each case (a task checkout of the code repo as the argument pulls the main checkout, not that clone); a test fails under a port that pulls the argument's own repo.
- [ ] The missing-model check of ENG-264 passes with `scripts/pull-main.sh` gone (it requires `models/pull-main.json` then), and a test asserts `scripts/pull-main.sh` does not exist while `scripts/pull-main.py` does.
- [ ] `scripts/pull-main.py` starts with `#!/usr/bin/env python3`; its docstring names `pull-main.py` and contains no `pull-main.sh` and no `code-repo.sh` (respec 2); a test run of `python3 scripts/pull-main.py` succeeds without the exec bit.
- [ ] `test_allow_coverage.py` passes with the manage.md call line in the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.py"` form: its rule is found among the rules `allow` prints, and the `.sh` rule is not printed.
- [ ] No statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, or `README.md` names `pull-main.sh`, and the prompt call line for the script uses the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.py"` form. (review-checked text)
- [ ] Every other pre-existing test keeps its assertions; the edits are the file-name and call-line changes in Scope item 3. `test_load_budget.py`, `test_allow_coverage.py`, and `commands.lint` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: `origin.commit` pinned the PR's base tip; a stale `allow.sh` path; a count of markers and an undefined shared table; overlap with ENG-283's comment edit.
- Changed: `origin.commit` rule, criterion 1 end state, marker list, skip rows from the loaded model, `allow.py` path, ENG-283 ordering line.
- Stands: all other scope and criteria.

## Re-spec 2 - 2026-12-22

- Underspecified: the docstring rule left `code-repo.sh` in the header while the criterion forbade `.sh` names.
- Changed: Scope item 2 states the two name changes; the docstring criterion forbids `pull-main.sh` and `code-repo.sh`.
- Stands: all other scope and criteria.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-304-review-8.md; passed tips: none; bounced tip: 38a9bfd436c03db3862e2d9cced39a0a0c484a03

### Required fixes
- [ ] tests/acceptance/test_pull_main_model.py:6 - (text) Replace the sentence "Every state builder starts from the clean checkout on main, makes origin's main one commit (remote.txt) ahead, and then applies its own change, so a state's facts are all it differs by." with exactly:
  "Every state builder starts from the clean checkout on main, makes origin's main one commit (remote.txt) ahead (except `ahead`, which instead commits local.txt to the checkout and leaves origin as it is), and then applies its own change, so a state's facts are all it differs by."
- [ ] tests/acceptance/test_pull_main_model.py:69 - (text) Replace the docstring "Origin's main gets remote.txt, which `relation` says whether the checkout also holds." with exactly:
  "Origin's main gets remote.txt unless `relation` is `ahead`; `relation` says what the checkout holds: remote.txt too (`at`), a local.txt commit origin lacks (`ahead`, `diverged`), or neither (`behind`)."
- [ ] tests/acceptance/test_pull_main_model.py:258 - Add two claim rows to the next implementer report's Mutation checks: `claim tests/acceptance/test_pull_main_model.py:258 the live sh is gone` (break: create scripts/pull-main.sh; failing tests/acceptance/test_pull_main_model.py:259) and `claim tests/acceptance/test_pull_main_model.py:258 the py exists` (break: move pull-main.py away; failing tests/acceptance/test_pull_main_model.py:260). No code change.
