# ENG-154 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-154-drive-loop-runs-pass-driver.md

## Summary

"Run the pass driver from drive-loop.sh for `run` picks under `passDriver: script`". Component scripts, Feature, M4, risk high (core control loop of `scripts/drive-loop.sh`; new REPO.md field). About 110 business-logic lines. Depends on ENG-150, ENG-152, ENG-153 (plan outline E dependsOn A, C, D). The ticket covers:
- the `passDriver` field, read once at loop start;
- the driver branch for `pick: run` in non-lean loops: env `CODE_FACTORY_DRIVE_PASS=1`, the loop's lock owner, `ENABLE_CLAUDEAI_MCP_SERVERS=false`, `CODE_FACTORY_DRIVE_CLAUDE_ARGS` with exactly `run_claude`'s plugin, MCP and settings flags, and fd 9 closed;
- `HH:MM agent:` lines before a `session=driver` pass line, with `changed=` set by the fingerprint (Design question 7);
- exit 10 falling back to a `drive once` session as the same pass number;
- exit 1 with `reason: usage-limit` going through the existing limit wait (`limit:` epoch, or unknown waiting an hour);
- any other exit counting as a failed pass;
- the session-only stream checks (cap marker, peak, extras, unfinished agents) skipped for driver passes;
- `templates/REPO.md` field and `stateVersion: 11`, and `migrations/011-pass-driver.md` (required: no, unattended: yes);
- the always-allowed `run-pass.py` rule in `allow.sh`, plus its statements in `commands/upgrade.md` and `commands/init.md`;
- the CHANGELOG entry.

Criteria cover each of these, plus the cases where the driver must never be called (session, missing field, unknown value, `--lean`, discovery, other picks), and existing tests keeping their assertions.

ticket-lint `--spec` is clean. With `--graph`, it reports one error: `Depends on ENG-153, which has no graph row`. That clears once the session adds the ENG-153 row.

## Diagrams

One Mermaid flowchart of the pass loop, grouped into read, act and record (core control loop).

## Open questions

none

## Overlap and notes for the caller

- **verdict.py allow rule.** Plan outline B gives ENG-151 the `allow.sh` rule `Bash(python3 $scripts/verdict.py *)`, but the ENG-151 ticket file mentions neither `allow.sh` nor the upgrade.md and init.md permission lists. ENG-154 Scope 7 adds `verdict.py` to those lists, and adds the `allow.sh` rule itself when its base lacks one. Either add the rule to ENG-151 or leave it here. If ENG-151 adds it, ENG-154 still keeps the lists current.
- **Guide.** The `docs/guide.md` drive-loop paragraph and the Flow table `LOOP` row stay true under the default `session`. The opt-in text is left to ENG-155, per the plan. Spec-gate may question this. The reason is stated in Scope 9.
- **Cost of a driver pass.** ENG-156 (drive-cost) leaves out a `session=driver` pass line's `cost=` from `logged`. That fits this ticket putting the driver's total cost on the pass line. The non-pass line written on exit 10 is deliberately not a `pass`, `discovery` or `agent:` line, so drive-cost ignores it.
- **My decisions, not in the design.** Each is stated in Scope:
  - The loop ignores an unrecognized `passDriver` value, so the loop runs sessions.
  - A `limit:` epoch that is not in the future waits like `unknown`. A negative sleep is not possible.
  - The driver's stdout and stderr go to the loop's `$stream` file.
  - The `run-pass.py` rule is in the no-flag group.
