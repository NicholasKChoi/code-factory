# ENG-302: Port fold-knowledge.sh to fold-knowledge.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: No owner answer is lost (Paths bot/**; the grep of `bot/` for a reader of the script or its messages is repeated in Scope, and no bot code is expected to change); Rules agree across agents (Paths include commands/**; the call line in `commands/manage.md` and the entry in `commands/upgrade.md` change together); Merging stays gated (Paths include scripts/**; the port opens no PR); Plugin paths stay portable (the prompt call line keeps `${CLAUDE_PLUGIN_ROOT}`); State upgrades are never skipped (adjacent, not matched by Paths: the script moves files in an old state dir to the repo layer, but it changes no state format, layout, or REPO.md field, so no migration or stateVersion bump)
- **Unverified assumptions**: bash `${1:?...}` on a missing argument exits 1 and prints the message to stderr, with a `fold-knowledge.sh: line N:` prefix before it (the model's stderr pattern must match what both impls print; the `sh` impl is run for real by the model, so this is exercised, not faked)
- **LOC estimate**: 95 (`scripts/fold-knowledge.py`: the existing Python heredoc, about 80 lines, becomes the module body; about 15 new lines for the argument and `projects/` checks and the exit mapping; models, tests, docstring, and prompt edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268
- **On merge**: none
- **Source**: `design/M7.md` Behavior rules "port of `<name>`" and "port, the script already writes most logic in a Python heredoc", Contracts "Script names in other scripts' output", criteria M7.1, M7.2, M7.6; `plans/M7.md` row AL and the port recipe

## Context

`scripts/fold-knowledge.sh` folds per-project `INVARIANTS.md`, `spec-checklist.md`, `LESSONS.md`, and `CONTEXT.md` into the repo layer of an old state dir (appending under `<!-- from project <slug> -->` markers, splitting CONTEXT sections between the root `CONTEXT.md` and `PROJECT.md`), deleting each source file. It is a 12-line bash wrapper (argument check, `projects/` check) around a Python heredoc, called only by `commands/manage.md` Load state "Files". A defect here silently loses or misplaces a project's knowledge files in a user's state dir, so the port keeps every quirk and is pinned by a model first.

## Scope

Follow the milestone design's port recipe in its order: model and model test first (passing on the live `.sh`), then the `.py`, then every caller, then delete the `.sh`. Names are the design's: `ModelCase`, `load_model`, `tests/acceptance/models/<name>.json`.

1. **Model** (both files new). `tests/acceptance/models/fold-knowledge.json` (`kind` `one-shot`, `origin.path` `scripts/fold-knowledge.sh`, `origin.commit` the PR's base tip) and `tests/acceptance/test_fold_knowledge_model.py`, a `ModelCase` subclass. No `tests/acceptance/test_fold_knowledge.py` exists at the base, so the model is the script's only test, and it must be thorough. It records the `.sh` behavior as it is. Cases it must cover (state and input ids are the implementer's; the file contents the states build are the implementer's):
   - no argument, and separately an empty-string argument (bash `${1:?...}` rejects both): each exits 1, stderr names the usage with `{script}` (respec 1);
   - the directory has no `projects/`: exit 1, stderr `no projects/ under <dir>`, nothing written;
   - `projects/` present and no project holds any knowledge file (`INVARIANTS.md`, `spec-checklist.md`, `LESSONS.md`, `CONTEXT.md`): prints `nothing to fold` and exits 0 (respec 1);
   - `INVARIANTS.md`, `spec-checklist.md`, or `LESSONS.md` in a project, with no root file of that name: the root file is created with the title heading and the `<!-- from project <slug> -->` marker; with a root file already there: the body (without its leading H1) is appended under the marker; the project file is removed in both cases, and `changed:` lines name the root file and the removed source (paths relative to the state dir, each once, in order);
   - a knowledge file whose body is only headings, comments, or table rules, or that is zero bytes: it is removed and nothing is appended (the `empty` rule), and the removed file is still listed in `changed:` with the `by hand:` block following, so such a run does not print `nothing to fold` (respec 1);
   - `CONTEXT.md`: the Component model, Key surfaces, and Design docs sections (case-insensitive heading match) go to the root `CONTEXT.md` (created or appended), every other section is appended to the project's `PROJECT.md` under `<!-- from CONTEXT.md -->` (the file is created when absent), a section with no content beyond headings is dropped, and the project `CONTEXT.md` is removed;
   - two projects: processed in sorted slug order, each under its own marker; a non-directory entry under `projects/` is skipped;
   - a second run after a fold prints `nothing to fold` and exits 0 (idempotent);
   - on a run that changed something, stdout ends with the `by hand:` follow-up block, which the model matches as a pattern per line.
   - `exits` is every code the header and the script give: 0 and 1.
2. **Port** (new file). `scripts/fold-knowledge.py`: `#!/usr/bin/env python3`, stdlib only, the module docstring is the old header with `fold-knowledge.sh` changed to `fold-knowledge.py` (usage line included). The heredoc body becomes the module body as is (the `-I` flag of the old `python3 -I -` does not carry over; the script imports only `os`, `re`, `sys`, and no module in `scripts/` shares those names, which the implementer re-checks at the base). The shell around it becomes Python with the exit codes kept: a missing or empty-string argument (treated the same, as bash `${1:?...}` does) exits 1 with the usage text naming `fold-knowledge.py` on stderr; a missing `projects/` exits 1 with `no projects/ under <dir>` on stderr. Every output line and every file write stays as the model records, including the unlink of a source file whose body is empty.
3. **Callers.**
   - Prompt call line: `commands/manage.md` Load state "Files" changes to call the new `scripts/fold-knowledge.py` (new file, item 2) as `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/fold-knowledge.py" "$FACTORY_DIR"`; the `fold-knowledge.sh` entry in `commands/upgrade.md`'s allow-rule check list becomes `fold-knowledge.py`. Rule: every statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, and `README.md` that names the script changes (the search found only these two files).
   - Shell callers: none (the search of `scripts/` found none). Python and hook callers: none.
   - Other mentions of the old name: the `allow` table and `scripts/allow.py` (its `BASE` table) need no edit (ENG-267 emits the `.py` rule always). A message in another script that names `fold-knowledge.sh`: the search found none; the implementer repeats the grep over `scripts/`, `bot/`, `hooks/`, and `tests/` before the change and, per the owner's answer, changes any such message to the `.py` name and makes every parser of it accept both forms.
   - Tests, as a rule: every test that names `fold-knowledge.sh` as a file or as a call changes to the `.py` form. Found: `tests/acceptance/test_allow_coverage.py` (the synthetic call line `bash ${CLAUDE_PLUGIN_ROOT}/scripts/fold-knowledge.sh` in `test_base_rules_cover_the_prompt_scripts_and_push_and_rebase_need_with_prs`). Unlike a pure lint input, that line is checked against the rules the real `allow` prints, which emits no `.sh` rule once the file is gone, so it becomes the `python3 ... fold-knowledge.py` form and the test keeps its other assertions. A sibling port may already have edited neighbouring lines of that test: rebase, do not restructure.
4. **Delete** `scripts/fold-knowledge.sh`.

**Out of scope:** `migrations/*.sh` and `migrations/*.md` (frozen; the search found no mention); the `allow` table; changing what the script folds or fixing any quirk it has (a quirk the model exposes goes to BACKLOG.md as a `[follow-up ENG-302]` item in the report).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The model passes for the `sh` impl on the live `.sh` before the `.py` is added, and for both impls after; it covers each case in Scope item 1 and loads without `ModelError`. `origin.commit` is the PR's base tip.
- [ ] A project `INVARIANTS.md`, `spec-checklist.md`, or `LESSONS.md` is appended under the `<!-- from project <slug> -->` marker when the root file exists, creates the root file with its title when it does not, and is deleted either way; a test fails if the source is left behind or the marker is missing.
- [ ] `CONTEXT.md` sections are routed by heading: Component model, Key surfaces, and Design docs reach the root `CONTEXT.md`, and any other section reaches the project's `PROJECT.md`, not the root; a test fails if the match is case-sensitive or a section goes to the wrong file.
- [ ] A knowledge file with only headings, comments, or table rules is deleted and appends nothing; a second run after any fold prints `nothing to fold` and exits 0 with no file changed; a test fails if an empty file is appended or kept, or the rerun appends again.
- [ ] A missing argument, an empty-string argument (respec 1), and a directory with no `projects/` each exit 1 with a stderr message (usage naming `fold-knowledge.py`; `no projects/ under <dir>`) and write nothing.
- [ ] A test asserts `scripts/fold-knowledge.sh` does not exist while `scripts/fold-knowledge.py` does; the missing-model check of ENG-264 passes with the `.sh` gone.
- [ ] `scripts/fold-knowledge.py` starts with `#!/usr/bin/env python3`; its docstring names `fold-knowledge.py` and no `.sh`; a test run of `python3 scripts/fold-knowledge.py` succeeds without the exec bit.
- [ ] No statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, or `README.md` names `fold-knowledge.sh`, and the prompt call line uses the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/fold-knowledge.py"` form. (review-checked text)
- [ ] The coverage test over the real prompts (`test_allow_coverage.py`) stays green with the `.py` call line and no `.sh` rule for the script, and `test_load_budget.py` passes.
- [ ] Every other pre-existing test keeps its assertions; the edits are the file-name and call-line changes in Scope item 3. `commands.lint` passes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: the "nothing to fold" model case wrongly covered empty knowledge files (the code unlinks and lists them); the empty-string argument was unnamed; Scope named a nonexistent `scripts/allow.sh`.
- Changed: the nothing-to-fold and empty cases, an empty-argument case and criterion plus the port rule, and `allow.sh` became `allow.py`.
- No branch work exists yet.
