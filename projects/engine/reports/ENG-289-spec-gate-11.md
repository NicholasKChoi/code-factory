# ENG-289 spec-gate report 11

Read at `origin/main` (fetched). No scratch checkout made. `ticket-lint.py`: 0 errors. Warnings: `sibling-overlap` (ENG-276, 279, 281, 283 to 286, and others), which are name-change edits in different regions of shared prompts and hub tests, so they can run in parallel; `review-only` (criteria 81, 87) and `code-search` (83, 88), which also carry test-backed parts (`test_allow_coverage.py`, `test_load_budget.py`, per-script message tests) and were accepted in earlier gates.

Re-spec 3 closes the gap in report 9. On merge now has the `; `-separated item "CONTEXT.md Key surfaces: name `scripts/lock.py` as the manager lock-file writer". `$FACTORY_DIR/CONTEXT.md` line 33 ("Manager lock files written by `scripts/lock.sh`") is the only CONTEXT.md mention of `lock.sh`, and the item covers it. The field is `; `-separated items with no prose after.

Checked and fine (unchanged since report 6, and re-spec 3 changes only On merge): grounded scope, testable criteria, open questions (none), invariants, contracts, dependencies and size, diagram, decisions, risk (`high`), docs, input validation, no throwaway work, unverified assumptions. Each hotspot has a failing test: the mutex primitive and file (77), the `--wait` attempt rule (76), the realpath hash (78), the unusable-mutex exit (79), the deleted file (85).

Notes (non-blocking):
- `bot/run.py` `lock_sh` and `test_discord.py` `LOCK_SH` names may stay.
- `run-pass.py`'s `<name> exit N` text for a `lock` call is never printed (implementer report 7), so that edit has no observable effect. Harmless.

## Verdict
verdict: READY
