# ENG-270 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-270-retire-wrappers.md

Summary: "Retire the next.sh and design-ahead.sh wrappers", Feature, M7, component scripts, risk standard
(no criticalPaths file; none of the strongModelTriggers applies; 40 LOC of logic). Depends on ENG-264,
ENG-266, ENG-268. It adds two models and model tests (`next`, `design-ahead`, origin = the wrapper at the PR
base), changes the `.py` docstrings, `USAGE`, and message prefixes to the `.py` name, and switches every
caller (prompts, the `commands/upgrade.md` allow-check list, drive-loop's call line and ENG-266's existence
list, merge-message, pr, tests). It deletes both wrappers. Owner answer Q1 is applied: the drive-loop
`not run` / `skipped` / `stopped` lines, the merge-message and pr `next.sh` failure texts, the stale-body
`unsaved` line, and run-pass's no-path error name `next.py`. `drive-end.py` `NOT_RUN` is the only parser
found at the base, and it accepts both forms. Criteria cover the models on both impls, the deletion, the
drive-loop existence-list entry (a stale `next.sh` entry would end every loop), both-form classification,
the shell callers' stubbed calls, the messages, prompt-site wording, and unchanged pre-existing tests.

Diagrams: none (single-component, no core-loop change).

Open questions: none.

Overlaps and lint:
- `ticket-lint --graph` warns `sibling-overlap` with ENG-267 (`commands/manage.md`, `commands/upgrade.md`,
  `scripts/drive-loop.sh`, `test_allow_coverage.py`, `test_drive_loop.py`, `test_merge_message.py`). ENG-268
  depends on ENG-267 and this ticket depends on ENG-268, so the order is already forced. The warning stands.
  The manage.md, upgrade.md, and allow_coverage edits are hub-file conflicts the rebase agent resolves.
- It also warns of an overlap with ENG-282 on `README.md`. I removed the README token from Scope; the search
  found no README match.
- `depends: ENG-268 has no graph row`: expected, since that ticket is being written in parallel.
- The planner's note that the "stale-body heredoc" and drive-loop lines wait on Q1 is resolved by the owner
  answer, and both are folded in.

Ticket-lint: no errors after fixing the Invariants field and naming the new files.

Scratch checkouts: none made. Read via `git show origin/main` at 42dbe68.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-270-retire-wrappers.md
risk: standard
questions: 0
