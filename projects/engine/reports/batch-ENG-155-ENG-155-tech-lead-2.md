# Tech-lead: batch ENG-155-ENG-155

## Decision

No blockers and no untested hotspots. I pushed the branch and opened a stacked draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/252, base `main`, **new**, head `785b80ad0c2ea3b9fa5227098da07b4007c1d898`

## Merge risk
**medium** - changes `commands/manage.md`'s load sequence and the `allow.sh` base rule set (public surfaces), backward-compatible: under the default `passDriver: session` no handoff file exists and `list` exits 1, and a revert undoes it (no migration, no state format change).

## Review focus
No hotspots: the decisions where a defect would do damage (retiring vs relaunching a `state` line, PR liveness before a babysit or Auto-merge, the atomic `done` rewrite) live in `driver-handoff.py` and are pinned by table tests in `tests/acceptance/test_driver_handoff.py`. The manage.md timing of `done` against launches is prose, and a wrong order is bounded by `route`'s retire cases and `done`'s idempotence, both tested.

## Reviewed

- Commit range: `7992c24..785b80a` (4 commits; merge-base with `origin/main` is 7992c24).
- Files: `scripts/driver-handoff.py`, `commands/manage.md`, `docs/guide.md`, `scripts/allow.sh`, `commands/init.md`, `commands/upgrade.md`, `templates/ticket.md`, `tests/acceptance/test_driver_handoff.py`, `tests/acceptance/test_allow.py`.
- Size: +723/-21 in total; +424/-21 reviewable without tests.
- I checked the handoff grammar against its producer, `scripts/run-pass.py` (`add_handoff`, `write_handoff`, `run_group`, `finish`, `stage4`, `on_tech_lead`, `record_pr`, `ci_wait`):
  - Every line form the driver writes passes `list`.
  - Each `state` line carries a single task id, because driver batches are single-row (`stage4` sets id `rid`). So `route`'s `graph.sh get` never sees a batch id.
  - `openPRs` keys are the PR number as a string, the key `route` looks up.
- Invariants:
  - **Merging stays gated**: an `auto-merge` line goes only through Batch gate step 5, the existing Auto-merge step. No new create, ready, or merge call.
  - **Plugin paths stay portable**: every path is written as `${CLAUDE_PLUGIN_ROOT}/...`.
  - **State upgrades are never skipped**: no `REPO.md` field or state format changes, so no migration is needed.
  - **Rules agree across agents**: the `allow.sh` base-group lists in `init.md` and `upgrade.md` agree.

## Non-blocking notes

- The new base-group allow rule widens permissions, but only to a script that reads state files and rewrites or deletes a single file, `<PROJECT_DIR>/reports/driver-handoff.md`. The ticket specifies it.
- A malformed handoff line stays in the file until the owner fixes it, so every later driver pass falls back to a session. This is documented and bounded (Needs you), not a stall.
- The base has moved by two commits since the merge-base (8665120, 8c7cd80). The Rebases step handles that if needed.

## Verdict
verdict: OPENED
pr: ENG-155 252 785b80ad0c2ea3b9fa5227098da07b4007c1d898 new
