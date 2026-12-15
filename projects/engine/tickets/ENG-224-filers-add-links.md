# ENG-224: Filers put links on research, handoff, and repro items

- **Type**: Feature
- **Component**: agents
- **Milestone**: M5
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (one new rule stated across the template, three agent or command files, and a pipeline); State upgrades are never skipped (`templates/QUESTIONS.md` changes; no migration, see Scope); Merging stays gated (prompt files under `agents/**`, `commands/manage.md`, and `pipelines/**` change, and no step opens or merges a PR); Plugin paths stay portable (every call is `${CLAUDE_PLUGIN_ROOT}/scripts/link.py`)
- **Unverified assumptions**: the research and debugger agents' headless sessions can run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/link.py"` (the allow rule ENG-222 adds) and its `git fetch` and `gh` calls reach the network; a session where they do not gets exit 3 and the item carries no link, which the prose accepts
- **LOC estimate**: 80 (prose lines across `templates/QUESTIONS.md`, `agents/research.md`, `agents/debugger.md`, `commands/manage.md`, `pipelines/debug.md`, `docs/guide.md`; no business logic)
- **Depends on**: ENG-222, ENG-223
- **On merge**: none
- **Source**: M5 criterion M5.2; `design/M5.md` section `links=` board field (caller table) and Defaults; plan `plans/M5.md` outline C and Design question 3

## Context

Board items reach the owner on a phone, where a PR, preview, code line, or state file is a tap away only when the item carries a URL, and no filer builds one today (`agents/research.md` hand-builds blob permalinks into the body and forbids linking a state-dir file). Once ENG-222's `link.py` builds the URLs and ENG-223's `links=` field holds them without the renderer cutting them, the filers (research agent, manager handoffs, debugger) must call the script and fill the field.

## Scope

Prose only; no script, bot, or migration change. State each rule once, in `templates/QUESTIONS.md`, and have the other files say how to call and point at it (invariant "Rules agree across agents"). End state of the dependencies: `link.py code|state|pr|preview` with exit 0 (one URL on stdout), 3 (nothing on stdout, reason on stderr), 2 (usage error), and the board's `links=` field (up to 5 distinct `https://` URLs, deduped; `add` and `set` fail with a non-zero exit and a stderr message on any other form).

