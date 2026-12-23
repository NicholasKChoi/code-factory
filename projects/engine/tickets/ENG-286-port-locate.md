# ENG-286: Port scripts/locate.sh to locate.py with a state-machine model

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents; Plugin paths stay portable; Merging stays gated (Paths include scripts/**; `locate` only prints a path and opens no PR)
- **Unverified assumptions**: `git archive <origin.commit> scripts` yields the pre-port `locate.sh` together with its sibling `code-repo.py` of that era, and the archived `locate.sh` finds that sibling by its own location; the archived `code-repo.py` and the live one both print the same main-checkout path for a scratch repo
- **LOC estimate**: 30 (`scripts/locate.py` about 25: env, config JSON, default and legacy resolution, one `script_cmd("code-repo")` call; the `run.sh` call line 1; tests, the model JSON, and prompt call lines excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-269
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; `design/M7.md` Behavior rules "port of `<name>`" and Contracts "Ported script"; `plans/M7.md` row V; owner answer Q1 (design, "Script names in other scripts' output")

## Context

`scripts/locate.sh` prints the factory state dir (`$CODE_FACTORY_DIR`, then `stateDir` in `<repo>/.claude/code-factory.json`, then `<repo>/.claude/code-factory`, with a legacy sibling dir as fallback). Every command opens with it, and M7 ports each script to Python behind a state-machine model that passes on the old `.sh` and the new `.py`. It is a bare-form allow rule (no ` *`) and has one shell caller, `scripts/run.sh`.

## Scope

Follow the plan's port recipe in this order, as the design's "One PR" rule requires. Pointers are to where to look; behavior is whatever `scripts/locate.sh` does at this ticket's base.

1. **Model (passes on the live `.sh` first).** `tests/acceptance/models/locate.json` and `tests/acceptance/test_locate_model.py` (a `ModelCase` subclass, `MODEL = "locate"`), using the format and builders of the checker ENG-264 adds. `origin` is `scripts/locate.sh` at this ticket's base tip (a commit on `main` whose tree holds the file); `kind` is `stateful`. The model is total (every state x input pair covered once or marked impossible) and records the `.sh` as it is, quirks included. The resolution order and its inputs to cover, found in `locate.sh`:
   - `CODE_FACTORY_DIR` set and non-empty wins over everything; set but empty counts as unset;
   - `.claude/code-factory.json` present: `stateDir` relative (joined under the code repo root), absolute (used as is), empty string or missing key (falls through to the default rules); a file that is not valid JSON, a JSON value that is not an object, and a non-string `stateDir` (observe the base's exit code and output and record them, even where they look wrong);
   - no env and no config: `<repo>/.claude/code-factory`, or the legacy sibling `<repo-parent>/<repo-name>-factory` only when the default has no `.git` and the legacy one has;
   - run from the code repo, from inside the state dir, and from a directory outside any git repo (observe and record the base's result).
   Exits in `exits` are those `locate.sh` produces as observed, each used by a transition. A behavior that looks like a bug goes to BACKLOG.md as a follow-up in the PR report; the port keeps it.
2. **Port.** `scripts/locate.py` (a new file; `#!/usr/bin/env python3`, stdlib only), module docstring is the `locate.sh` header comment with `locate.sh` changed to `locate.py`. It calls `code-repo` as a subprocess through `plugin.script_cmd("code-repo")` (importing `plugin` from the script's own directory, `sys.path` set to it), never by import. Stdout, stderr lines, and exit codes match the model; any message that names the script uses the `.py` name.
3. **Switch callers.**
   - Prompt call lines in `commands/` and any other prompt directory: every `bash "${CLAUDE_PLUGIN_ROOT}/scripts/locate.sh"` call becomes `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/locate.py"`. Sites found at the base (examples; the rule is every prompt site): `commands/drive.md`, `commands/file.md`, `commands/init.md` (call line plus the two prose mentions of `locate.sh`), `commands/manage.md` (call line plus the Call shape bullet that shows `FACTORY_DIR=$(bash ... locate.sh)` as the banned form, which keeps its meaning with the new name), `commands/upgrade.md`. The `commands/upgrade.md` allow-rule check list lines that name `locate.sh` change to the `.py` form.
   - The shell caller `scripts/run.sh`: its `locate.sh` call line becomes `python3 "$(dirname "$0")/locate.py"` (its existing path expression), with `set -e` semantics unchanged.
   - Tests that run or name the script: `tests/acceptance/test_locate.py` (switches to the new `scripts/locate.py`, which this ticket adds), and every other test that runs `scripts/locate.sh` by path or names it in text (examples: `test_checkout.py`, `test_code_repo.py` (runs `locate` from outside a repo), `test_fixture.py`, `test_task_clones_migration.py`, `test_python_allow_rules_migration.py` (its `COPIED` tuple copies `locate.sh` and `code-repo.sh` from the real `scripts/` dir and fails with FileNotFoundError once either is deleted: it copies the new `locate.py` plus whichever `code-repo` form exists at the dependency tip, and the docstring that lists the copied files is updated), and the lines of `test_allow_coverage.py` that parse a prompt call of `locate.sh` or index the rule table by `locate.sh`, which take the key and call form that exist once `locate.py` does). Layouts-test lines that name the script change likewise. Assertions keep their expected values.
   - Not edited here: `hooks/register.ts` and Python callers (already resolved through ENG-265's `scriptCmd`/`script_cmd`), the allow program and its table (ENG-267), and the frozen migrations.
   - Output lines of other scripts that name `locate.sh`: the search found none; the implementer re-greps the whole repo outside the frozen migrations for `locate.sh` and, if a message or parser names it, changes the message to the new `locate.py` name and makes each parser accept both forms (owner answer Q1).
4. **Delete** `scripts/locate.sh`.

Docs and comments made untrue: searched the whole repo outside the frozen migrations (docs, the readme, prompts, docstrings, hook and bot code) for `locate.sh`; the only matches are the prompt sites, `run.sh`, and tests listed above. No doc has one.

**Out of scope:** any behavior change to `locate` (a quirk the model exposes is recorded, not fixed); the allow table; `code-repo` and `run` ports; the frozen migrations; the `register.ts` hook.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `tests/acceptance/models/locate.json` loads, is total, and every generated `sh` transition test passes against the live `scripts/locate.sh` before the `.py` is added, and both the `sh` impl (run from `origin.commit`) and the `py` impl pass after the `.sh` is deleted (`test_locate_model.py`)
- [ ] The model's `origin.commit` is this PR's base tip and its tree holds `scripts/locate.sh`; the model has a transition for each resolution outcome in Scope item 1 (env wins over config; env set but empty is ignored; relative, absolute, empty, and missing `stateDir`; invalid JSON; default dir; legacy dir used only when the default has no `.git`; run from inside the state dir; outside a git repo) and each `exits` code is used (a test fails when a documented outcome has no transition)
- [ ] `locate.py` with `CODE_FACTORY_DIR` set to a path prints that path even when a config file and a default dir exist, and ignores an empty `CODE_FACTORY_DIR`: a test fails if config is consulted before the environment, or if an empty value is taken as a path
- [ ] `locate.py` run from inside the state dir (a separate clone with `code-factory.repo` recorded) prints the same path as when run from the code repo, which holds only if the code repo is resolved through `code-repo` and not through `git rev-parse` of the cwd (`LocateInsideStateTest`)
- [ ] When `plugin.script_cmd("code-repo")` finds only a `code-repo.py` in the scripts dir, `locate.py` runs it; a failing `code-repo` call is not turned into success (a test with a stub `code-repo` that exits non-zero checks the exit and the absence of a printed path)
- [ ] `scripts/locate.sh` no longer exists, and `script_cmd("locate")` returns the `.py` form; `scripts/run.sh` run in a repo whose `REPO.md` sets `shellSetup` still evaluates it (the existing tests of `run.sh` pass unchanged in their assertions)
- [ ] The docstring of `locate.py` is the old header with each `locate.sh` changed to `locate.py`, and no prompt or doc under `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, or `templates/` names `locate.sh`
- [ ] Every prompt call of `locate` is a `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/locate.py"` call that `test_allow_coverage.py` matches to a rule (bare form, no arguments), and `test_load_budget.py` passes
- [ ] Every existing test that ran `scripts/locate.sh` runs `scripts/locate.py` with its assertions unchanged, and the implementer lists each test file edited, including `test_code_repo.py` and `test_python_allow_rules_migration.py` (respec 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: `locate.py` was not marked new, and two tests that break on deleting `locate.sh` (`test_python_allow_rules_migration.py`, `test_code_repo.py`) were unnamed.
- Changed: Scope items 2 and 3 and criterion 56 (tagged respec 1).
- Standing: no branch exists; nothing to keep.

## Rework 1 - 2026-12-22 (review, text)
Source: reports/ENG-286-review-6.md; passed tips: none; bounced tip: ecb0600954c6414b5e9dc4573e6bde67f2ad6e84

### Required fixes
- [x] scripts/locate.py:16 - (text) Replace the two comment lines above `READ_STATE_DIR` with exactly:
  # Run as a child so a config that is not a JSON object ends the script with the interpreter's own
  # traceback from "<string>" and exit 1, as it always has; reading it in-process would change the traceback.

## Rework 2 - 2026-12-22 (babysit)
Source: reports/pr-388-babysitter-1.md; passed tips: review, acceptance-test, suite, tech-lead at bb87e866bc5a954bfb161e5e10ba66b6f1ca9b02; bounced head: 57bbad74ef67badeba875b475f85739b55b3eead (PR #388, CI run 51243064943, acceptance (4))

### Findings
- tests/acceptance/test_stale_body_port.py:17 - `test_script_cmd_resolves_stale_body_to_the_python_script` raises `FileNotFoundError: stale-body` from `plugin.py:49 script_cmd`, with `plugin` loaded from a `/tmp/cf-acceptance-*/plugin` scratch copy. The test does `sys.path.insert` then `import plugin`; a `plugin` module an earlier module in the same process left in `sys.modules` wins. Suspected leakers in shard 4: `test_agent_phase.py` (scratch plugin copy) or `test_drive_end.py` (pops `plugin`, loads a copy, never restores it). Deterministic: `python3 scripts/ci-shard.py 3 6` modules in one process at the PR head give errors=1. This PR's new `test_locate.py`/`test_locate_model.py` reshuffle shard membership and put the test beside the leaker; on `main` they are in different shards.

### Required fixes
- [x] Find the module that leaves a scratch-copy `plugin` in `sys.modules` and make it restore the previous entry (or the absence of one) in its cleanup, and make `test_stale_body_port.py` load the repo's own `scripts/plugin.py` whatever `sys.modules` holds, so the shard 4 module set (`python3 scripts/ci-shard.py 3 6`, run in one process) passes at the new tip, and the full suite passes with `python3 scripts/test-parallel.py`.
