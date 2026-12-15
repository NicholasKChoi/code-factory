# ENG-224 review 6

- Branch `eng-224-filers-add-links`, tip `551784b154414418159c07c880856e6f0b5cf047`, base `origin/main`. Full review (first review of this branch).
- Scratch: `worktrees/review-eng-224-filers-add-links`. Diff: 6 files, +46/-25, prose only.
- UI inspection: not run. `commands.preview` is empty and the diff changes no browser UI.

## Blocking findings

1. `templates/QUESTIONS.md:48` - contract (text) - The Links rule says the `PROJECT_DIR`-relative `state` path "exits 3 silently". `scripts/link.py` never exits 3 silently: every exit 3 prints one reason line on stderr (`link.py:19`, `link.py:301`). A filer told the failure is silent has no reason to read stderr, and the sentence is false as written. Direction: replace "which resolves against `FACTORY_DIR`, is absent there, and exits 3 silently." with "which resolves against `FACTORY_DIR`, is absent there, and exits 3 like any missing file, so the mistake looks like an ordinary leave-out." This keeps three facts: the path resolves against `FACTORY_DIR`, the file is absent there, and the call exits 3. Only "silently" is removed, because it is the defect.
2. `docs/guide.md:341` - contract (text) - "the research report's link is usually absent until the state is pushed" tells the owner the link shows up after a push. No step ever adds it later. Filing sets `links=` once at `$B add` (`commands/manage.md:711-716`), nothing in `agents/`, `commands/`, `pipelines/`, or `scripts/` sets `links=` on an item already filed, and the ticket puts re-linking out of scope. Direction: replace "the research report's link is usually absent until the state is pushed." with "the research report's link is usually absent, because the manager files the item before the state is pushed and does not add the link later." This keeps the facts that an item carries up to 5 tappable links, the list of link kinds before the semicolon (unchanged), that the report link is usually absent, and that this is tied to the state push.

## Acceptance criteria

1. Allow-coverage test: **pass**. `test_allow_coverage.py` ran 19 tests, all OK, inside `commands.lint`. It scans `commands`, `agents`, `pipelines`, and `references` (`PROMPT_DIRS`, line 9), and `test_flags_a_prefix_in_front_of_the_interpreter` and `test_prefix_in_front_of_an_allowed_script_is_a_problem` cover the wrong-form case. The allow rule is `Bash(python3 $scripts/link.py *)` (`scripts/allow.sh:85`).
2. One Links rule in the template: **pass, with finding 1**. `templates/QUESTIONS.md:41-52` states what goes in `links:`, that the body repeats no URL, the 5 and `https://` limits, the `state` path form, and the action on exits 0, 3, and 2. `research.md`, `manage.md` Filing and Handoffs, and `debug.md` point at the rule. The exit-3 notes in `debugger.md` and Filing, and the guide's "up to 5", are the ones the ticket's Scope prescribes.
3. `agents/research.md`: **pass**. Lines 61-74 cover `pr`, `preview`, `code`, and `state` into `links:`, no link for the agent's own report, the state-dir exclusion and the "one or two lines" limit both gone, `frame` making no `code` or `preview` call, and plain `path:line` kept in Sources and Work.
4. `manage.md` Filing: **pass**. Lines 711-716: `link.py state` with an absolute `$PROJECT_DIR/reports/<file>.md`, appended last and deduped, dropped at the Links rule's limit (no number named), left out on exit 3, and one retry without `links=` plus an `issue:` line when the `add` fails.
5. `manage.md` Handoffs: **pass**. Line 1402 states the rule once: `link.py pr` and `link.py state` when they exist, and no links on a pure command handoff. No design-handoff sentence is on the base yet (ENG-228 is not merged), so nothing of it is disturbed.
6. `debugger.md` and `debug.md`: **pass**. `debugger.md:68-72` uses the `Debug branch` URL token only when it starts with `https://` (it matches `templates/RCA.md:5`), and the RCA through `link.py state` with an absolute path, where exit 3 leaves it out. `debug.md:37` passes `links=` and points at the Filing retry.
7. "Answerable as is": **pass**. The 1900-character sentence is gone. "A long body loses whole lines from the end ..., while links, options, and the footer stay" matches `bot/discord_transport.py:52-58`: body lines are shed first, and links go only when header, links, and options alone exceed the cap. The rule still says the owner never has to open a link or file.
8. Call form: **pass**. The three full calls (`QUESTIONS.md:44`, `debugger.md:70`, `manage.md:712`) use `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/link.py" ...` with no absolute path. The short mentions (`link.py pr` in Handoffs and in `research.md`) name a subcommand and point at the rule that gives the form.
9. `docs/guide.md`: **pass, with finding 2**. All four sites are updated (lines 147, 163, 302, 341). A grep of `agents commands pipelines references templates docs` for `permalink`, `state-dir file`, `1900`, and `blob/<` finds no leftover statement.
10. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: **holds**. The limits and exit actions are stated in the template only, and the filers point at it. There is one tension to watch; see note 1.
- State upgrades are never skipped: **holds**. `templates/QUESTIONS.md` changes only its rule prose, not the item format, and filers read the plugin's template. No migration is needed, as the ticket says.
- Merging stays gated: **holds**. No `gh pr create`, `ready`, or `merge` step was added.
- Plugin paths stay portable: **holds**. Every call uses `${CLAUDE_PLUGIN_ROOT}`.
- Spec checklist: Contracts (`links=` matches the board field and CONTEXT.md Key surfaces), Scope, Naming, and the Engine-invariant items all hold.

