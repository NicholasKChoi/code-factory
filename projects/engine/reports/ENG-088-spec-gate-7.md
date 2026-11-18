# ENG-088 spec gate (report 7)

Read at origin/main (fetched). Ticket: tickets/ENG-088-simplify-must-run-skill.md (re-spec 2). The ticket file was last modified before report 6 was written, so it has not changed since that report. Both gaps from report 6 still stand. I re-confirmed them against origin/main.

## Verdict: NEEDS_SPEC

## Gaps

1. **Docs / On merge - the new allow rule leaves three docs untrue, and the permissions check misses it (not owner)**
   - Scope adds one `scripts/allow.sh` rule and the CHANGELOG tells owners to rerun `/code-factory:allow`. But these docs name the always-allowed script set, and none is in Scope:
     - the `scripts/allow.sh` header ("Always allowed: the plugin's bookkeeping scripts (graph, locate, ..., discovery, ...)");
     - `commands/init.md` Permissions, "base, always" (line ~167);
     - `commands/upgrade.md` Permissions check. It looks up a fixed script list (`next.sh`, `pull-main.sh`, `fold-knowledge.sh`, `discovery.sh`, `question-bot.sh start`, `push.sh`), lists which flags each needs, and has a "what each missing rule costs" sentence. An existing owner whose settings lack the new rule is never told. Every batch gate call to the script is then denied in a headless pass, which stops the batch or waits on approval in the manager session.
   - An implementer would guess whether to touch them.
   - Fix: add to Scope the allow.sh header, the init.md base list, and the upgrade.md lookup list, flag note, and cost sentence. State that the new script rule joins the plain-`allow.sh` group (no flag). Extend the existing header test or add a criterion covering the upgrade.md lookup.

2. **Untested hotspot (high risk) - the manager's reaction to each exit code lives only in prose**
   - The script's decisions (range, ancestry, once-only bound) are well guarded. The manager's mapping of exit to action is not:
     - a stop or error exit must never continue to suite;
     - a relaunch must not run suite;
     - tips are recorded on the failing path;
     - nothing is pushed on stop.
   - A wrong mapping pushes unsimplified code, which a revert does not undo.
   - The only test criterion is that the `## Batch gate` section "holds the call" (`test_manage_next_calls.py` `REQUIRED`). A prose edit that maps stop to "continue" would still pass it. Review reading the prose does not count.
   - Fix: the new `REQUIRED` rows (or a sibling table) also pin one fixed-form line per exit mapping, for pass, relaunch, stop, and error. Example: "exit <code> (stop): every task stays `tested`, nothing is pushed". The test fails when a mapping line is dropped or its action text changes. Add a criterion that the exit codes in the script's usage header equal the ones the manage.md lines cite, with a test comparing them so they cannot drift. Also pin that the first call passes the first-run marker and the relaunch call passes the relaunch marker. Otherwise a manager that always passes "first" defeats the once-only bound.

## Checks passed

- Grounded: Batch gate step 2 (no `agents/simplify.md`, brief says run `/simplify` in each checkout), the Rules entries on rerun-once and `cat-file -e`, and the Recorded PR head note exist. `scripts/discovery.sh`, `test_lock.py`, `fixture.py` `ScratchCase`, `test_allow_coverage.py`, and `test_manage_next_calls.py` (with `## Batch gate` `REQUIRED` rows) exist.
- Criteria are behavior-level and none pins a stale count or searches code. The script's argument syntax is deliberately left to the implementer.
- No open questions. Risk `high` is justified (control-loop branch and rebase-range decision). Invariants are named correctly and the script makes no gh call or push. Contracts, dependencies, size (~110 LOC), diagram, On merge `none`, and input validation (flat line of at most five fields) are fine. No overlap with other tickets. The unverified live-agent Skill call is listed.
- The `merge-base --is-ancestor` check is correct, and the self-attestation limits are stated.

## Notes

- The scenario-record criterion is review-read only. That is acceptable once gap 2 is closed, since the script test and the manage.md pin tests carry the guard.
