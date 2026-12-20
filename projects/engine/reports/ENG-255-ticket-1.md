# ENG-255 ticket report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-255-model-gate-skip-runlog-scripts.md` (Feature, M6, component scripts, Risk high, LOC 320, Depends on ENG-246, On merge none, 0 open questions).

Branch to use: `eng-255-model-gate-skip-runlog` (the ticket has no branch field; the manager records it).

## Summary

Adds `scripts/model.py`, `scripts/gate-skip.py`, and `scripts/runlog.py` (stdlib CLIs that are also importable), moved from and shared with `scripts/run-pass.py`. `commands/manage.md` Gate order skip list, Risk and model choice, the Lean, Owner answers, and Re-spec route model lines, and Run log become one call each plus a pointer to the script header. Criteria cover each table cell, the flags and their exit 2 cases, every `models` override form, each gate-skip reason in its fixed order, never-skip precedence, fail-toward-run cases, run log resume and no-clobber, and the driver following the full skip list.

Type: the manager offered Feature or Chore. I wrote Feature, because the driver's acceptance-test decision changes. Today it skips every `low` or Chore task. After the ticket, a `low` or Chore task whose diff adds a spec, or whose criteria call for one, runs acceptance-test. A task with no harness, a docs-only diff, a unit-tests-only diff, or a harness-only diff now skips at any risk. Risk is `high`: the LOC is over 250 and the ticket changes a gate decision.

DQ8 is settled with its default (fail toward `run`). The default left two rules open, so I fixed them in Scope:
- `criteria`: an Acceptance criteria item names a path matching the spec pattern, or the phrase `acceptance test` or `acceptance spec`.
- `unit-tests-only`: a changed path counts as a unit test by a filename or directory rule given in Scope.

I also fixed the rule order. `no-harness` comes first (nothing to run). Then come the never-skip rules `spec-added` and `criteria`. Then `low`, `chore`, `docs-only`, `unit-tests-only`, `harness`, and `default`. A mixed or empty diff falls to `default`, which runs.

## Choices the manager should check

- S4 is kept: `run-pass.py` creates a fresh log, and only `runlog.py open` resumes. Resume looks only at the newest log by name (`state.run_logs`). It is not the newest-by-mtime or any-log-without-`ended` rule. An `ended` line is either `ended ...` or `HH:MM ended`.
- A flag that does not apply to the agent (`--respec` on a non-ticket agent, `--text-delta` or `--bounce` on a wrong agent) is exit 2. This is my call; the design does not say.
- When the driver's gate-skip call errors, the driver logs an `issue:` line and launches acceptance-test (fail toward run). This is also my call; the design does not say.
- The driver's existing skip log line `skipped (low risk)` changes to `skipped (<reason>)`, so `test_run_pass.py` `test_skips` takes a new expected line. The fixture's scratch REPO.md has no `acceptanceHarness`, so run-pass cases that launch acceptance-test must pin one in setup, or they hit `no-harness`. Scope states both as rules for existing tests, and the implementer lists every test it edits.
- Docs-only is `.md` or `docs/` per the DQ8 default, so a prompt `.md` change counts as docs. I kept the default.
- Left alone: `commands/manage.md` Rework in place's text-only-rework acceptance skip (another rule, owned by ENG-254's section), the research model, and the simplify and Batch gate model sentences.
- `templates/REPO.md` `models:` comment points at the heading "Risk and model choice". The ticket keeps that heading name so no template edit or migration is needed. This is why Invariants names "State upgrades are never skipped".
- No `On merge` entry. `scripts/allow.sh` rules for the three scripts come from ENG-246.

## Diagrams

None (single-component, no core control loop change).

## Overlap with other tickets

`ticket-lint --graph` prints `sibling-overlap` warnings against ENG-247 to ENG-252 and ENG-254. They are left standing, with Depends on ENG-246 only, as you instructed.
- **`commands/manage.md` and `docs/guide.md`**: hub files with no dependsOn. ENG-255 edits only its own sections, which the plan's ownership table assigns to H.
- **Rest of the warnings**: `scripts/allow.sh`, `test_allow_coverage.py`, and `scripts/state.py` are named in other tickets' Scope but not edited by ENG-255 (it only reads them).
- **`scripts/run-pass.py` and `tests/acceptance/test_run_pass.py` (real code overlap with ENG-254, rework.py)**: ENG-254 moves the Rework helpers and `bounce()` and edits the "Driver-written Rework" header paragraph. ENG-255 edits `choose_model` and its helpers, `create_log`, `acceptance_launch`, and the Models, Run log, and stage-3 skip header text. The regions are separate, so a textual conflict is unlikely. ENG-248 and ENG-249 also name `run-pass.py`. By the "same file counts" rule, you may want ENG-255 to depend on ENG-254 (and the others); your call.

## Self-check / lint

Risk is high, so spec-gate runs; no self-check list. Searches done: tests pinning `choose_model`, `create_log`, and the skip log line (`test_run_pass.py`), `docs/guide.md`, `agents/`, `pipelines/`, `references/`, `templates/`, and `scripts/` for the model, skip, and run log rules. `ticket-lint.py --graph --spec` against origin/main (c04359b): 0 errors; only the `sibling-overlap` warnings above. No scratch checkout made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-255-model-gate-skip-runlog-scripts.md
risk: high
questions: 0
