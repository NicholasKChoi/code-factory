# ENG-278: Port stale-body.sh to stale-body.py with a state-machine model

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (prompt call lines and statements about the script change together); Plugin paths stay portable (call lines keep `${CLAUDE_PLUGIN_ROOT}`); Merging stays gated (Paths include scripts/**; `stale-body check` PATCHes a PR body through `gh api` and never readies or merges a PR, and the port keeps that)
- **Unverified assumptions**: `git archive <commit> scripts` at the pinned commit yields the live `stale-body.sh` for the model's `sh` impl (ENG-264's `old_scripts`); the fake `gh` the tests put on `PATH` is found by a Python `subprocess.run(["gh", ...])` exactly as by the shell's heredoc Python (same `PATH` lookup, no shell involved)
- **LOC estimate**: 200 (`scripts/stale-body.py`: the 170-line heredoc becomes the module body as is, plus about 40 lines replacing the shell argument checks, `usage`, and the `exec`; model JSON and tests excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; design `design/M7.md` Contracts (Ported script), "State machine model", Behavior rules (port of `<name>`, "the script already writes most logic in a Python heredoc"); `plans/M7.md` row O and Design question Q1 (owner answer: a message in another script that names this script changes to the `.py` name in this port, and every parser of such a line accepts both forms)

## Context

M7 ports each `scripts/*.sh` to a stdlib Python script pinned by a total state-machine model. `stale-body.sh` is the manager's stale PR body bookkeeping (saved-body files and `needs-you:` / `resolved:` log lines); 170 of its 215 lines are already one Python heredoc, so the port moves the heredoc to the module body and rewrites only the shell argument checks. The base adds no behavior: every argument, line, and exit code stays as it is, and the `.sh` behavior is recorded in the model even where it is odd.

## Scope

Follow the milestone design's port order inside this one PR: model first (passing on the live `.sh`), then the `.py`, then callers, then delete the `.sh`. Ordering rule in the design: the implementer's last commit sets `origin.commit` in the model to this PR's base tip.

1. **Model.** Add `tests/acceptance/models/stale-body.json` and `tests/acceptance/test_stale_body_model.py` (a `ModelCase` subclass, `MODEL = "stale-body"`), in the format ENG-264 defines. Written against the live `scripts/stale-body.sh` first.
   - `origin.path` is `scripts/stale-body.sh`; `kind` is `stateful`; `exits` is every code the header documents (0, 2, 3).
   - Inputs cover every subcommand (`check`, `sweep`, `resolve` with each reason, `unsaved`, `open`) and the usage-error cases the argument checks reject (unknown subcommand, wrong argument count, a non-numeric or zero PR, a bad `resolve` reason, a non-numeric exit code, a missing project dir, a missing log path).
   - States describe the world the script reads: the saved-body files for a PR (none, one whose head line matches the PR's head, one whose head line is stale, several), the open `needs-you:` lines in the run logs (none, retry-failed, head-moved, unsaved, with and without the file), the PR's state through the fake `gh` (open, merged or closed, read failed), and whether a PATCH succeeds. The implementer picks the state ids so every (state, input) pair is a transition or an `impossible` entry with a reason, as the totality rule requires.
   - The model's line patterns use `{script}` for the script's own name. The `unsaved` line names the `next` script (`next.sh exit <code>` at the base; a sibling port may change it to `next.py` first), so the pattern for that line accepts both names.
   - Test helpers for the world (the fake `gh`, saved files, run logs) come from the existing `test_stale_body.py` (`StaleBodyCase`); reuse them rather than copying.
2. **`scripts/stale-body.py`** (new, `#!/usr/bin/env python3`, stdlib only).
   - The module docstring is the old header with each `stale-body.sh` changed to `stale-body.py`, and each `next.sh` left as the base has it. The usage text it prints (the `usage:` lines) names `stale-body.py`, and so does the `stale-body.py: <message>` prefix of a usage error.
   - The heredoc body (`scan`, `emit`, `files`, `close`, `close_unsaved`, `once`, `sweep`, and the `check` / `sweep` / `resolve` / `unsaved` / `open` branches) moves in unchanged. The shell's argument validation (subcommand and argument-count matrix, PR number and `resolve` reason and exit-code patterns, project-dir and log-path checks) becomes Python, with exit 2, the same stderr message text, and no `gh` call or change on a usage error.
   - No `os.execv`/`exec` of anything: the old shell `exec`ed Python, so the Python process now is the script and its exit codes (0, 2, 3) pass through directly.
3. **Callers.** The three Python callers (`scripts/gate.py`, `scripts/automerge.py`, `scripts/run-pass.py`) already resolve the script through `script_cmd` after ENG-265, so their call lines need no change. There is no shell caller of `stale-body.sh` at the base (`merge.sh` calls `automerge.py`; `pr.sh` only writes a file named `stale-body`), so no shell call line changes.
   - `scripts/automerge.py` `stale_body`: the two messages `stale-body.sh check could not start` and `stale-body.sh check exited <code>` name the `.py` (owner's Q1 answer). They end up in a decline line's detail. Every parser of those lines accepts both the `.sh` and the `.py` form; at the base the decline-line parsers (`scripts/declines.py`, `next.py`) treat the detail as opaque text, so the implementer confirms that by search and adds both-form handling only where a parser reads the name.
   - `tests/acceptance/test_automerge.py`: the stub written at the `stale-body.sh` path (`STALE_STUB`) becomes a Python stub at `stale-body.py`, and the assertion on the `stale-body.sh check exited 7` detail becomes the `.py` name. Every other assertion in the file, including the `needs-you:` fixtures that say `next.sh exit 1`, keeps its text.
4. **Tests.** `tests/acceptance/test_stale_body.py` runs `scripts/stale-body.py` (`StaleBodyCase.sb`); its assertions keep their text. Other tests that run or copy the script (search `tests/acceptance/` for `stale-body.sh`; at the base only `test_stale_body.py` and `test_automerge.py` name it) change to the `.py`.
5. **Prompt, doc, and comment sites** that name `stale-body.sh` change to `stale-body.py`, and each call line of it uses `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/stale-body.py" ...` in the Plugin script calls shape. Found at the base (examples; the rule is every site): `commands/manage.md` (Batch gate sweep step, the Final summary `open` use), `commands/upgrade.md` (the allow-rule check list entry `stale-body.sh`), `references/manage/drive.md`, `references/manage/merge.md`, `references/manage/prs.md` (every call line and every sentence naming the script), `scripts/automerge.py` (docstring and comments), `scripts/gate.py` (docstring), `scripts/run-pass.py` (docstring), `scripts/merge.sh` (header comments). `agents/tech-lead.md` names no script file of this port (its `<next.sh exit>` text belongs to the `next` port). The allow rule table is out of scope (already emitting both forms).
6. **Delete `scripts/stale-body.sh`.** Set the model's `origin.commit` to the PR base. After it, the model's tests pass on both impls and `test_modelcheck.py`'s missing-model check passes for `stale-body`.

**Out of scope:** the `next` name inside the `unsaved` line (`next.sh exit <code>`), `pr.sh`'s own output line, `agents/tech-lead.md`'s and `verdict.py`'s mentions of it (they change in `next`'s port, and the `NEEDS` regex that reads the line does not depend on that name); `migrations/*`; the `allow` table; fixing any `.sh` quirk the model exposes (a bug found goes to BACKLOG as a follow-up).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `tests/acceptance/models/stale-body.json` loads (`load_model`) and is total, and `test_stale_body_model.py` passes for the `py` impl and for the `sh` impl (run from `origin.commit`)
- [ ] The model has a transition for each of: `check` of a PR whose saved file matches the head (PATCH succeeds, file closed), the same with a failing PATCH (retry-failed line, once), a stale head (no PATCH, head-moved line, once), several files (older ones superseded), a merged or closed PR, a failed state read, `sweep` closing a line whose file the owner deleted, `unsaved` (logged once), each `resolve` reason, `open` for one PR and for all, and each usage-error input with exit 2
- [ ] Running `scripts/stale-body.py` with no arguments, an unknown subcommand, a wrong argument count, a non-numeric PR, an unknown `resolve` reason, a non-numeric exit code, a missing project directory, or a missing log path exits 2 with a message that names `stale-body.py`, makes no `gh` call, and changes no file
- [ ] `check` exits 3 and prints `open #<n> stale-body` or `open #<n> unsaved` while an item is open, and exits 0 when none is, as the header says; a test that returns the wrong exit for either fails
- [ ] The decline detail for a failed or unstartable `stale-body.py check` names `stale-body.py` (not `.sh`), and a decline line with the old `.sh` detail is still read by every parser of decline lines without error (the test feeds one)
- [ ] With `scripts/stale-body.sh` deleted, `script_cmd("stale-body", ...)` returns the `.py` argv, and `gate.py`, `automerge.py`, and `run-pass.py` still run their `stale-body` calls (their existing tests pass)
- [ ] Existing tests keep their assertions, except the one `test_automerge.py` detail text and its stub path; the implementer lists every test edited
- [ ] No prompt under `commands/`, `references/`, `agents/`, or `pipelines/`, and no doc under `docs/` or `README.md`, names `stale-body.sh`; every call line of the script in them is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/stale-body.py" ...`
- [ ] `commands.lint`, the load-budget test, and the allow-coverage test pass
- [ ] No INVARIANTS.md regressions

## Open questions

none
