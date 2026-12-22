# ENG-309 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-309-port-drive-loop.md`

## Summary

"Port drive-loop.sh to drive-loop.py (the last port)", Feature, M7, component scripts, risk high, about 700 business-logic lines in `scripts/drive-loop.py`. It stays one ticket as one unit a split would tear (one state machine, one model). Depends on ENG-264, 265, 266, 267, 268, 269, 270, 271, 289, 290, 291, 292, 293, 307, 308. The extras beyond your list (265, 267, 271, 290, 291, 292) each edit text or lines of `drive-loop.sh` that the ticket ports. `ticket-lint --graph` named no unknown dependency (ENG-308 is accepted even though it is not in the graph). It covers:

- the port recipe: the model's `origin.commit` reset to the PR base, the `.py` with the old header and `.py` names, callers and text, deleting the `.sh`
- compatibility of the project flock and the state file names with the old `.sh` and `bot/intake.py`: a mixed old-`.sh` and `.py` test, a drive request found by `intake.drive_request_path`
- the lock renewer, signals and teardown, per-session guard hooks, the `plugin-updated` end, and the self-restart through `script_cmd`
- no dependence on the shell or on `date`, `sleep`, `flock`, `sha1sum` and the like
- Q1: every message naming another script becomes the `.py` name and every parser accepts both, with a search for readers
- Q2: `plugin-updated` ends like a yield, with a drive request

## Findings you should know

- **Test time seam (design gap).** `test_drive_loop.py` shadows `date`, `sleep`, `flock`, `mv`, and `ln` on the loop's `PATH` (`FROZEN_DATE`, `SLEEP_SHIM`, the answer-during-end flock stub, `WRITE_SHIM`). A Python loop calls none of them, so those shims stop working. I did not add a production env var. Scope item 3 has the tests run the loop through a launcher in ENG-307's shared stub helper module. The launcher patches `time`, `os.link`, `os.replace`, and `fcntl.flock` and then calls `runpy.run_path`. The port calls those through the module. A criterion checks the seam is exercised. The implementer may find a test whose setup must change (a re-exec restart is a fresh process the patches do not reach), and the report must list each. If you prefer a production seam, say so before the ticket is picked up.
- **`limit_reset` and `date -d`.** The shell accepted any GNU `date -d` form. The ticket keeps the forms the model and `test_drive_loop.py` use, and has the implementer record any other form lost in the report and BACKLOG.md.
- **ENG-307's coverage wording.** It lists `code-repo` missing at loop start as a `plugin-updated` case. The `.sh` calls `code-repo` before the check, so it fails earlier under `set -e`. The model records what the `.sh` does and the port keeps it. This is ENG-307's to reconcile, not this ticket's.
- **Parsers.** The only reader of a script name in the loop's log that I found is `drive-end.py` `NOT_RUN`, and ENG-270 already makes it accept both forms. The ticket has the implementer re-run the search and list each reader found. `bot/` parses none.

## Diagrams

A flowchart in read, act, record phases (a core control loop).

## Lint

`ticket-lint --graph ... --spec` prints one warning: LOC 700 is above 400. It stands because the LOC estimate says why it is one unit, per the plan (AQ2 is sized at the ceiling). Lint reports no errors.

## Open questions

none (`questions: 0`).

## Overlap with existing tickets

No work is thrown away. ENG-266, 267, 269, 270, 289 to 293, and 293 edit `drive-loop.sh` lines that this ticket replaces whole, so the dependencies are set. ENG-308 (CI and lint) runs before this one, as the plan says. No sibling-overlap warning is standing.

## Scratch

No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-309-port-drive-loop.md
risk: high
questions: 0
