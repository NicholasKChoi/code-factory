# ENG-285: Port babysit-start.sh to babysit-start.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (Paths include commands/**: the upgrade.md denied-call list names the script); Merging stays gated (Paths include scripts/**; the script only reads state and opens no PR); Plugin paths stay portable (the upgrade.md line is edited; it keeps `${CLAUDE_PLUGIN_ROOT}` form); State upgrades are never skipped (the search covers `templates/` but the script changes no REPO.md field, state file format, or state dir layout, so no migration); No owner answer is lost (the search covers `bot/`, which is not edited)
- **Unverified assumptions**: none
- **LOC estimate**: 150 (`scripts/babysit-start.py`: argument parsing, REPO.md `babysit` read, skip rules, graph call and parse, checkpoint head check, about 150; model, tests, and caller text edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-273
- **On merge**: none
- **Source**: `design/M7.md` "Ported script", "State machine model", Behavior rules "port of `<name>`" and "port, a caller is a not-yet-ported .sh"; `plans/M7.md` row U and Q1 (owner answer: messages that name a script change to the `.py` name, parsers accept both)

## Context

M7 ports every `scripts/*.sh` to Python behind a total state-machine model checked on the old `.sh` and the new `.py`. `scripts/babysit-start.sh` decides whether a Rebases run starts or restarts babysitting (read-only; arguments, REPO.md `babysit`, `graph list branch pr`, `checkpoint.json` `openPRs.<PR>.headSha`), and its only caller is `scripts/rebases.py`. It is not a `criticalPaths` entry, is about 150 lines, and has no shell caller, so Risk is `standard`.

## Scope

Follow the design's port recipe in one PR, in this order; every name below is the design's, and ENG-264 (checker, `ModelCase`, `Scratch.run` dispatch, `old_scripts`), ENG-265 (`script_cmd`), ENG-267 (both allow rule forms), ENG-268 and ENG-273 (`graph.py`) are in their end state.

1. **Model**: add `tests/acceptance/models/babysit-start.json` (`script` `babysit-start`; `origin.path` `scripts/babysit-start.sh`; `origin.commit` the PR base tip at implementation time; `kind` `one-shot`; `exits` the header's `0, 1, 2, 3`) and `tests/acceptance/test_babysit_start_model.py` (one `ModelCase` subclass, `MODEL = "babysit-start"`). State and input ids and the split of the argument space are the implementer's, subject to the coverage rule: every header branch has a transition, with the `to` predicate reading the world after the call (the call writes nothing, so a predicate also asserts REPO.md, `TASK-GRAPH.md`, and `checkpoint.json` are unchanged). Branches: each caller (`update-push`, `fixed`, `direct`) with `babysit` true, a `start` line for the first entry; `babysit` false skipping `update-push` and `direct` but not `fixed`; `--in-flight` skipping `direct`; head mismatch (exit 3, one line per stale or absent entry); each exit-1 read failure (no project dir, no `REPO.md`, `babysit` value other than true/false or absent, unreadable graph or checkpoint, a branch with no graph row or more than one, a non-numeric PR cell, a non-object `openPRs` or entry, a non-string `headSha`); each exit-2 usage error (unknown caller, no entry, malformed entry, bad branch name or sha, repeated branch, `--in-flight` after an entry, without a value, with a non-PR value, or with a caller other than `direct`); and the ordering rules (a usage error before any file is read; skip rules before the graph or checkpoint is read). Reuse the world-building of `tests/acceptance/test_babysit_start.py` (stack rows through `Scratch.add_row`, checkpoint, `REPO.md` `babysit` line); share helpers without importing that test module so `unittest discover` does not run its tests twice. Model patterns name the script with `{script}`, never `babysit-start.sh` or `bash`. Run the model on the live `.sh` before adding the `.py`.
2. **Port**: add `scripts/babysit-start.py` (`#!/usr/bin/env python3`, stdlib only). Its module docstring is the `.sh` header with each `babysit-start.sh` changed to `babysit-start.py` and `graph.sh` to `graph.py`. Arguments, stdout lines, exit codes, check order, and which files are read stay as the header states. The old script's Python heredoc (graph rows and checkpoint check) becomes the module body; the shell around it (argument checks, branch-name check with `git check-ref-format --branch`, `babysit` read from REPO.md, skip rules) becomes Python with every exit code kept. The graph call runs `graph` as a subprocess through `plugin.script_cmd("graph", ...)` with stderr merged into the captured output, as `2>&1` does today; the exit-1 message text that names the callee names `graph.py` (owner answer Q1). Usage and error prefixes name `babysit-start.py`. Quirks of the `.sh` are kept; any the model exposes as a bug goes to BACKLOG.md as a `[follow-up]` item and the port keeps it.
3. **Callers and mentions** (search done over `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, `README.md`, `scripts/`, `tests/`, `bot/`, `hooks/`, `.github/`, CLAUDE.md; migrations are frozen):
   - `scripts/rebases.py`: the babysitting step asks the resolver for the base name `babysit-start` (after ENG-265 that is a `script_cmd`/`script` call; if it still passes a `.sh` file name, change it to the base name), so no `babysit-start.sh` literal remains in a call. The module docstring's two mentions (the opening paragraph and the "Babysitting step" paragraph) change to `babysit-start.py`. The `issue:` line and the `needs-you:` line it writes on a failed start name `babysit-start.py exit <n>: ...` (owner answer Q1). The search found no reader of the old `babysit-start.sh exit` text in `scripts/`, `bot/`, or `tests/`; a reader the implementer finds on re-search accepts both forms.
   - `commands/upgrade.md`: the denied-call list line for `babysit-start.sh` names `babysit-start.py`.
   - `tests/acceptance/test_babysit_start.py`: the script path in `start()` becomes `scripts/babysit-start.py`; its assertions are kept. Any test of `rebases.py` that stubs or copies the script or asserts the failure text follows the rule: a test of the changed text gets the new expected value, any other test keeps its assertion.
   - `scripts/rebase.sh` mentions only the action word `babysit-start`, not the file; unchanged. There is no shell caller to edit.
4. **Delete** `scripts/babysit-start.sh`. The `allow` table is not edited (ENG-267's table already emits the `.py` rule, and the `.sh` rule only while the file exists); `tests/acceptance/test_allow_coverage.py` must keep passing. Layouts-test lines that name this script, if any, change to the `.py`. When this PR rebases onto others that touched `fixture.py`, `allow.py`, `test_allow*.py`, `commands/manage.md`, `docs/guide.md`, or the `commands/upgrade.md` allow-check list, those conflicts are mechanical and the rebase agent resolves them.

**Out of scope:** `migrations/*.sh` and `migrations/*.md`, the `allow` table, `drive-loop` check lists (nothing in drive-loop calls this script), the `rebase.sh` action word, any behavior change to the script.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `load_model` accepts `tests/acceptance/models/babysit-start.json` (totality, reachability, every exit in `exits` used), and every transition passes on the `sh` impl (`old_scripts` at `origin.commit`) and on the `py` impl
- [ ] A model test case per branch listed in Scope item 1 (each caller's start line; `babysit` false skipping `update-push` and `direct` but not `fixed`; `--in-flight` skip; head mismatch with one line per stale or absent entry; each exit-1 read failure; each exit-2 usage error) fails if the `.py` returns a different exit code, prints different stdout, or leaves a non-empty stderr where the model says none
- [ ] Ordering holds on the `.py`: a usage error with a missing project dir exits 2 (not 1), and a skip with an unreadable `TASK-GRAPH.md` and an unreadable `checkpoint.json` still exits 0 with the skip line; a test fails if the graph or checkpoint is read before the skip rules
- [ ] The `.py` fails closed on the head check: an entry whose recorded head is absent or differs prints its `head-mismatch` line and the call exits 3 with no `start` line, including when only a higher entry is stale (a test fails if only the first entry is checked)
- [ ] The call writes nothing: after every model transition `REPO.md`, `TASK-GRAPH.md`, and `checkpoint.json` are byte-identical to before
- [ ] The `.py` reaches `graph` through the resolver: a test that runs `babysit-start.py` from a scratch plugin dir holding only `graph.py` (no `graph.sh`) gets the same result as with the real plugin, and a failing graph call exits 1 with a stderr line that names `graph.py`
- [ ] Usage and error messages from `babysit-start.py` name `babysit-start.py`, and `rebases.py`'s failure `issue:` and `needs-you:` lines name `babysit-start.py` with the exit code and the script's output; a `rebases` test with a babysit-start that exits non-zero (stub or real) asserts the line
- [ ] `tests/acceptance/test_babysit_start.py` runs the `.py` with every pre-existing assertion kept, and `scripts/babysit-start.sh` no longer exists (a `script_cmd("babysit-start")` call returns the `.py`, and the `rebases.py` babysitting step still returns `babysit <pr>` for a `start #<pr>` line)
- [ ] No doc or comment under `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, or `README.md` names `babysit-start.sh`; the `babysit-start.py` module docstring is the old header with names changed to `.py` and states the same arguments, stdout lines, and exit codes
- [ ] `commands.lint` (including the allow-coverage and load-budget tests) and `python3 -m unittest discover -s tests/acceptance` pass
- [ ] No INVARIANTS.md regressions

## Open questions

none
