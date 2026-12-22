# ENG-289 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-289-port-lock.md`

Summary: "Port lock.sh to lock.py", component scripts, Feature, M7, risk high (REPO.md `criticalPaths` `scripts/lock.sh`), about 300 LOC of logic. Depends on ENG-264, ENG-266, ENG-268, ENG-269. The ticket follows the port recipe and has six parts:
1. The lock model and its model test, passing on the live `.sh`.
2. `lock.py`, with the same flock(2) on `manager.mutex` (`fcntl.flock`, not `lockf`). Each `--wait` attempt is a separate run of `acquire`, and `code-repo` is called through `script_cmd`.
3. Switching callers and text, with the sites listed.
4. Deleting `lock.sh`.
5. Mixed-implementation exclusion tests: the archived `lock.sh` holds the mutex, and a direct flock(2) holds it.
6. Docs and comment sites.

Criteria cover:
- model parity on both impls, with mutations for exit codes and printed lines;
- the existing `test_lock.py` suite on `lock.py`;
- the `--wait` attempt count;
- mutex exclusion, where a `lockf` or renamed-file mutation fails;
- lock, yield, and lane file-name and JSON compatibility with the archived script, including a symlinked project path;
- the unusable-mutex exit;
- `code-repo` resolution;
- messages naming `lock.py` (Q1), with both-form parsing of any reader the search finds;
- `agent-phase` and `upgrade-plan` call lines;
- the loop running with only `lock.py` present.

Diagram: a flowchart of callers to `lock.py` and the shared mutex. It is included because the change crosses components and touches a lease state machine.

Open questions: none.

Findings from the code search:
- No code parses a message that names `lock.sh`. The drive-end `NOT_RUN` parser reads `next.sh pick`, not lock. The messages in control, drive-end, design-ahead, run-pass, upgrade-plan, and the bot logs are read by people and asserted by tests. The ticket still requires the implementer to re-run the search and accept both spellings in any reader found.
- No `commands/upgrade.md` allow-check bullet names `lock.sh`, so none changes.
- After ENG-266, `drive-loop.sh` resolves `lock` per call. The plan row's "drive-loop calls and C list" therefore reduces to removing leftover `lock.sh` text or a `lock_sh` variable, and no call-line edit is needed.
- ENG-265 keeps the message text naming `lock.sh` byte-identical, so this port changes it.

Lint: no errors. Warnings:
- Four `review-only` or `code-search` warnings stand. The affected criteria are the prompt and doc wording, the `lock.py` docstring, and the implementer-report line. They are text no test can run, so they keep review-checked form.
- The `sibling-overlap` warnings against ENG-267 stand. ENG-267 (allow.py) is an ancestor through ENG-268 (the plan's E depends on D), so the order is fixed. The overlap files are the hub files (`manage.md`, `upgrade.md`, `test_allow_coverage.py`) and `drive-loop.sh`. ENG-266 is also a direct dependency.
- The `README.md` warning against ENG-282 comes from a search-list mention only; neither ticket edits README.

Overlap with other tickets: ENG-285 (babysit-start), ENG-282 (checkout model), and ENG-269 (code-repo). ENG-269 edits `lock.sh`'s code-repo call, which is why it is a dependency. ENG-289 replaces the whole file afterward.

Scratch checkouts: none created.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-289-port-lock.md
risk: high
questions: 0
