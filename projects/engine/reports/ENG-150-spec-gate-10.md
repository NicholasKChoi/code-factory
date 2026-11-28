# ENG-150 spec gate, report 10

Ticket: `tickets/ENG-150-gate-agents-write-verdict-block.md` (risk high, re-spec 5). Code read at `origin/main` after fetch (verdict.py, run-pass.py, manage.md, suite.md) and the branch tip ca85b97 in `worktrees/eng-150-gate-verdict-block` for text the branch already holds. `ticket-lint.py --graph ... --spec` exited 0, no errors or warnings. No scratch checkout.

## Verdict: READY

## Gaps

none

## Checks

- Review 8 gaps closed. Suite class precedence (spec-gap, impl-defect, stale-test, environmental) is stated with where the lower-class failures go. It matches verdict.py `rule_suite` at base: one `fail:` per task, `### <task id>` groups equal exactly the stale-test and impl-defect tasks, spec-gap and environmental tasks have no group. The spec-gap case (no group, re-spec findings are all of the task's failures) fits manage.md's Re-spec route, whose "(for the suite, its failure list)" text exists on the branch. The self-check and Rules call now use the quoted `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py"` form, which matches manage.md Plugin script calls, Call shape (lines 21-24).
- Item 2: the two new criteria are behavior and rule statements. They count "statements" of the `fail:` key and do not pin a number or file list. No test reads suite report text (run-pass.py only names `suite` in GATE_ORDER). Existing tests are unaffected.
- Items 13 and 15: the base text the ticket quotes (suite.md Report back and "Classify each failure", manage.md Batch gate step 3 line 1398) matches. The unverified allow-rule assumption stays listed.
- Item 17: the `pr:`/`fail:` repeat exception was already handled; the precedence rule is not an exception to another rule.
- Items 1, 3 to 12, 14: unchanged from report 6, still hold. No open questions. ENG-152 and ENG-155 do not overlap.

## Notes

- Item 16, judgment call: the precedence reduction (highest class wins) is written in suite.md prose, and `verdict.py` cannot check it, because it never sees the per-failure list. A suite that writes the lower class for a mixed task would pass the self-check and misroute, for example a spec question sent to rework. I did not mark this a gap. The reduction is a rule over the suite's own judged classifications, and a script test could only cover it by adding a machine-readable per-failure key to ENG-151's grammar. If tech-lead returns NEEDS_SPEC on it, the fix is that per-failure key and a verdict.py rule for it, in a ticket after ENG-151.
- A task with an impl-defect and an environmental failure drops the environmental failure from this round's routing. The post-rework suite run surfaces it again, so this is acceptable.
- Carried from earlier reports: `## Required fixes` XOR `## Spec gaps` is not enforced by verdict.py. A manager prose step applies `criterion:` lines. A tech-lead NEEDS_HUMAN_REVIEW from a failed `pr.sh create` can carry `pr: ... new` lines with no recording route, as at base. CHANGELOG.md lines 10-11 hold a duplicated verdict.py entry that says "Nothing calls it yet", which is untrue on main.
