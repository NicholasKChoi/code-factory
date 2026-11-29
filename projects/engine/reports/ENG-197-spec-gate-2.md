# ENG-197 spec gate (2)

ticket-lint: no errors or warnings. code-repo.sh printed /home/choin/git/code-factory; base origin/main.

Checks:
- Grounded: `scripts/state-version.sh` (number parse `[0-9][0-9][0-9]-*`, `10#`), `templates/REPO.md` line 9 `stateVersion: 12`, `.github/workflows/ci.yml` `check` job and lint step, `tests/acceptance/test_state_version.py` scratch-plugin layout, and `commands/upgrade.md` Writing a migration all exist as described. migrations/ holds 001-012 contiguous and unique, so the "repo's own tree exits 0" criterion holds at the base.
- Criteria are observable by tests; none pins a stale list or quotes a code name. No existing test depends on the change (no test pins ci.yml or the scripts list).
- Docs: only `commands/upgrade.md` states the numbering rule (grep of docs/, README.md, commands/ found no other); it is in Scope.
- Invariants, risk (standard, no critical path touched), size (~45 LOC), On merge `none`, and open questions (none) are fine.
- Rule exceptions: none added.

Notes:
- Type Bug with Milestone none adds a new CI check; acceptable as a corrected process defect.

## Verdict
verdict: READY
