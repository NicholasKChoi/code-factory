# ENG-299: Port batch-risk.sh to batch-risk.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (the statements naming the script change in `agents/`, `commands/`, `references/`); Plugin paths stay portable (no prompt call line changes, and none loses `${CLAUDE_PLUGIN_ROOT}`); State upgrades are never skipped (Paths include `migrations/**`; none is edited); No owner answer is lost (Paths `bot/**`; no bot code changes); Merging stays gated (Paths include `scripts/**`; the script reads no file and calls nothing, and no caller edit opens or merges a PR)
- **Unverified assumptions**: `python3` finds its arguments as given for any leading-dash word such as `-h` or `--help` (a hand-parsed `sys.argv[1:]` never treats them as options); the `sh` impl of the model runs the pinned `.sh` from `Scratch.old_scripts`, which needs no sibling script
- **LOC estimate**: 50 (`scripts/batch-risk.py` about 40 lines of logic; about 10 lines of message and docstring edits in `gate.py`, `run-pass.py`, `model.py`, and one comment in `simplify-proof.sh`; models, tests, and prompt edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268
- **On merge**: none
- **Source**: `design/M7.md` Behavior rules "port of `<name>`", Contracts "Script names in other scripts' output", criteria M7.1, M7.2, M7.6; `plans/M7.md` row AI and the port recipe

## Context

`scripts/batch-risk.sh` decides the batch gate's risk-keyed steps (batch risk, the tech-lead model, whether simplify runs, which members are trimmed) from the members' risk words, with one stdout block and no file or command. Its only callers are `scripts/gate.py` (batch gate) and `scripts/run-pass.py` (the fast path), both Python and both reaching it through the resolver after ENG-265; the rest of its mentions are prompt and docstring text. Risk stays `standard` (planner's call, confirmed): it is no `criticalPaths` entry, and the logic is about 40 lines with one small decision table.

## Scope

Follow the milestone design's port recipe in its order: model and model test first (passing on the live `.sh`), then the `.py`, then every caller, then delete the `.sh`. Names are the design's: `ModelCase`, `load_model`, `tests/acceptance/models/<name>.json`.

1. **Model** (both files new). `tests/acceptance/models/batch-risk.json` (`kind` `one-shot`, `origin.path` `scripts/batch-risk.sh`, `origin.commit` the PR's base tip, `exits` `0` and `2`) and `tests/acceptance/test_batch_risk_model.py`, a `ModelCase` subclass. The script reads no state, so the model has one state; the meaning is in the inputs and transitions (state and input ids are the implementer's). The model records the `.sh` behavior as it is. Cases it must cover, each as an input with its own transition:
   - every member low: batch `low`, tech-lead `sonnet`, simplify `none`, every member `skip`;
   - a standard member with low ones: batch `standard`, same model and simplify as low;
   - a high member at the bottom, the middle, and the top: batch `high`, tech-lead `opus`, simplify `run`, only the high member `trim`, and the `member:` lines in input order;
   - an unknown risk word (a typo, a different case such as `High`, the empty string): counted as high for that member, exactly one stderr warning line naming the branch and the word, exit 0, stdout as for a high member;
   - no arguments and an odd argument count: exit 2, nothing on stdout, a `usage: {script} ` line on stderr;
   - a branch argument that starts with a dash (`-h`, `--help`): taken as a branch name like any other, never as an option, with exit 0 (the `.sh` does this; a port that parses options would differ);
   - a run leaves no file behind in the working directory (a predicate on the scratch tree, since the header says it reads no file and calls nothing).
2. **Port** (new file). `scripts/batch-risk.py`: `#!/usr/bin/env python3`, stdlib only, hand-parsed `sys.argv[1:]` (no `argparse`, which would swallow a leading-dash branch and change the usage exit), module docstring is the old header with `batch-risk.sh` changed to `batch-risk.py` (usage line and the Usage text included). Arguments, the stdout block and its line order, the stderr warning for an unknown word (its message names the `.py`), exit 0 and 2, and the rule that a `usage:` exit prints nothing on stdout stay as the model records.
3. **Callers and mentions.**
   - Python callers: `scripts/gate.py` (the batch-risk call in the batch gate) and `scripts/run-pass.py` (`fast_path`) already call through the resolver after ENG-265. Verify that at the base; if either still names the file literally, switch it to the resolver. No other script calls it (a grep of `scripts/`, `bot/`, `hooks/`, `migrations/` found none).
   - Messages that name the script, changed to the `.py` name per the owner's answer: in `gate.py` the two `issue:` strings (`batch-risk.sh: ...`, `batch-risk.sh exit N: ...`), and in `run-pass.py` the two fast-path reason strings (`batch-risk.sh exit N`, `batch-risk.sh printed no tech-lead model`). The grep for a reader of these lines found none in `scripts/`, `bot/`, `tests/`; the implementer repeats it before the change and, if it finds a parser, makes it accept both the `.sh` and the `.py` form.
   - Docstring and comment mentions, as a rule (every file that names `batch-risk.sh` outside the migrations, found by the search): docstrings in `scripts/gate.py`, `scripts/run-pass.py`, and `scripts/model.py`; the header comment of `scripts/simplify-proof.sh` (still shell, so only the comment changes, no code); and the `allow` table needs no edit (ENG-267 emits both forms).
   - Prompts and docs (the search found these statements; the rule is every statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, and `README.md` that names the script): `agents/simplify.md`, `commands/manage.md` (Mode: next, tech-lead's risk line), `references/manage/prs.md`, and the `batch-risk.sh` entry in `commands/upgrade.md`'s allow-rule check list. No prompt holds a `bash .../batch-risk.sh` call line, so no call line changes.
   - New gate tests (respec 1), in `tests/acceptance/test_gate.py` (`StartTest`, using `GateCase`'s fixtures; none of its tests makes `batch-risk` exit non-zero or warn today): one case with a stub `batch-risk.py` in a plugin copy that exits non-zero, asserting the gate's `issue:` line names `batch-risk.py` and the exit code, that the batch risk is `high` with simplify run, and that every member is launched as `trim`; one case with a member whose risk word is unknown (real script), asserting the warning `issue:` line names `batch-risk.py`. The fast path's two reason strings are covered by the edited `test_run_pass.py` `test_batch_risk_fails` (exit-code reason) and, for the no-model reason, one new case in the same file with a stub that exits 0 and prints no `tech-lead:` line.
   - Tests, as a rule: every test that names `batch-risk.sh` as a file, a stub, or text changes to the `.py`. Found, as examples: `tests/acceptance/test_batch_risk.py` (`SCRIPT` and the `usage: batch-risk.sh` assertion); `tests/acceptance/test_run_pass.py` `test_batch_risk_fails`, whose fake plugin stub becomes a failing `.py` stub and whose expected handoff text names the `.py`. The synthetic strings inside `tests/acceptance/test_allow_coverage.py`'s lint tests stay as they are.
4. **Delete** `scripts/batch-risk.sh`. The `allow` table needs no edit.

**Out of scope:** `migrations/*.sh` and `migrations/*.md` (frozen); the `allow` table; changing the decision rules or the stdout format; any caller outside the files named above; porting `simplify-proof.sh` (a separate ticket replaces that whole file).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The model passes for the `sh` impl on the live `.sh` before the `.py` is added, and for both impls after; it covers each case in Scope item 1 and loads without `ModelError`. `origin.commit` is the PR's base tip.
- [ ] For each of the three batch ranks, a model case fixes the whole output: a batch risk `high` with simplify `run` and `opus` appears only when a member is `high` or has an unknown word, and a test fails under a port that trims every member or none, or that reorders the `member:` lines.
- [ ] An unknown risk word (typo, `High`, empty) is counted as high for that member and prints exactly one stderr line naming the branch and the word, exit 0; a test fails under a port that exits non-zero for it, prints no warning, or prints one per member.
- [ ] A branch named `-h` or `--help` is reported as a member with exit 0, not as usage or help; a test fails under a port that parses options.
- [ ] No arguments, and an odd argument count, exit 2 with empty stdout and a usage line naming `batch-risk.py` on stderr.
- [ ] The missing-model check of ENG-264 passes with `scripts/batch-risk.sh` gone, and a test asserts `scripts/batch-risk.sh` does not exist while `scripts/batch-risk.py` does.
- [ ] `scripts/batch-risk.py` starts with `#!/usr/bin/env python3`; its docstring names `batch-risk.py` and no `.sh`; a test runs `python3 scripts/batch-risk.py` successfully without the exec bit.
- [ ] With `scripts/batch-risk.sh` absent, the batch gate (`gate.py start`) and the fast path (`run-pass.py`) still get the batch risk from the script: an existing test of each (a `StartTest` case that reaches the batch risk, and a `test_run_pass.py` fast-path case that succeeds) passes with the `.sh` deleted. The implementer lists which test covers which caller in the report. (respec 1)
- [ ] When `batch-risk` exits non-zero, the gate's `issue:` line names `batch-risk.py` and the exit code and the gate treats every member as high (batch risk `high`, simplify run, every member trimmed); a new `test_gate.py` case fails at the base, whose line names the `.sh`. An unknown risk word makes the gate's warning `issue:` name `batch-risk.py`, covered by a second new case. The fast path's exit-code reason and no-model reason each name `batch-risk.py`, covered by `test_run_pass.py` cases. No reader of these lines in `scripts/`, `bot/`, or `tests/` fails on the new name. (respec 1)
- [ ] No statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, or `README.md` names `batch-risk.sh`, and the `commands/upgrade.md` allow-check list names `batch-risk.py`. (review-checked text)
- [ ] Every other pre-existing test keeps its assertions; the edits are the file-name, stub, and message changes in Scope item 3, plus the new cases it lists. (respec 1) `test_load_budget.py`, `test_allow_coverage.py`, and `commands.lint` pass, and `bash -n` and `shellcheck -S warning` pass on `scripts/simplify-proof.sh`.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: the gate's and fast path's `batch-risk.py` message names had no test, and criterion 55 required a test that fails on a literal `.sh` call although callers use the resolver.
- Changed: Scope item 3 adds new `test_gate.py` and `test_run_pass.py` cases; criteria 55, 56, 58 reworded. Parallel with ENG-269 and ENG-270 is fine: they edit different lines (one script name each) in the shared files, at worst a rebase conflict.
- Stands: model, port, caller, and prose scope unchanged; no branch exists.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-299-review-6.md; passed tips: none; bounced tip: 7b8d310a5b221544ef4fc6dd13254709f4faa8b2

### Required fixes
- [ ] tests/acceptance/test_batch_risk.py:83 - Before the run, add `self.assertFalse(os.stat(path).st_mode & 0o111, "scripts/batch-risk.py has an exec bit")`, so the "without the exec bit" claim is asserted. It fails when `scripts/batch-risk.py` gets the exec bit (`chmod 0755` / `git update-index --chmod=+x`: `st_mode & 0o111` goes from `0` to `0o111`). Record that break, with the new line as its failing line, in the claim row for "without the exec bit".
