# ENG-151 spec gate 3

**Verdict**: NEEDS_SPEC

ticket-lint (graph and spec, base origin/main): no errors, no warnings. Read at origin/main after fetch; no Depends-on. `scripts/verdict.py` does not exist at the base (new, as the ticket says). Risk standard stands: `scripts/allow.sh` is not a criticalPath.

## Gaps

1. **Scope 2a tech-lead / criteria (item 2, 13: contradicts ENG-150 and the design)** - Scope 2a says "other words have no `pr:`" and a criterion requires NEEDS_HUMAN_REVIEW with a `pr:` to exit 3. design/M4.md says `pr:` is "one per pushed PR" with no word restriction. ENG-150 Scope 2 says "one `pr:` per PR the run pushed ... on any word", and its scenario ends `NEEDS_HUMAN_REVIEW` with one `pr:` line (a non-fast-forward stop after pushing an update PR). As written, verdict.py rejects the report ENG-150 tells tech-lead to write. tech-lead cannot return, and the rerun-once then handoff fires on a correct report. Fix: OPENED requires at least one `pr:`; every other word may carry `pr:` lines, each still shape-checked. Drop the "NEEDS_HUMAN_REVIEW with a `pr:`" failing fixture from the criterion. Add a parsed fixture for NEEDS_HUMAN_REVIEW with one `pr:`.
2. **Scope 2a suite `sha` and review `tip` (item 2, 13: required where ENG-150 writes them only sometimes)** - Scope 2a requires `sha` on every suite word and `tip` on every review word, including BLOCKER. ENG-150 says suite writes `sha: <sha>` "when it ran" and review writes `tip: <sha reviewed>`. A suite or review BLOCKER that stopped before it had a commit to run or review (no checkout, missing branch) cannot supply one, so the agent would invent a value or loop on exit 3. Fix: require `sha` only for PASS and FAIL, and `tip` only for APPROVE, REQUEST_CHANGES and NEEDS_SPEC (the words where a sha was reviewed), unless the owner wants BLOCKER to carry one. If so, ENG-150 must say so and say what the agent writes when there is none. Pick one, and make both tickets say the same. Not mechanical: it changes a behavior rule.
3. **Scope 2a suite `environment` (item 2: mismatch with ENG-150)** - ENG-151 requires `environment` on PASS and FAIL; ENG-150 and the design table write it on every word. This is only permissive, so it is not blocking, but the rule should say whether BLOCKER may omit it (as written it may). Mechanical: state "BLOCKER may omit `environment`" so ENG-150 can match. Fold into the fix for gap 2.

## Checks passed

- Gate 2 gaps (key collision, fences, two Spec-gaps sections) remain closed.
- Word table, keys and the Required-fixes and Spec-gaps grammar match design/M4.md Contracts and ENG-150 (including `criterion: <n>:` and `criterion: new:` per decision (h), and the suite `### <task id>` group rule against ENG-150's "any stale-test or impl-defect task").
- Allow rule sites: `scripts/allow.sh` line 68 (`drive-cost.py` rule), `commands/upgrade.md` lines 38, 47 and 65, `commands/init.md` line 178 all exist as described. `tests/acceptance/test_allow_coverage.py` will accept ENG-150's `verdict.py` calls once the rule is there, so ENG-150 depends correctly on ENG-151. `UpgradePlanAllowTest` exists as the model for the new allow test.
- No existing test enumerates the allow rule set or `scripts/*`, so none breaks.
- Size is 240 LOC. On merge `none`, Unverified assumptions `none`, Diagrams not required, Open questions none. No rule exceptions are added.
- ENG-152 calls `verdict.parse(report, agent)` and ENG-153 relies on "verdict.py rejects a FAIL with none"; both match.

## Notes (non-blocking)

- "7 to 40 lowercase hex" for a `pr:` sha has no design source. It is reasonable (git abbreviation to full SHA); say so in the header contract.
- Gate 2 notes still apply: column-0 content inside an indented fence in an item, a blank line between continuation lines, trailing spaces on `## Verdict `; "`verdict` appears once" duplicates the non-repeatable rule; drop the "`bash -n` does not apply" filler; ENG-152 passes the bare agent name.
- The ticket's `verdict.py` header contract is also what ENG-150 tells its implementer to compare Scope against. Keep it in step with gap 1 and 2 outcomes.
