# ENG-301: Port decided.sh to decided.py with a state-machine model

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (the research agent's call line and the upgrade.md allow-rule list change together); Plugin paths stay portable (the call line keeps `${CLAUDE_PLUGIN_ROOT}`); State upgrades are never skipped (Paths include `templates/**`; only a comment in `templates/QUESTIONS.md` that names the script changes, no field or format, so no migration); Merging stays gated (Paths include scripts/**; the script only reads state files and runs no `gh` call, and the port keeps that); No owner answer is lost (Paths include `bot/**`; the script imports `bot/board.py` read-only and the port edits nothing there)
- **Unverified assumptions**: `git archive <commit> scripts` at the pinned commit yields the live `decided.sh` for the model's `sh` impl (ENG-264's `old_scripts`); `bot/board.py` and `scripts/mdtable.py` stay importable from the script by a path derived from the script's own location, as the shell heredoc does with `$(dirname "${BASH_SOURCE[0]}")`
- **LOC estimate**: 120 (`scripts/decided.py`: the 75-line heredoc becomes the module body as is, plus about 30 lines replacing the shell argument checks, the `PROJECT.md` check, and the `python3 -` launch; model JSON and tests excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; design `design/M7.md` Contracts (Ported script), "State machine model", Behavior rules (port of `<name>`, "the script already writes most logic in a Python heredoc"); `plans/M7.md` row AK and Design question Q1 (owner answer: a message in another script that names this script changes to the `.py` name in this port, and every parser of such a line accepts both forms)

## Context

M7 ports each `scripts/*.sh` to a stdlib Python script pinned by a total state-machine model. `decided.sh` prints what the owner already decided about a ticket or milestone (PROJECT.md Decisions, the milestone design's Defaults, answered QUESTIONS.md items) for the research agent; most of it is already one Python heredoc, which becomes the module body. The port adds no behavior: arguments, stdout lines, and exit codes (0, 1, 2) stay as they are.

## Scope

Follow the milestone design's port order inside this one PR: model first (passing on the live `.sh`), then the `.py`, then callers, then delete the `.sh`.

1. **Model.** Add `tests/acceptance/models/decided.json` and `tests/acceptance/test_decided_model.py` (a `ModelCase` subclass, `MODEL = "decided"`), in the format ENG-264 defines, written against the live `scripts/decided.sh` first.
   - `origin.path` is `scripts/decided.sh`; `kind` is `one-shot`; `exits` is every code the header documents (0, 1, 2).
   - Inputs cover the three line sources (`project`, `design`, `answered`) through a task id, a milestone id, `backlog`, and several ids at once, and each usage-error input (no arguments, no id, an empty argument).
   - States describe the world the script reads: the project directory missing `PROJECT.md`, a state file it reads that is unreadable or has a table row whose cell count differs from its header's, and a readable project with and without a matching design file, a task row in `TASK-GRAPH.md` or only in `ARCHIVE.md`, and answered or unanswered items whose `blocks` names the id. The implementer picks the state ids so every (state, input) pair is a transition or an `impossible` entry with a reason, as the totality rule requires.
   - Patterns use `{script}` for the script's own name, since the exit-1 stderr lines name it.
   - World-building helpers (PROJECT.md, design, graph and question-item writers) come from the existing `test_decided.py`; reuse them rather than copying, moving them to a shared place only if the existing test needs the same edit.
2. **`scripts/decided.py`** (new, `#!/usr/bin/env python3`, stdlib plus the repo's `board` and `mdtable` modules, as the heredoc does).
   - The module docstring is the old header with each `decided.sh` changed to `decided.py`. The usage text and every `decided.py: <message>` stderr prefix name `decided.py`.
   - The heredoc body (`emit`, `read`, `section`, `entries`, `milestone_of`, and the three source loops) moves in unchanged. The shell's checks (at least one id after the project dir, no empty argument, `PROJECT.md` present) become Python with the same exit codes (2, 2, 1) and message text apart from the name. The `bot/` and `scripts/` import paths derive from the script's own location, never from the current directory.
   - No `exec` or subprocess of another interpreter: the Python process is the script.
3. **Callers.** There is no shell caller and no Python caller of `decided.sh` at the base (search `scripts/` and `bot/`), so no call line in code changes. The only caller is the research agent's prompt.
4. **Tests.** `tests/acceptance/test_decided.py` runs `scripts/decided.py` (`DecidedCase.decided` and the `Exits` case); its assertions keep their text. Any other test that runs or copies the script (search `tests/acceptance/` and `bot/tests/` for `decided.sh`; at the base only `test_decided.py` names it) changes to the `.py`.
5. **Prompt, doc, and comment sites** that name `decided.sh` change to `decided.py`, and the call line uses `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/decided.py" ...` in the Plugin script calls shape (a bare call in its own Bash call). Found at the base (the rule is every site): `agents/research.md` (the call line before "Decided so far"), `commands/upgrade.md` (the allow-rule check list entry `decided.sh`), `templates/QUESTIONS.md` (the comment on the `Decided so far` field). The allow rule table (`scripts/allow.sh` / `allow.py`) is out of scope: it already emits both forms.
6. **Names in other scripts' output (owner's Q1 answer).** No other script prints `decided.sh` (search `scripts/`, `bot/`, `hooks/`, and the prompts for a message or parser naming it); the implementer records that search in the report. If one is found, it changes to `decided.py` and its parser accepts both forms.
7. **Delete `scripts/decided.sh`.** Set the model's `origin.commit` to the PR base. After it, the model's tests pass on both impls and `test_modelcheck.py`'s missing-model check passes for `decided`.

**Out of scope:** `migrations/*` (frozen); the `allow` table; changing the research agent's use of the output; fixing any `.sh` quirk the model exposes (a bug found goes to BACKLOG as a follow-up).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `tests/acceptance/models/decided.json` loads (`load_model`) and is total, and `test_decided_model.py` passes for the `py` impl and for the `sh` impl (run from `origin.commit`)
- [ ] The model has a transition for each of: a task id with all three sources, a task id found only in `ARCHIVE.md`, a milestone id, `backlog` and an id with no design file (no design lines), several ids reaching the same lines (each line printed once), an answered item whose `blocks` names the id as its first token only, an unreadable or malformed state file (exit 1), a project directory without `PROJECT.md` (exit 1), and each usage error (exit 2)
- [ ] Running `scripts/decided.py` with no arguments, with only a project directory, or with an empty argument exits 2 with a usage line that names `decided.py`; a project directory without `PROJECT.md` exits 1 naming `decided.py` and the missing file; a test fails when either exit code or name is wrong
- [ ] For the same state directory and ids, `decided.py` prints the same stdout lines, in the same order, as the base `decided.sh` (the model's `sh` impl proves it); a test fails when the order of the three sources, the once-only printing, or the whitespace folding of a line changes
- [ ] The script finds `board` and `mdtable` when run from a directory other than the repo root (a test runs it with another working directory)
- [ ] Existing `test_decided.py` tests keep their assertions; only the script path changes, and the implementer lists every test edited
- [ ] No prompt under `commands/`, `references/`, `agents/`, or `pipelines/`, no template comment under `templates/`, and no doc under `docs/` or `README.md` names `decided.sh`; the research agent's call line is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/decided.py" ...`
- [ ] `commands.lint`, the load-budget test, and the allow-coverage test pass
- [ ] No INVARIANTS.md regressions

## Open questions

none
