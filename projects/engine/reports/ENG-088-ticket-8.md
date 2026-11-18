# ENG-088 ticket re-spec (report 8)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-088-simplify-must-run-skill.md (Re-spec 3; ticket-lint passes with no errors).

## Summary

"batch gate simplify agent must run /simplify and prove it", component `commands`, Chore, Risk `high`, about 125 LOC, Depends on none. I read everything at origin/main `aa5e663`. Both gaps from spec-gate 6 and 7 are now in the ticket:

1. **The always-allowed script set.**
   - Scope now names the three docs that list it: the `scripts/allow.sh` usage header ("Always allowed: ..."), the `commands/init.md` Permissions "base, always" item, and the `commands/upgrade.md` **Permissions check**. For upgrade.md that means the always-look-up list, the no-flag list, and the "What each missing rule costs" sentence.
   - Scope states that the new rule joins the plain-`allow.sh` group, with no flag.
   - A new criterion requires a test that plain `allow.sh` adds the rule and that each of the three docs names the script in the right part. The test follows the existing `ChecksEvidenceAllowTest` and `test_upgrade_plan.py` header tests. The implementer must mutation-check the upgrade.md part.
2. **The manager's reaction to each script exit.**
   - Batch gate step 2 must hold a first-run call line with the first-run marker and a relaunch call line with the relaunch marker.
   - It must also hold one fixed-form line per exit (pass, relaunch, stop, error). Each line names the exit code, the verdict, and the action Scope requires. The wording is left to the implementer.
   - `test_manage_next_calls.py` `REQUIRED` rows pin these lines verbatim. The existing moved-item test covers them as it iterates the table.
   - A new test compares the exit codes in the script's usage header with the codes manage.md cites, so the two cannot drift.
   - Three new criteria cover this, each with a mutation check.

One addition the gaps did not name: Invariants now includes "Plugin paths stay portable". Its Paths cover `commands/**`, which the ticket edits.

## Diagrams

The existing flowchart of the step 2 control loop is unchanged.

## Open questions

None.

## Overlap

None found with other tickets.

## Checkouts

None created.
