# ENG-290 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-290-port-agent-phase.md`

Summary: "Port agent-phase.sh to agent-phase.py", Feature, M7, component scripts, Risk standard (not a criticalPaths file; no strongModelTriggers hit), about 40 LOC. Depends on ENG-264, ENG-266, ENG-268, ENG-289, as given. It covers the model (states over the lock holder, inputs over the env and stdin payload, always exit 0), the `.py` (the `.sh` heredoc moved into the module, `lock phase` called through `script_cmd`, any failure ends in exit 0 with no output, including a non-`ValueError` JSON failure), and callers. The only callers are drive-loop.sh header and comment text and the tests (`test_agent_phase.py`, `test_drive_loop.py` `session_hooks`). Nothing else in `docs/`, prompts, bot, hooks, or templates names it, and no output line or parser names it. The criteria are tests on both impls, plus mutations and the plugin-root case with no `.sh`.

Diagram: one flowchart (drive-loop to hook to agent-phase.py to lock.py). Crosses components, not a loop change.

Open questions: none.

Overlaps: none that delete or replace this ticket's work. `ticket-lint --graph` gave `sibling-overlap` warnings against ENG-270..288 and ENG-307. They name `commands/upgrade.md` and `test_allow_coverage.py` (hub-style, resolved by the rebase agent per the plan), and `scripts/drive-loop.sh` and `tests/acceptance/test_drive_loop.py`. For `test_drive_loop.py`, ENG-271 (and the later guard port ENG-292) edit the same `session_hooks` helper. Each ticket changes only its own guard's expected command, so the conflict is a mechanical one-line merge. I left `Depends on` as the manager gave it rather than serialize the guard ports. The `drive-loop.sh` overlap is header comments only. The two `review-only` warnings are the docstring and doc-wording criteria, which are prose and review-checked.

Lint: no errors. A `low` self-check does not apply (Risk standard).

Scratch checkouts: none made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-290-port-agent-phase.md
risk: standard
questions: 0
