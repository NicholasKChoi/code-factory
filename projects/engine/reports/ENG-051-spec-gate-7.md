# ENG-051 spec gate 7

Verdict: NEEDS_SPEC

I read the ticket as it stands after Re-spec 6 and compared it with spec-gate 6. Both text gaps gate 6 reported are still in the ticket body. I did not re-check the parts gate 6 passed, because Re-spec 6 does not touch them.

## Gaps

1. **Scope 9 and Scope 1 - a denied `.sh` migration still "names the allow command", but no allow rule can cure it.**
   - Scope 9 still ends "...falls back per Scope 1, and the message names the allow command to run by hand." Scope 1's Plan bullet still says "a denial also names the `allow.sh` command that adds the rule (Scope 9)". Scope 9 and Out of scope both say no rule covers migrations, so no allow command exists for a denied `.sh` migration. An implementer would either name plain `allow.sh`, which is misleading because the next pass is denied again, or invent a rule.
   - Proposed fix: split the cases.
     - A denied `upgrade-plan.sh` or `state-version.sh` names the plain `allow.sh` command, because the repo has not re-run it.
     - A denied `.sh` migration names the migration file and tells the owner to run `/code-factory:upgrade` in a normal shell. It names no allow command.
     - Reword Scope 9's last sentences and Scope 1's "a denial also names" clause to match.

2. **Acceptance criterion "Plain `scripts/allow.sh`..." (respec 6) - it still asserts a test that Re-spec 6 and Scope 7 dropped.**
   - The criterion still reads "(and no rule for `.sh` files under `migrations/`; an acceptance case asserts none is added)". Re-spec 6 says it dropped the migrations rule "and its test", and Scope 7 lists no such case. The implementer cannot tell whether to write one.
   - Proposed fix: pick one.
     - Keep it, stated as a property: after plain `allow.sh`, no added rule names a path under the plugin's `migrations/` directory. This is cheap and guards the Q61 decision.
     - Or delete the clause.
     - Either way, list it in Scope 7 if kept.

## Notes

- Everything else is unchanged from gate 6's passes: grounded scope, no stale counts, existing allow tests do not assert a rule count, no open questions, and risk `high` is right.
- Optional: list "a headless pass sees a denied Bash call as a tool error it can act on" under Unverified assumptions (see gate 6).
- The gate 6 notes still apply. Type Chore with Milestone none is not flagged, as instructed.
