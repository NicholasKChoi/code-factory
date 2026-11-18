# ENG-088 spec gate (report 6)

Read at origin/main. Ticket: tickets/ENG-088-simplify-must-run-skill.md (re-spec 2).

## Verdict: NEEDS_SPEC

## Gaps

1. **Docs / On merge - the new allow rule leaves three docs untrue, and the permissions check misses it (not owner)**
   Scope adds one `scripts/allow.sh` rule and the CHANGELOG says "owners rerun `/code-factory:allow`". But these name the always-allowed script set and are not in Scope:
   - the `scripts/allow.sh` header ("Always allowed: ..."); `tests/acceptance/test_upgrade_plan.py` already pins script names in that header, so the list is maintained;
   - `commands/init.md` Permissions, "base, always" (line ~168);
   - `commands/upgrade.md` Permissions check (lines ~31-49): it looks up a fixed script list and prints the `allow.sh` command only for rules found missing. An existing owner whose settings lack the new rule is never told, so every batch gate's script call is denied in a headless pass. That stops the batch, or waits on an approval in the manager session.
   An implementer would guess whether to touch them. Fix: add to Scope the allow.sh header, init.md base list, and upgrade.md lookup list, flag note, and "what each missing rule costs" sentence. State that a new script rule joins the plain-`allow.sh` group (no flag). Extend the existing header test or add a criterion for the upgrade.md lookup.

2. **Untested hotspot (high risk) - the manager's reaction to each exit code lives only in prose**
   The script's decisions are well guarded (range, ancestry, once-only bound). The decision that matters as much is what the manager does with the exit:
   - a stop or error exit must never continue to suite;
   - a relaunch must not run suite;
   - tips must be recorded on the failing path;
   - nothing is pushed on stop.
   A wrong mapping pushes unsimplified code, which a revert does not undo. The only test criterion is that the `## Batch gate` section "holds the call". A prose edit that maps stop to "continue" would pass it, and review reading the prose does not count.
   Fix: make the new `REQUIRED` rows (or a sibling table in `test_manage_next_calls.py`) also pin the exit-code-to-action lines. Pin each of the pass, relaunch, stop, and error exit mappings as one fixed-form line, for example "exit <code> (stop): every task stays `tested`, nothing is pushed". The test fails when a mapping line is dropped or when its action text changes. Also add a criterion that the exit codes the usage header states are the ones the manage.md lines cite. A test can compare them, so the two cannot drift.

## Checks passed

- Grounded: Batch gate step 2, the Rules entries on rerunning an agent once and on verifying claims (`cat-file -e`), and the Recorded PR head note exist as quoted. `scripts/discovery.sh`, `tests/acceptance/test_lock.py`, `fixture.py` `ScratchCase`, and `test_allow_coverage.py` / `test_manage_next_calls.py` (a `## Batch gate` section already has `REQUIRED` rows) exist. There is no `agents/simplify.md`.
- Criteria are behavior-level. Each fails at the base, and none is a search over code or pins a stale count. The one-off argument syntax is deliberately left to the implementer.
- No open questions; Risk `high` is justified and matches strongModelTriggers. Invariants named correctly; the script does no gh call or push. Contracts, dependencies, size (~110 LOC), diagram (present), On merge `none`, and input validation (flat line of at most five fields, so hand-checked is fine) are fine. No overlap with other tickets. The unverified live-agent Skill call is listed.
- The ancestry check (`merge-base --is-ancestor`) is correct, and the accepted self-attestation limits are stated.

## Notes

- The scenario-record criterion is review-read only. That is acceptable because the script and manage.md call tests carry the guard once gap 2 is closed.
- The relaunch bound requires the manager to tell the script which run it is. The prose test should pin that the first call passes the first-run marker and the second passes the relaunch marker, otherwise a manager that always passes "first" defeats the once-only bound.
