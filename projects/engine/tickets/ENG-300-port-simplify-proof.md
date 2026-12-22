# ENG-300: Port simplify-proof.sh to simplify-proof.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths include scripts/**; the script only reads a report and runs `git merge-base`, opens no PR); Rules agree across agents (agents/simplify.md and commands/upgrade.md name the script); Plugin paths stay portable (no absolute path added to a prompt); State upgrades are never skipped and No owner answer is lost (their paths appear only in the Scope search list; no state format, migration, or bot code changes)
- **Unverified assumptions**: `git -C <checkout> merge-base --is-ancestor <sha> <branch>` exits 0 for an ancestor and non-zero otherwise, and `git archive` history at the model's `origin.commit` is available in CI (`fetch-depth: 0`, ENG-264); both are exercised for real by the existing tests and the model test
- **LOC estimate**: 100 (`scripts/simplify-proof.py`: about 90, the heredoc becomes the module body and the argument checks, usage, and exit mapping become Python; the gate.py docstring, agents/simplify.md, and upgrade.md text about 10; models, tests, and the `.sh` deletion excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-299 (it edits the `simplify-proof.sh` header and nearby `gate.py` docstring lines this port replaces)
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; `design/M7.md` Behavior rules ("port of `<name>`", "the script already writes most logic in a Python heredoc") and Contracts ("Script names in other scripts' output"); `plans/M7.md` row AJ

## Context

`scripts/simplify-proof.sh` checks a Batch gate simplify report for one proof line per trimmed member and decides pass, relaunch, or stop; `scripts/gate.py` is its only caller. This ticket ports it to `scripts/simplify-proof.py` under the M7 port recipe (model first, `.py`, callers, delete the `.sh`), keeping every behavior of the `.sh`, including its quirks.

## Scope

Follow the design's port order inside this PR. Names are the design's: model file `tests/acceptance/models/simplify-proof.json`, test `tests/acceptance/test_simplify_proof_model.py` (a `ModelCase` subclass, ENG-264). The new `simplify-proof.py` and the model files are added files, absent at the base.

**1. Model.** Add `tests/acceptance/models/simplify-proof.json` (`kind: one-shot`, `origin.path: scripts/simplify-proof.sh`, `origin.commit` the PR base tip) and `test_simplify_proof_model.py`, passing on the live `.sh` before the `.py` exists. `exits` holds every code the header documents (0, 2, 3, 4), each used by a transition. The script keeps no state of its own, so the states describe the report and the branches the call sees (for example: every trimmed member has a verified proof; a trimmed member has none; the only gap is on the relaunch run). Inputs cover `first` and `relaunch`, and the usage and error paths. Cases the transitions must reach, each with its stdout lines and exit: all proved (pass); a missing proof on `first` (the `missing`, `rerun`, `rebase` lines and `verdict relaunch`); a missing proof on `relaunch` (`verdict stop`); a `commit` proof whose SHA is not an ancestor of the branch; a proof line with no alphanumeric value; a proof for a branch that is not a trimmed member; a `skip` member needing none; bad run word, missing report, unreadable report, member count not a multiple of 3, bad mark, duplicate branch, and a checkout that is not a directory (exit 2). A quirk of the `.sh` is recorded as it is.

**2. `scripts/simplify-proof.py` (new).** `#!/usr/bin/env python3`, module docstring = the `simplify-proof.sh` header with each `simplify-proof.sh` changed to `simplify-proof.py`. Arguments, stdout lines (`missing`, `rerun`, `rebase`, `verdict`), exit codes (0, 2, 3, 4), and the proof-line grammar are unchanged. The heredoc's logic becomes the module body, and the shell around it (the run-word and report check, the member-count check, the usage line) becomes Python with the same exit codes. The usage text and the `fail()` message prefix name `simplify-proof.py` instead of `simplify-proof.sh`. The `simplify-proof: <branch> <kind> <value>` line the script reads is a report format, not a file name, and stays. The script runs `git` as a subprocess, never by import of another script.

**3. Callers and text naming `simplify-proof.sh`.** Searched `scripts/`, `bot/`, `hooks/`, `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, the README, CLAUDE.md, and `tests/` (excluding frozen `migrations/*`, where none was found). Sites at the base, as a rule plus examples: every mention of `simplify-proof.sh` becomes `simplify-proof.py` (new file).
- Prompts: `agents/simplify.md` (Report: the sentence pointing at the script's header, which the proof-line forms follow); `commands/upgrade.md` (the allow-rule check list bullet for `simplify-proof.sh`: the line stays in the list, now naming `.py`).
- Other scripts' text: `scripts/gate.py` module docstring (its `simplified` step description). The call line at `gate.py`'s `simplified` function goes through `script_cmd` after ENG-265, so no call edit is needed here. Per the owner's decision (design, "Script names in other scripts' output"), a line that names this script changes to the `.py` name, and every parser of such a line accepts both forms. At the base the search found no code that parses text naming `simplify-proof.sh`: `gate.py` shows the script's last stderr line only in a needs-you text. The implementer re-runs the search and lists each reader found.
- Shell callers: none at the base (no `scripts/*.sh` calls it).
- Tests: `tests/acceptance/test_simplify_proof.py` switches to `scripts/simplify-proof.py` (new file): `SCRIPT`, `header_exits` (it splits the file at `set -euo`, which the `.py` does not hold, so it reads the module docstring's `Exits:` line instead), and `SimplifyProofAllowTest`, which asserts the allow rule for the script; it asserts the `python3` rule form that the `allow` table emits (ENG-267) and, since the `.sh` is gone after this PR, no `.sh` rule for it. `test_gate.py` runs the real script through `gate.py` and names it only in proof lines, so it needs no edit unless the implementer's search finds one. A test that pins the old header splitting is edited, not skipped.
- Left as is: the `allow` table (ENG-267 emits both forms) and `migrations/*`.

**4. Delete `scripts/simplify-proof.sh`.** The model's `origin.commit` is the PR base tip, which the reviewer checks.

**5. Docs and comments made untrue.** No `docs/`, README, CLAUDE.md, or `templates/` site names the script at the base (searched). The sites are those in item 3.

**Out of scope:** `migrations/*.sh` and `.md` (frozen); the `allow` table; changing any behavior of the script (a bug the model exposes goes to BACKLOG.md as a `[follow-up]` item); the `batch-risk` port (ENG-299), which edits the same `gate.py` docstring paragraph.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `tests/acceptance/models/simplify-proof.json` loads without `ModelError`, every exit the header documents is used, and `test_simplify_proof_model.py` passes on both impls (the archived `.sh` at `origin.commit` and the live `.py`) for every transition. A mutation of `simplify-proof.py` that changes a documented exit code, drops the `verdict` line, or prints `rerun` for a member that only needs a rebase fails a model test.
- [ ] Exits, stdout, and stderr of every case in the existing `test_simplify_proof.py` (range from the lowest missing member, `commit` proofs checked against git, `no-change` needing `/simplify`, empty-value proofs, the relaunch run stopping, every usage error exiting with the header's error code) pass against `simplify-proof.py` with their assertions kept apart from the path and name change.
- [ ] A `commit` proof whose SHA is not an ancestor of the member's branch does not count, while the same SHA on the branch does: a test fails if the proof is accepted by presence alone.
- [ ] Usage and error messages name `simplify-proof.py`, and none names `simplify-proof.sh`: a test of a usage error reads stderr.
- [ ] `test_simplify_proof.py`'s allow test passes against the `allow` table: the `python3 <scripts>/simplify-proof.py *` rule is emitted and written to the settings file, and no rule for the deleted `.sh` is.
- [ ] `gate.py`'s Batch gate path runs the `.py`: `test_gate.py`'s simplify-proof cases (first run pass, missing proof leading to the relaunch, stop) pass with no `simplify-proof.sh` in the plugin root.
- [ ] `test_allow_coverage.py` and `test_load_budget.py` pass. The prompt text of `agents/simplify.md` and `commands/upgrade.md` calls the script `simplify-proof.py` everywhere (prompt wording no test runs; review reads both).
- [ ] The module docstring of `simplify-proof.py` equals the header of the archived `simplify-proof.sh` at `origin.commit` with each `simplify-proof.sh` changed to `simplify-proof.py`: a test extracts both and compares them, and fails when a line of the header is dropped or reworded.
- [ ] `python3 -m py_compile scripts/simplify-proof.py` passes, and the full acceptance suite (`scripts/test-parallel.sh`) and the model test pass.
- [ ] The implementer's report lists every test it edits and every reader it found of a line that names the script.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-300-review-4.md; passed tips: none; bounced tip: bb87e5f0a7e9722cae973af254e6e9d52bbb6f27

### Required fixes
- [ ] tests/acceptance/models/simplify-proof.json:39 - In a new implementer report, add a Mutation checks row per model transition, first cell `model <transition id>`, giving the break and the failing generated test from an actual run. Cover at least `gap-top-relaunch` and `stray-relaunch` (break: `scripts/simplify-proof.py:108` `return 4` -> `return 3`), and `no-arguments`, `no-report`, `empty-report`, `no-members`, `partial-member` (break: `scripts/simplify-proof.py:45` `sys.exit(2)` -> `sys.exit(1)`). No code change expected.
