# ENG-278: Port stale-body.sh to stale-body.py with a state-machine model

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (prompt call lines and statements about the script change together); Plugin paths stay portable (call lines keep `${CLAUDE_PLUGIN_ROOT}`); Merging stays gated (Paths include scripts/**; `stale-body check` PATCHes a PR body through `gh api` and never readies or merges a PR, and the port keeps that)
- **Unverified assumptions**: `git archive <commit> scripts` at the pinned commit yields the live `stale-body.sh` for the model's `sh` impl (ENG-264's `old_scripts`); the fake `gh` the tests put on `PATH` is found by a Python `subprocess.run(["gh", ...])` exactly as by the shell's heredoc Python (same `PATH` lookup, no shell involved)
- **LOC estimate**: 200 (`scripts/stale-body.py`: the 170-line heredoc becomes the module body as is, plus about 40 lines replacing the shell argument checks, `usage`, and the `exec`; model JSON and tests excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-270
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; design `design/M7.md` Contracts (Ported script), "State machine model", Behavior rules (port of `<name>`, "the script already writes most logic in a Python heredoc"); `plans/M7.md` row O and Design question Q1 (owner answer: a message in another script that names this script changes to the `.py` name in this port, and every parser of such a line accepts both forms)

## Context

M7 ports each `scripts/*.sh` to a stdlib Python script pinned by a total state-machine model. `stale-body.sh` is the manager's stale PR body bookkeeping (saved-body files and `needs-you:` / `resolved:` log lines); 170 of its 215 lines are already one Python heredoc, so the port moves the heredoc to the module body and rewrites only the shell argument checks. The base adds no behavior: every argument, line, and exit code stays as it is, and the `.sh` behavior is recorded in the model even where it is odd. ENG-270 (retire `next.sh`) edits `stale-body.sh`'s header and its `unsaved` line first, so this ticket reads `stale-body.sh` at ENG-270's end state: every `next.sh` in the header and in the `needs-you: PR #<n> body rewrite unsaved (next.py exit <code>) ...` line already reads `next.py`.

## Scope

Follow the milestone design's port order inside this one PR: model first (passing on the live `.sh`), then the `.py`, then callers, then delete the `.sh`. Ordering rule in the design: the implementer's last commit sets `origin.commit` in the model to this PR's base tip.

1. **Model.** Add `tests/acceptance/models/stale-body.json` and `tests/acceptance/test_stale_body_model.py` (a `ModelCase` subclass, `MODEL = "stale-body"`), in the format ENG-264 defines. Written against the live `scripts/stale-body.sh` first.
   - `origin.path` is `scripts/stale-body.sh`; `kind` is `stateful`; `exits` is every code the header documents (0, 2, 3).
   - Inputs cover every subcommand (`check`, `sweep`, `resolve` with each reason, `unsaved`, `open`) and the usage-error cases the argument checks reject (unknown subcommand, wrong argument count, a non-numeric or zero PR, a bad `resolve` reason, a non-numeric exit code, a missing project dir, a missing log path). (respec 1) The shell's `case` accepts `check` only with 4 to 99 arguments (`check:[4-9] | check:[1-9][0-9]`), so `check` with 100 or more arguments falls through to the usage error; the model records that as base behavior (exit 2) and the `.py` keeps the same cap.
   - States describe the world the script reads: the saved-body files for a PR (none, one whose head line matches the PR's head, one whose head line is stale, several), the open `needs-you:` lines in the run logs (none, retry-failed, head-moved, unsaved, with and without the file), the PR's state through the fake `gh` (open, merged or closed, read failed), and whether a PATCH succeeds. The implementer picks the state ids so every (state, input) pair is a transition or an `impossible` entry with a reason, as the totality rule requires.
   - The model's line patterns use `{script}` for the script's own name. (respec 1) The `unsaved` line names the `next` script as `next.py` (ENG-270's end state, which is the `sh` impl at `origin.commit`), and its pattern pins `next.py`, not both names. Run-log fixtures a state seeds may still hold old `next.sh exit` lines, since `check` and `sweep` find an unsaved line by its `body rewrite unsaved` text, not the name.
   - Test helpers for the world (the fake `gh`, saved files, run logs) come from the existing `test_stale_body.py` (`StaleBodyCase`); reuse them rather than copying.
2. **The new file `scripts/stale-body.py`** (`#!/usr/bin/env python3`, stdlib only).
   - (respec 1) The module docstring is the old header (at ENG-270's end state, so its `next` mentions already read `next.py`) with each `stale-body.sh` changed to the new `stale-body.py`. The usage text it prints (the `usage:` lines) names the new `stale-body.py`, and so does the new script's `<name>: <message>` prefix of a usage error.
   - The heredoc body (`scan`, `emit`, `files`, `close`, `close_unsaved`, `once`, `sweep`, and the `check` / `sweep` / `resolve` / `unsaved` / `open` branches) moves in unchanged. The shell's argument validation (subcommand and argument-count matrix, PR number and `resolve` reason and exit-code patterns, project-dir and log-path checks) becomes Python, with exit 2, the same stderr message text, and no `gh` call or change on a usage error.
   - No `os.execv`/`exec` of anything: the old shell `exec`ed Python, so the Python process now is the script and its exit codes (0, 2, 3) pass through directly.
3. **Callers.** The three Python callers (`scripts/gate.py`, `scripts/automerge.py`, `scripts/run-pass.py`) already resolve the script through `script_cmd` after ENG-265, so their call lines need no change. There is no shell caller of `stale-body.sh` at the base (`merge.sh` calls `automerge.py`; `pr.sh` only writes a file named `stale-body`), so no shell call line changes.
   - `scripts/automerge.py` `stale_body`: the two messages `stale-body.sh check could not start` and `stale-body.sh check exited <code>` name the `.py` (owner's Q1 answer). They end up in a decline line's detail. Every parser of those lines accepts both the `.sh` and the `.py` form; at the base the decline-line parsers (`scripts/declines.py`, `next.py`) treat the detail as opaque text, so the implementer confirms that by search and adds both-form handling only where a parser reads the name.
   - `tests/acceptance/test_automerge.py`: the stub written at the `stale-body.sh` path (`STALE_STUB`) becomes a Python stub at the new `stale-body.py` path, and the assertion on the `stale-body.sh check exited 7` detail becomes the `.py` name. (respec 1) Every other assertion and fixture in the file keeps the text ENG-270's end state leaves it with (its `needs-you:` fixtures stand for run-log lines an older script wrote, whichever `next` spelling they hold).
4. **Tests.** `tests/acceptance/test_stale_body.py` runs the new `scripts/stale-body.py` (`StaleBodyCase.sb`); its assertions keep their text as ENG-270's end state has them (that ticket adds the `unsaved` `next.py` case). Other tests that run or copy the script (search `tests/acceptance/` for `stale-body.sh`; at the base only `test_stale_body.py` and `test_automerge.py` name it) change to the new `.py`.
5. **Prompt, doc, and comment sites** that name `stale-body.sh` change to the new `stale-body.py`, and each call line of it uses `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/stale-body.py" ...` (the new file) in the Plugin script calls shape. Found at the base (examples; the rule is every site): `commands/manage.md` (Batch gate sweep step, the Final summary `open` use), `commands/upgrade.md` (the allow-rule check list entry `stale-body.sh`), `references/manage/drive.md`, `references/manage/merge.md`, `references/manage/prs.md` (every call line and every sentence naming the script), `scripts/automerge.py` (docstring and comments), `scripts/gate.py` (docstring), `scripts/run-pass.py` (docstring), `scripts/merge.sh` (header comments; (respec 1) when ENG-280 has landed first, the site is the docstring of the new `scripts/merge.py` it adds, under the same every-site rule). `agents/tech-lead.md` names no script file of this port (its `next` exit text is ENG-270's). The allow rule table is out of scope (already emitting both forms).
6. **Delete `scripts/stale-body.sh`.** Set the model's `origin.commit` to the PR base. After it, the model's tests pass on both impls and `test_modelcheck.py`'s missing-model check passes for `stale-body`.

**Out of scope:** (respec 1) renaming `next` anywhere (ENG-270 does it before this ticket: the `unsaved` line, `pr.sh`'s output line, `agents/tech-lead.md`, `verdict.py`); `migrations/*`; the `allow` table; fixing any `.sh` quirk the model exposes (a bug found goes to BACKLOG as a follow-up).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `tests/acceptance/models/stale-body.json` loads (`load_model`) and is total, and `test_stale_body_model.py` passes for the `py` impl and for the `sh` impl (run from `origin.commit`)
- [ ] The model has a transition for each of: `check` of a PR whose saved file matches the head (PATCH succeeds, file closed), the same with a failing PATCH (retry-failed line, once), a stale head (no PATCH, head-moved line, once), several files (older ones superseded), a merged or closed PR, a failed state read, `sweep` closing a line whose file the owner deleted, `unsaved` (logged once), each `resolve` reason, `open` for one PR and for all, and each usage-error input with exit 2
- [ ] (respec 1) Running `scripts/stale-body.py` with no arguments, an unknown subcommand, a wrong argument count (including `check` with 100 or more arguments, which the `.sh` rejects), a non-numeric PR, an unknown `resolve` reason, a non-numeric exit code, a missing project directory, or a missing log path exits 2 with a message that names `stale-body.py`, makes no `gh` call, and changes no file
- [ ] (respec 1) `stale-body.py unsaved` logs the `needs-you: PR #<n> body rewrite unsaved (next.py exit <code>) ...` line, and the model's pattern for that line matches the `next.py` form and rejects a `next.sh` form (a test over the JSON asserts both); a later `check` still reports `open #<n> unsaved` for a seeded log line in the old `next.sh` form
- [ ] `check` exits 3 and prints `open #<n> stale-body` or `open #<n> unsaved` while an item is open, and exits 0 when none is, as the header says; a test that returns the wrong exit for either fails
- [ ] The decline detail for a failed or unstartable `stale-body.py check` names `stale-body.py` (not `.sh`), and a decline line with the old `.sh` detail is still read by every parser of decline lines without error (the test feeds one)
- [ ] With `scripts/stale-body.sh` deleted, `script_cmd("stale-body", ...)` returns the `.py` argv, and `gate.py`, `automerge.py`, and `run-pass.py` still run their `stale-body` calls (their existing tests pass)
- [ ] Existing tests keep their assertions, except the one `test_automerge.py` detail text and its stub path; the implementer lists every test edited
- [ ] No prompt under `commands/`, `references/`, `agents/`, or `pipelines/`, and no doc under `docs/` or `README.md`, names `stale-body.sh`; every call line of the script in them is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/stale-body.py" ...`
- [ ] `commands.lint`, the load-budget test, and the allow-coverage test pass
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: ENG-270 edits `stale-body.sh`'s header and `unsaved` line with no ordering against this port, which deletes that file; Scope also named the new `stale-body.py` without marking it new, and left the `.sh`'s 99-argument `check` cap unstated.
- Changed: Depends on adds ENG-270; the docstring, `unsaved` line, and model pattern take ENG-270's `next.py` end state (the pattern no longer accepts both names, new criterion 3); the `check` cap is a recorded usage error kept by the `.py`; Out of scope drops the `next` rename.
- No branch work exists; nothing else changes.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-278-review-6.md; passed tips: none; bounced tip: 4c855f3650fef6c066eb97fe4d7923e7fca5b848

### Required fixes
- [ ] tests/acceptance/models/stale-body.json:170-176 - (text) In each of the seven `impossible` entries with `"input": "unsaved"`, replace the `why` value with exactly: "not modeled: from this state, unsaved adds an open unsaved line for PR 57 beside the state's own items, a world no state names; the script logs that line whatever else is open, since it checks only for an open unsaved line of PR 57, as unsaved-idle and unsaved-unsaved pin"
- [ ] tests/acceptance/test_stale_body_model.py:151 - Add a claim row to the implementer report's Mutation checks for the name's "next.py only" claim: `| claim tests/acceptance/test_stale_body_model.py:151 names next.py only | unsaved-idle pattern accepts next\.(py\|sh) (rejected alternative) | tests/acceptance/test_stale_body_model.py:156 |`, from a break run against the current test and model.
