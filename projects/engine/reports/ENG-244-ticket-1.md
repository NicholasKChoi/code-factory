# ENG-244 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-244-drive-end-lock-status-once-per-project.md

Summary: Bug, component scripts, Milestone none, Priority low, Risk standard, about 40 LOC, no dependencies. `scripts/drive-end.py` `live_locks` gets a timeout (TimeoutExpired becomes a DriveEndError, exit 1). `summarize` takes an optional shared lock reader, so one project's sweep reads `lock.sh status` at most once, and only when a log needs it. `bot/run.py` `drive_end_sweep` creates one reader per project pass. `drive_stopped` in the footer path reads the lock once instead of twice. Seven criteria: hung lock, one call per sweep, a failed read is not cached as "no locks", the read does not outlive its sweep, footer once, old behavior unchanged without the argument, docs.

Diagrams: none (single-component).
Open questions: none.
Overlap: none found with open tickets.
Lint: one `review-only` warning, on the docs criterion. It stands because it covers docs text that no test can run.
Docs line: `docs/guide.md`, so no proposed docs item.
Invariants named: "No owner answer is lost" and "Merging stays gated".
Caveat: the timeout value is left to the implementer. A `lock.sh` `flock` grandchild may outlive the kill; this is listed under Unverified assumptions.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-244-drive-end-lock-status-once-per-project.md
risk: standard
questions: 0