## Tests and mutation record

- `mutation-items.sh` over `origin/main..HEAD` prints `at 551784b... e3b0c44298fc1c14` and no items, because no test file differs. The implementer quotes no hash, which matches "no items". I raise no stale-record finding, since there are no rows to check.
- No pre-existing test was edited. Type is Feature, so no Bug, Chore, or Docs rule applies.
- `manage.md` is 175141 bytes, under `MANAGE_LIMIT` 175146 (`tests/acceptance/test_load_budget.py:8`). I checked this with `wc -c` and did not run the test.

## Lint

`commands.lint` passed: bash -n, py_compile, shellcheck, `test_allow_coverage.py` (19 OK), and `migration-check.sh`.

## Bot reconciliation

No `reviewBot` block in REPO.md, so this section was skipped.

## Non-blocking notes

1. `agents/debugger.md:66` (untouched) says the repro body gives "each [step] with the URL to open". The new Links rule says the body "repeats no URL". The step URLs are deep paths, not the `links:` entries, so "repeats" can be read as not conflicting. A later edit could make that explicit, for example: "repeats no URL the `links:` line holds".
2. `link.py preview` can exit 0 with an `http://` URL (`link.py:15`). The rule says "On exit 0 use the URL line" and also "each `https://`". An agent that follows only the first makes `board.py add` fail, and the Filing retry then drops every link on the item. The ticket's Scope prescribes "0 uses the URL", so this is not filed as a finding. Possible follow-up: "on exit 0 use the URL line when it is `https://`".
3. `commands/manage.md:1405`: the budget trim changed "files a decline its first pass logged at the session's end" to "files one its first pass logged at the end". Without "session's", the sentence can be read as the pass's end. The text before it ("only at Final summary step 4") still fixes the meaning.
4. `agents/debugger.md:71`: "exit 3 is expected while the RCA is uncommitted". `link.py` also exits 3 for a committed but unpushed RCA (`check_unpushed_edit`). The sentence is true but narrower than the code.
5. `manage.md` Filing's "Add the report's link" applies to every filed item, but an item filed without research (`questionResearch: none`) or a repro item has no research report. A reader can infer the step is skipped there.

## Coverage

- Reviewed every file in the diff: `templates/QUESTIONS.md`, `agents/research.md`, `agents/debugger.md`, `commands/manage.md` (Filing, Handoffs), `pipelines/debug.md`, `docs/guide.md`.
- Checked them against `scripts/link.py`, `bot/board.py`, `bot/discord_transport.py` `render()`, `templates/RCA.md`, `scripts/allow.sh`, `tests/acceptance/test_allow_coverage.py`, and `test_load_budget.py`.
- REPO.md Review checklist: Every diff and Engine prompts applied. No REPO.md field or format changed, and every new step's inputs (`FACTORY_DIR`, `PROJECT_DIR`, report paths) reach the agent that runs it. Scripts, Bot, and Hook do not apply.
- No REVIEW.md exists. LSP is not used, since the diff is prose.

## Required fixes

- [ ] templates/QUESTIONS.md:48 - (text) replace "which resolves against `FACTORY_DIR`, is absent there, and exits 3 silently." with "which resolves against `FACTORY_DIR`, is absent there, and exits 3 like any missing file, so the mistake looks like an ordinary leave-out."
- [ ] docs/guide.md:341 - (text) replace "the research report's link is usually absent until the state is pushed." with "the research report's link is usually absent, because the manager files the item before the state is pushed and does not add the link later."

## Verdict
verdict: REQUEST_CHANGES
tip: 551784b154414418159c07c880856e6f0b5cf047
text-only: yes
