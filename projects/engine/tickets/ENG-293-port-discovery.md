# ENG-293: Port discovery.sh to discovery.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (the call lines and mentions in `commands/`, `pipelines/`, `agents/` change together); Merging stays gated (Paths include `scripts/**`; the port opens no PR); Plugin paths stay portable (prompt call lines keep `${CLAUDE_PLUGIN_ROOT}`); State upgrades are never skipped (Paths include `templates/**`; the search found no mention of the script there, and no state format or layout changes); No owner answer is lost (Paths `bot/**`; the search found no reader of the changed log line, and no bot code changes)
- **Unverified assumptions**: `git fetch`, `git rev-parse -q --verify`, and `gh issue list --json number --jq` behave and fail the same from Python `subprocess` (cwd the code repo) as from the heredoc's `subprocess` and the shell wrapper today, which tests fake with a stub `gh`; a script run as `python3 <path>` finds `plugin.py` beside it through `sys.path[0]`; the shell caller `drive-loop.sh` finds `python3` on its `PATH` (the form the allow rules cover)
- **LOC estimate**: 140 (`scripts/discovery.py`: the old heredoc, about 120 lines, becomes the module body, plus about 20 lines for the shell around it: argument checks, the base-branch read, the code-repo call, the `due` fetch, the SHA lookup; models, tests, and docs edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-269
- **On merge**: none
- **Source**: `design/M7.md` Behavior rules "port of `<name>`", "port, the script already writes most logic in a Python heredoc", and "port, a caller is a not-yet-ported `.sh`", Contracts "Script names in other scripts' output"; criteria M7.1, M7.2, M7.6; `plans/M7.md` row AC and the port recipe

## Context

`scripts/discovery.sh` schedules the discovery scanners (`due`), stamps their runs (`record`), prints the base SHA (`base`), and lists open GitHub issues no state file names (`uncovered`); about 120 of its 140 lines are one Python heredoc. M7 ports every script to Python, so this ticket pins the shell's behavior in a model, moves the heredoc to `scripts/discovery.py`, and switches every caller, including `drive-loop.sh`'s `due` call, its `discovery.sh due exited` log line (changed to the `.py` name by the owner's rule), and the plugin-updated check's list of required files.

## Scope

Follow the design's port order (Behavior rules, "port of `<name>`"): model and model test first (passing on the live `.sh`), then the `.py`, then every caller, then the deletion. Names are the design's: `ModelCase`, `load_model`, `tests/acceptance/models/<name>.json`.

1. **Model** (both files new). `tests/acceptance/models/discovery.json` (`kind` `stateful`; `origin.path` `scripts/discovery.sh`; `origin.commit` the PR's base tip) and `tests/acceptance/test_discovery_model.py`, a `ModelCase` subclass. The model is total (ENG-264's rules) and records the `.sh` behavior as it is. State and input ids, and how the argument space is split, are the implementer's; the cases it must cover:
   - `due`: no `discovery` block in `REPO.md`, or an interval of `""`, is off for that scanner (exit 1, empty stdout); a scanner never run with an interval set is due; one run within its interval is not; scanners print in the fixed order `docs`, `standalone`, `milestone`, one per line, exit 0 when any is due; the interval forms `m`, `h`, `d`, `w` (a decimal count too), and an unparsable interval is off; `docs` is not due while its stored `sha` equals the current base SHA, and is due once the base moved; `standalone` is due before its interval when `gh` reports an open issue numbered above the `issue` mark, and a failing `gh` makes it not due; an unreadable or invalid `discovery.json` reads as no state.
   - `record`: unknown scanner name, or no scanner, exits 1 with the usage text; `--sha` without a value exits 1 with the usage text; a `--sha` revision that is not a commit exits 1 with `not a commit: <rev>` and writes nothing; a `--sha` revision stamps the full commit SHA it resolves to, and no `--sha` stamps the current base SHA; a `key=value` argument is merged into the scanner's marks and keeps the other keys; an argument without `=` exits 1 with `not key=value: <arg>` and writes nothing; a record leaves the other scanners' entries alone.
   - `base`: prints the SHA of the local `origin/<baseBranch>`, else of the local base branch, with no fetch; exits 1 with nothing printed when neither resolves; `baseBranch` empty or absent means `main`.
   - `uncovered`: prints, ascending one per line, each open issue number above the optional `<above>` (default 0) that no `#<n>` in `BACKLOG.md`, `projects/*/tickets/*.md`, or `projects/*/QUESTIONS.md` names; a `gh` that fails, or prints something that is not integers, exits 1 with a `{script} uncovered: gh failed...` or `unexpected gh output` line on stderr; a non-integer `<above>` exits 1 with the usage text.
   - Argument and input errors: no command, or no state dir, exits 1 with the `usage: {script} due|record|base|uncovered <state dir> ...` text (bash prefixes it with its own `file: line N:` text, which a pattern matched by search ignores); an unknown command exits 1 with `unknown command: <cmd>`; a state dir whose `REPO.md` cannot be read exits 2 for every command, with the reader's message on stderr (this is the `sed` failure under `set -euo pipefail`, and `drive-loop.sh` logs it as `due exited 2`; the port keeps it, and the model's `exits` holds 0, 1, and 2).
   - Every stderr line that names the script uses `{script}`, so one pattern holds for `discovery.sh` under the `sh` impl and `discovery.py` (the new file item 2 creates) under the `py` impl. (respec 1)
   - A path that is not a git repo makes the code-repo step print `.` (a quirk ENG-269's model records); this model does not depend on it, and the port inherits whatever `code-repo` does.
2. **Port** (new file). `scripts/discovery.py`: `#!/usr/bin/env python3`, stdlib only, the module docstring is the old header with each `discovery.sh` changed to `discovery.py`. The heredoc is the module body. The shell around it becomes Python with the same results: the usage check, the read of `baseBranch` from the first matching line of `<state dir>/REPO.md` (an empty value means `main`; an unreadable file exits 2), the code repo from `code-repo` run as a subprocess through `plugin.script_cmd` (never by import; its stdout with trailing newlines removed, as `$(...)` does), the `git fetch --no-auto-maintenance -q origin <base>` that only `due` runs (its failure ignored, its output discarded), and the base SHA lookup (the local `origin/<base>`, else the local `<base>`, else empty). Arguments, stdout and stderr lines, exit codes, `discovery.json` format and its atomic write, and the `gh` calls (cwd the code repo, the same timeouts) stay as the model records. The port fixes no `.sh` behavior; a defect the model exposes goes to BACKLOG.md as a `[follow-up ENG-293]` item in the report.
3. **Callers.**
   - Shell caller `scripts/drive-loop.sh` (its post-ENG-266 end state): the `due` call line becomes `python3 "$plugin_root/scripts/discovery.py" due "$factory"` (the new file from item 2), keeping the `$(...)` capture, `2>/dev/null`, and the `due_rc` handling. The plugin-updated check's list of literal-path files names `discovery.py` instead of `discovery.sh`, next to the call line. The log line `issue: discovery.sh due exited <rc>; discovery skipped` becomes `issue: discovery.py due exited <rc>; discovery skipped` (owner rule: a message that names a ported callee changes to the `.py` name). Header comments that name `discovery.sh` (the loop-start discovery paragraph) change to `discovery.py`.
   - Python caller `scripts/next.py` calls through `script_cmd` after ENG-265 and needs no call edit (verify at the base; if it still names the file, switch it to the resolver). Its module docstring sentences that name `discovery.sh due` change to `discovery.py due`.
   - Prompts, as a rule every statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, and `README.md` that names the script: call lines become `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/discovery.py" ...` (`discovery.py` is the new file from item 2), prose mentions change to the `.py` name, and the entry in `commands/upgrade.md`'s allow-rule check list (the call-denied line listing `discovery.sh`) becomes `discovery.py`. Found, as examples: `pipelines/discovery.md` (the call-form sentence and the `due`, `base`, `record`, `uncovered` mentions), `agents/discovery.md` (the `uncovered` call line), `commands/manage.md` (the `discovery.sh due` mention), `commands/upgrade.md`. The search found no match in `docs/`, `templates/`, `README.md`, `references/`, `bot/`, or `hooks/`.
   - Readers of a line that names the script: a search of `scripts/`, `bot/`, `hooks/`, and `tests/` found none that parses `discovery.sh due exited` (`drive-end.py` reads neither `issue:` lines nor this one); the implementer repeats the search before the change and makes any reader it finds accept both the `.sh` and the `.py` form.
   - Tests, as a rule: every test that names `discovery.sh` as a file (a path to run, a copy, a stub, expected text) changes to the `.py`, and a test that copies `discovery` into a fake plugin dir also copies `plugin.py` and `code-repo.py` (the port calls `code-repo` through the resolver; `code-repo.py` is created by ENG-269, in Depends on, and `discovery.py` by item 2 of this ticket). (respec 1) Found, as examples: `tests/acceptance/test_discovery.py` (its runs of `due`, `record`, `base`, `uncovered`, and any assertion on a message that names the script); `tests/acceptance/test_drive_loop.py` (the expected `discovery.sh due exited 2` line, and the fake plugin root `driver_plugin` and ENG-266's plugin-updated file-removal rows, whose `discovery` entry is `discovery.py`). The synthetic call-line strings inside `tests/acceptance/test_allow_coverage.py`'s lint tests are inputs to the linter and stay as they are; the plugin-wide coverage test over the real tree must stay green. Tests of `next.py` that run it against the real scripts keep their assertions.
4. **Delete** `scripts/discovery.sh`. `origin.commit` in the model is the PR base. The `allow` table needs no edit (it already emits the `.py` rule always and the `.sh` rule only while the file exists).

**Out of scope:** `migrations/*.sh` and `migrations/*.md` (frozen); the `allow` table; porting any other caller; the other scripts' own names in `drive-loop.sh` messages (`next.sh pick`, `lock.sh`), which change in their own ports; changing which scanners exist or how they are scheduled; fixing behavior the model exposes.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The model passes for the `sh` impl on the live `.sh` before the `.py` is added, and for both impls after; it loads without `ModelError`, covers each case in Scope item 1, and `origin.commit` is the PR's base tip.
- [ ] `due` with a due scanner prints the due names in the order `docs`, `standalone`, `milestone` and exits 0, and with none due prints nothing and exits 1; `docs` with a stored `sha` equal to the base SHA is not due, and with a moved base is due; a test fails if the `standalone` early-due check ignores the `issue` mark or treats a failing `gh` as due.
- [ ] `record --sha <rev>` stamps the full SHA that `<rev>` resolves to (given an abbreviated rev), `record` without `--sha` stamps the base SHA, and a rev that is no commit or a non-`key=value` argument exits 1 with the message naming the argument and leaves `discovery.json` byte-identical; a test fails if a failed record writes the file.
- [ ] `uncovered` prints ascending the open issue numbers above `<above>` that no `#<n>` in `BACKLOG.md`, a ticket, or a `QUESTIONS.md` names, ignoring a `#<n>` glued to a word (such as `abc#4`) or to more digits; a `gh` failure exits 1 with a `gh failed` message on stderr that names `discovery.py`.
- [ ] A state dir whose `REPO.md` is missing makes `due`, `record`, `base`, and `uncovered` each exit 2 (the base's behavior), not 1 and not 0; the usage errors exit 1 with a stderr line that names `discovery.py`, and an unknown command exits 1 with `unknown command: <cmd>` on stderr, which names no script (the base's text, kept by the port). A test fails under a port that exits 1 for the missing `REPO.md`. (respec 2)
- [ ] The missing-model check of ENG-264 passes with `scripts/discovery.sh` gone (it requires `models/discovery.json` then), and a test asserts `scripts/discovery.sh` does not exist while `scripts/discovery.py` does.
- [ ] `scripts/discovery.py` starts with `#!/usr/bin/env python3`, its docstring names `discovery.py` and no `.sh`, and `python3 scripts/discovery.py due <state dir>` runs without the exec bit, finding `code-repo` through the resolver (a fake plugin dir holding only `discovery.py`, `plugin.py`, and `code-repo.py` works; one without `code-repo` exits non-zero).
- [ ] With `scripts/discovery.sh` absent, `drive-loop.sh` reaches `due` through `discovery.py`: a loop run in a fake plugin root holding only `discovery.py` starts the discovery session when a scanner is due, and logs `issue: discovery.py due exited 2; discovery skipped` when `due` exits 2; at the base the `.py` name in that line fails the same test.
- [ ] `drive-loop`'s plugin-updated check treats `discovery.py` as the required file: a fake plugin root holding only `discovery.py` runs a pass, and one with it removed ends the loop with `plugin-updated` and no further session. At the base (with only `discovery.sh` listed) the second case does not end for that reason.
- [ ] `next.py`, run against a fake plugin root whose `discovery` exists only as `discovery.py`, reads `due` from it: a due scanner makes `next` pick `discover` (outside a drive pass), and a failing `due` is not due. At the base the root holds no `discovery.sh`, so the pick does not happen.
- [ ] No reader of the `due exited` log line in `scripts/`, `bot/`, `hooks/`, or `tests/` fails on the `.py` form, and any reader found accepts both forms (a test for each form it finds).
- [ ] No statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, or `README.md` names `discovery.sh`, and every prompt call line for the script uses the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/discovery.py"` form. (review-checked text)
- [ ] Every other pre-existing test keeps its assertions; the edits are the file-name, call-line, and message-name changes in Scope item 3. `test_load_budget.py`, `test_allow_coverage.py`, and `commands.lint` pass, and `bash -n` and `shellcheck -S warning` pass on `scripts/drive-loop.sh`.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: `discovery.py` and `code-repo.py` were not marked as files created by this ticket and by ENG-269, so lint read them as missing.
- Changed: item 1 `{script}` bullet and item 3 Prompts and Tests bullets now name where each file comes from; no behavior or criterion changed.
- No branch work exists yet.

## Re-spec 2 - 2026-12-22

- Underspecified: criterion 5 had the unknown-command error name `discovery.py`, while Scope item 1 pins it as `unknown command: <cmd>` (no script name, as the base prints) and item 2 says the port fixes no `.sh` behavior; the design's "Script names in other scripts' output" rule covers only lines that name another script.
- Changed: criterion 5 now has only the usage errors name `discovery.py`, and the unknown-command error exit 1 with `unknown command: <cmd>`; Scope unchanged. The other message criteria (criterion 4's `gh failed` line) match Scope's `{script}` form and stand.
- Branch work at `3ab5ce6` stands: its port and model already print `unknown command: <cmd>`.

## Rework 1 - 2026-12-22 (review, text)
Source: reports/ENG-293-review-11.md; passed tips: none; bounced tip: 3ab5ce6bc8b00983c94aec114bb3b47c12fc8b52

### Required fixes
- [x] agents/discovery.md:75 - (text) replace the backticked call with exactly `` `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/discovery.py" uncovered "$FACTORY_DIR" <issue watermark>` prints: `` (keeps `python3`, `uncovered`, `"$FACTORY_DIR"`, `<issue watermark>`, and the trailing `prints:`)