- `templates/QUESTIONS.md`, rule list: add one **Links** rule, the only statement of these points: which links an item may carry (the PR, the preview, the code lines that decide the question, the ticket, design, or prior report it concerns), that they go in the `links:` field and not into the body (the body names the thing in words and never repeats a URL), at most 5, every one `https://`, and a link is a pointer only. The same rule states what a filer does on each `link.py` exit: 0 uses the URL; 3 leaves the link out (the body or `research:` path names it plain when the owner needs the name); 2 is a bug in the call, leave the link out and name it in the report (or the manager's `issue:` line). Calls are made as the plugin script calls rule requires: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/link.py" <subcommand> "$FACTORY_DIR" <arg>` alone in its own Bash call. For `state`, the rule states that the path argument is absolute (`$PROJECT_DIR/reports/<file>.md`, `$PROJECT_DIR/tickets/<id>.md`) or relative to `$FACTORY_DIR` (`projects/<slug>/...`), never the `PROJECT_DIR`-relative form (`reports/<file>.md`) that `research=` uses, which resolves against `FACTORY_DIR`, is absent, and exits 3 silently. The three filer files say the same in their `state` call lines by pointing at this sentence.
- `templates/QUESTIONS.md`, rule "Answerable as is": its sentence that Discord cuts a message near 1900 characters becomes untrue after ENG-223 (the renderer drops whole body lines from the end and keeps links, options, and footer); rewrite it to match, and keep the rule that the owner never has to open a link or file to answer. The item-shape `links:` line is ENG-223's; leave it. No migration: filers read the plugin's template, not each board's copy of the rule list.
- `agents/research.md`, section "Board item" (the paragraph on citing a line of the code repo): replace the hand-built permalink recipe, the "state-dir file" exclusion, and the "one or two lines" limit with calls to the link script: `pr` for the PR the question concerns, `preview` for that PR when it has one, `code` for the lines that decide the question (the script confirms the line exists at the base tip; the agent still links only lines it read there), `state` for the ticket, design, or prior report it concerns (the path argument absolute or `$FACTORY_DIR`-relative, per the Links rule, not the `PROJECT_DIR`-relative form); the drafted item carries them in its `links:` line, in the template's item shape, and no link for the agent's own report (it is unpushed when the agent writes it). At depth `frame` the agent gathers nothing, so it makes no `code` or `preview` call and links only what the source names (`pr`, `state`). The report's Sources and Work-step citations keep plain `path:line`. Reference the template's Links rule for the limits and exits; do not restate them.
- `commands/manage.md`, Question board, **Filing**: when filing a drafted item, add the research report's URL: call `link.py state "$FACTORY_DIR" <the report path>` once, with the report path made absolute (`$PROJECT_DIR/reports/<file>.md`, not the `PROJECT_DIR`-relative `research=` form); on exit 0, merge the URL into the item's drafted `links=` (deduped, the drafted ones first, the report last, dropped when the item is already at the Links rule's limit; Filing points at the rule and does not name the number); on exit 3 file without it (the common case, since the report is not pushed until the state commit; the item stays answerable without it, and the research agent's PR, ticket, design, and code links stand). Pass the result to `$B add` as `links=`. When an `add` fails and carried `links=`, file it once more without `links=` and log an `issue:` line, so a bad link never loses the question. Update the example `$B add` call in the same section only if it must show `links=` to stay a complete example.
- `commands/manage.md`, Mode `drive`, **Handoffs**: a handoff item carries `links=` with the PR it names (`link.py pr`) and the ticket or report the item asks the owner about (`link.py state`), each only when that exists; a pure command handoff (an upgrade, a `systemctl` or `normal-shell:` command, a retro) carries none. Keep one statement of this rule in the paragraph; ENG-228 also edits this paragraph (the design handoff), and both files are `hubFiles`, so no ordering is added and the rebase resolves the overlap.
- `agents/debugger.md`, section "Owner steps": the repro item carries `links=` with the preview URL of the `debug/<id>` branch taken from the URL token of the RCA template's `Debug branch` field, which holds `debug/<id>` and the URL together (no script call; included only when that token starts with `https://`), and the RCA, built with `link.py state "$FACTORY_DIR" <the RCA's absolute path>` (exit 3 is expected while the RCA is uncommitted, and the link is then left out). The drafted item names them in its `links:` line; the "Report back" WAITING bullet already says the question is filed as drafted.
- `pipelines/debug.md`, step 2 **WAITING**: the filing call (`$B add ... kind=repro blocks=<id>`) passes the drafted item's `links=`, and the same one-retry-without-`links=` rule as Filing applies by reference, not restated.
- `docs/guide.md` (a hubFile; ENG-222 left the guide's edit to this ticket, and the guide needs one): sites found that become untrue or incomplete: the research row of the agent table (it lists what a drafted item carries: add the links), the `DBG` row of the component table (its called scripts: add `link.py`), the paragraph on the scripts that serve every agent (it says the research agent calls `decided.sh`; add the link calls of the research agent, the debugger, and the manager), and the "Answering questions from Discord" paragraph on what an item carries (add that an item can carry up to 5 tappable links and that the report link is usually absent until the state is pushed). Each is a statement to correct or extend, not new prose sections.
- Searched and left unchanged: `commands/upgrade.md` (ENG-222 adds the `link.py` denial bullet), `README.md` (no board field list), auto-filers that file no item (`run-pass.py`, `next.sh`, `retro-gather.sh`), and the retro and discovery pipelines (their items are filed through the manager's Filing section, which this ticket updates). Search `agents/`, `commands/`, `pipelines/`, `references/`, `templates/`, and `docs/` again at implementation for any other statement that says a filer builds permalinks by hand or never links a state-dir file; fix each in the same change.
- Existing tests: no test pins the wording of these files or the template's rule list (searched the unit and acceptance tests); none changes. The lint's allow-coverage test reads every call of the link script in these prompt files against `allow.sh --print`.

**Out of scope:** `scripts/link.py`, `bot/board.py`, `render()`, the migration (ENG-222 and ENG-223); re-linking the research report after the state push (a later backlog item if wanted); the design handoff's command and Remote Control text (ENG-228); any change to how the debug pipeline orders commit and filing.

## Diagrams

```mermaid
flowchart LR
  R[research agent] -->|link.py pr, preview, code, state| L[links: line in drafted item]
  D[debugger] -->|preview URL as is; link.py state| L
  L --> M[manager Filing and Handoffs]
  M -->|link.py state for the report, merged within the limit| B[board.py add links=]
  B --> Q[QUESTIONS.md]
```

## Acceptance criteria

All criteria except the first are on prose no test can run, so review reads them against the files.

- [ ] The lint's allow-coverage test (`python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py`) passes with the new `link.py` calls in `agents/`, `commands/`, and `pipelines/`; a call in a form the allow rule does not match (an environment prefix, a different interpreter) fails it.
- [ ] `templates/QUESTIONS.md` has one Links rule that states what goes in `links:`, that the body never repeats a URL, the 5-link and `https://` limits, the absolute-or-`$FACTORY_DIR`-relative form of the `state` path argument, and the caller action on each `link.py` exit (0 use, 3 leave out, 2 a bug named in the report); no other file restates the limits or the exit actions, they point at the rule (the `state` path form is said in each filer file only as a pointer to it).
- [ ] `agents/research.md` tells the agent to build each link with `link.py` (`pr`, `preview`, `code`, `state`) into the drafted item's `links:` line, makes no link for its own report, drops the state-dir exclusion and the "one or two lines" limit, keeps `path:line` in the report's own citations, and at depth `frame` makes no `code` or `preview` call.
- [ ] `commands/manage.md` Filing: the research report is linked with `link.py state` when it succeeds, merged with the drafted links with the report last and dropped when the item is already at the Links rule's limit (Filing does not name the number), the report path passed absolute, omitted on exit 3; an `add` that fails with `links=` is retried once without it and logged as an `issue:`.
- [ ] `commands/manage.md` Handoffs: a handoff names the PR and the ticket or report it asks about in `links=`, and a pure command handoff carries none; the paragraph holds the rule once, without disturbing ENG-228's design-handoff sentence.
- [ ] `agents/debugger.md` and `pipelines/debug.md`: a repro item carries the RCA's preview URL (the URL token of `Debug branch`, only when `https://`) and the RCA via `link.py state` with its absolute path; the WAITING filing passes `links=`; an RCA link that exits 3 leaves the item otherwise complete.
- [ ] "Answerable as is" no longer says Discord cuts a message near 1900 characters, matches the renderer's whole-line cut and the never-cut links, and still says the owner never has to open a link or file to answer.
- [ ] Every `link.py` call in these files is in the form `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/link.py" <subcommand> ...`, alone in its own Bash call, with no absolute plugin path.
- [ ] `docs/guide.md` names the links in each of the four sites above and no section of `docs/`, `agents/`, `commands/`, `pipelines/`, or `templates/` still says a filer hand-builds a permalink or never links a state-dir file.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-13

- Underspecified: the `state` path form (the `PROJECT_DIR`-relative `research=` path would resolve against `FACTORY_DIR` and exit 3 silently), and Filing and criterion 4 restated the 5-link limit that criterion 2 keeps in the template alone.
- Changed: Scope and criteria 2, 4, 6 name an absolute or `FACTORY_DIR`-relative `state` path and drop the number 5 outside the template; the Debug branch URL token is named.
- No branch work exists to preserve.

## Rework 1 - 2026-12-15 (review, text)

Source: reports/ENG-224-review-6.md; bounced tip: 551784b154414418159c07c880856e6f0b5cf047

### Required fixes

- [x] templates/QUESTIONS.md:48 - (text) replace "which resolves against `FACTORY_DIR`, is absent there, and exits 3 silently." with "which resolves against `FACTORY_DIR`, is absent there, and exits 3 like any missing file, so the mistake looks like an ordinary leave-out."
- [x] docs/guide.md:341 - (text) replace "the research report's link is usually absent until the state is pushed." with "the research report's link is usually absent, because the manager files the item before the state is pushed and does not add the link later."
