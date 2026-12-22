# ENG-288 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-288-port-serve.md

Summary: "Port serve.sh to serve.py with its state-machine model". Feature, M7, scripts, risk standard (serve is not a REPO.md criticalPaths entry and no strongModelTriggers item applies), ~70 LOC. Depends on ENG-264, 266, 268, 287. Scope: the `serve` model (`kind` loop, exits 0/1/2) and model test on the live `.sh` first; teardown that kills the process group and asserts it is gone; `serve.py` with the header verbatim (`.sh` changed to `.py`); callers switched; `serve.sh` deleted. The three Python-versus-shell traps are written into Scope and the criteria: poll the child instead of `kill -0` (an unreaped zombie looks alive), group kill on stop, and no inherited pipes.

Caller search: no shell script calls `serve.sh`, there is no Python caller, and no parser reads a line that names it. Prompt call sites are `agents/review.md`, `references/common.md`, `commands/init.md` and `commands/manage.md`. Test sites are `test_serve.py` and `test_allow_coverage.py`. `scripts/allow.py` has a docstring mention. `docs/` and `templates/` hold none. `commands/upgrade.md` has no serve line in its allow-check list. Q1 therefore has no effect on this ticket.

Diagrams: none (the no-diagram sentence).

Open questions: none.

Lint (ticket-lint --graph --spec): no errors.
- Warnings that stand:
  - `path ... does not exist at origin/main` is for new or foundation-ticket files (`serve.py`, `run-command.py`, `allow.py`, `design/M7.md`).
  - `Depends on ENG-268/ENG-287 has no graph row` is because those tickets are being written in parallel.
  - `sibling-overlap` with ENG-267 (`allow.py`, `test_allow_coverage.py`, prompt hubs): ENG-267 is an ancestor of ENG-268, so it is already ordered before this ticket. The plan lists these files as hub conflicts, and the rebase agent resolves them.
  - Overlap with ENG-282 is only the word `README.md` and `origin/main`.

Overlap with other tickets: none that this ticket throws away. Scratch checkouts: none made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-288-port-serve.md
risk: standard
questions: 0
