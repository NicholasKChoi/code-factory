# ENG-002 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-002-acceptance-cases-lock-graph-discovery.md
Lint: ticket-lint.py printed no errors.

Summary: "Add acceptance cases for lock, graph, and discovery scripts". Type Chore, Milestone M1, component scripts, risk standard, depends on ENG-001, about 350 test lines and no business logic. It adds `tests/acceptance/test_lock.py`, `test_graph.py`, and `test_discovery.py` on ENG-001's fixture, plus a CHANGELOG entry. Scope pins today's behavior from each script's usage header and states that no script changes. A case where a script contradicts its header is recorded as a BACKLOG candidate and marked `expectedFailure`, not fixed. Criteria cover the full design coverage rows with the reversal-sensitive cases named (HELD vs lapsed lease, `--force`, non-holder `phase`, drive-pass release, archive with a live dependent, `docs` SHA rule, `standalone` with failing `gh`), preconditions before each mutation, no change outside `tests/` and `CHANGELOG.md`, and pre-existing tests keeping their assertions.

On merge: REPO.md `exemplars` adds `tests/acceptance/test_lock.py`.

Diagrams: none (no diagram required).

Open questions: none.

Overlap: none with ENG-001 (its out-of-scope list names these three files). It can run in parallel with the checkout tickets.

Notes:
- Ticket relies on ENG-001's end-state fixture names; ENG-001 is not integrated, so the implementer reads it at ENG-001's branch tip.
- Read the three scripts at base `d0b15a2`. For the lapsed-lease case, a test can write a lock file with an old `renewedEpoch` (path is `manager-<sha1 of realpath PROJECT_DIR>[:16].json`) or use `CODE_FACTORY_LOCK_LEASE`; left to the implementer.
- `discovery.sh due` runs `git fetch origin <base>` first, which works against the fixture's bare origin, so no network is involved.
- No criterion names a search or mutation command, so nothing was run. `README.md` and `docs/guide.md` mention acceptance only as a pipeline gate, no stale statement.
