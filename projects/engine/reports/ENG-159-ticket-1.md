# ENG-159 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-159-run-pass-take-lock-owner.md

Summary: Bug, scripts, risk low, ~10 LOC, Depends on ENG-152 (scripts/run-pass.py is absent from origin/main; read at origin/eng-152-run-pass-fast-path). Cause: `take_lock` falls back to `CLAUDE_CODE_SESSION_ID` as lock owner, so a hand run inside a managing session re-acquires and then releases the session's own lock. Fix: drop that fallback (owner is `CODE_FACTORY_LOCK_OWNER`, else `run-pass-<pid>`), so a held session lock makes the pass refuse. Fix the header's Owner sentence, add CHANGELOG entry. Criteria: refusal with session lock intact (fails at base), own-owner run leaves no lock, explicit owner / DRIVE_PASS / dry-run unchanged.

Diagrams: none (single-component).
Open questions: none. Design choice made: refuse rather than share the session's lock (alternative: keep session id and skip release when already held; not chosen, simpler and safer).
Overlap: none with open tickets (ENG-153/154 touch other parts of the driver; ENG-154 should land after this).
Lint: ticket-lint with --spec passes. Self-check items: 1 ok, 2 ok (searched acceptance tests: only fixture default session id, holds no lock), 3 ok, 4 ok (Merging stays gated), 5 n/a, 6 ok, 7 n/a, 8 ok, 9 ok, 10 ok (lock.sh not touched), 11 ok (only header comment; no docs on main), 12 n/a, 13 ok, 14 ok, 15 ok, 17 n/a.

## Proposed docs item

Title: `Document the run-pass.py lock owner rule`. Code: `scripts/run-pass.py:take_lock` and `release_lock` (once on main). Claim to add: the pass takes the project lock under `CODE_FACTORY_LOCK_OWNER` or its own `run-pass-<pid>` id, never the session's id, and is refused when a session holds the lock. Low value; the module header already states it, so the owner may drop it.
