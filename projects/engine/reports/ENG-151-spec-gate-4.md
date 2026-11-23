# ENG-151 spec gate 4

**Verdict**: READY

ticket-lint (graph and spec, base origin/main): no errors, no warnings. Read at origin/main after fetch. No Depends-on. `scripts/verdict.py` does not exist at the base (new, as the ticket says). No scratch checkout made; file reads were enough.

## Gate 3 gaps

All three are closed:
- tech-lead `pr:` lines ride on any word. OPENED requires at least one, and every `pr:` is shape-checked. This matches ENG-150 Scope 2 ("on any word") and design/M4.md. The NEEDS_HUMAN_REVIEW case is now a passing fixture.
- `tip` is required only for review APPROVE, REQUEST_CHANGES and NEEDS_SPEC, and for acceptance-test PASS and IMPL_DEFECT. `sha` is required only for suite PASS and FAIL. Suite BLOCKER may omit `sha` and `environment`, and a present `environment` is still validated. ENG-150 writes `sha` "when it ran", `environment` on every word, and acceptance-test `tip` on PASS and IMPL_DEFECT, so what it writes always satisfies these rules.

## Checks passed

- **Grounded scope (1).** The exemplar `scripts/drive-cost.py` exists. `scripts/allow.sh` line 68 holds the `drive-cost.py` rule the new one sits beside, and its header has an "Always allowed" list. `commands/upgrade.md` lines 38, 47 and 65 and `commands/init.md` line 178 are the only sites that list the `drive-cost.py` rule. `tests/acceptance/test_upgrade_plan.py` `UpgradePlanAllowTest` exists as the model.
- **Existing tests.** `tests/acceptance/test_allow_coverage.py` and `test_pass_context.py` `AllowRuleTest` check that specific rules are present. None pins the whole rule set, so adding a rule breaks nothing. The coverage test will accept ENG-150's `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py <agent> <report>` calls once the rule exists.
- **Contracts (5).** The word table, keys, and Required-fixes and Spec-gaps grammar match design/M4.md Contracts and decisions (g) and (h). ENG-150's agent-side keys and sections are accepted by the Scope 2a rules (spec-gate `gaps:`, ticket keys, implementer and docs `tip` and `reason`, review `text-only`, suite groups against `fail:`, tech-lead `pr:`).
- **Risk (10).** `standard` is right. `scripts/allow.sh` and `scripts/verdict.py` are not in `criticalPaths`. The parser merges nothing.
- **Docs (11).** Every doc that lists the base allow rules (`allow.sh` header, `upgrade.md` ×3, `init.md`) is in Scope 3a. CHANGELOG is in Scope.
- **Input validation (12).** Block lines are flat `key: value` text, not a schema-validated payload. The stdlib-only rule (decision (j)) applies, and `schemaLibrary` is empty.
- **Rule exceptions (17).** None added. The `pr` and `fail` repeatable keys restate the design's own exception.
- **Other items.** Size is about 240 LOC. On merge is `none`, Unverified assumptions is `none`, there are no open questions, and no diagram is required. The ticket removes no code another ticket replaces.

## Notes (non-blocking)

- "Fails with the rule named on stderr" leaves the naming open. The tests should assert a stable part of each rule's name, such as the key or word it concerns. Have the `RULES` table carry an id per rule so tests and stderr share it.
- "7 to 40 lowercase hex" for a `pr:` sha has no design source. Say in the header contract that it is the range of git's short and full shas.
- `docs/guide.md` line 148, the `GATES`/`BATCH` "Scripts it calls" cells, will list no `verdict.py` once ENG-150 makes the gate agents call it. ENG-150 puts `docs/guide.md` out of scope and ENG-155 edits the guide only for `passDriver`. ENG-150 or ENG-155 should add `verdict.py` to those cells. It is not an ENG-151 gap, since nothing calls the script until ENG-150 lands.
- Earlier notes still apply:
  - a blank line between continuation lines, and column-0 content inside an indented fence in an item;
  - trailing spaces on `## Verdict `;
  - "`verdict` appears once" duplicates the non-repeatable rule;
  - drop the "`bash -n` does not apply" filler;
  - ENG-152 passes the bare agent name.
