# ENG-150 ticket, report 9 (Re-spec 5)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-150-gate-agents-write-verdict-block.md

## Summary

The ticket is "Gate agents end their reports with a verdict block, Required fixes, and Spec gaps". It covers the agents component, about 150 prose LOC, is high risk, and depends on ENG-151 (integrated). Re-spec 5 folds in both gaps from review 8. spec-gate report 6 was READY with no gaps, so it had nothing left to fold in. I read its Notes: they need no change, and the Notes-above-Spec-gaps ordering is already implied by Scope 1.

1. **Suite class precedence (untagged gap).** The Scope 2 suite bullet now says what to do when one task's failures fall into more than one class:
   - The task gets one `fail:` line, with the highest class present. The order is spec-gap, impl-defect, stale-test, environmental, which mirrors acceptance-test's "any spec-gap makes SPEC_GAP".
   - Every failure keeps its own class in the per-failure list.
   - When the line is impl-defect or stale-test, the task's `### <task id>` group holds an item for each of its impl-defect and stale-test failures and none for environmental ones.
   - When the line is spec-gap, the task has no group, and its re-spec findings are all of its failures, whatever their class.
   - Sites to change: `agents/suite.md` Report back (the `fail:` key and the Required fixes bullet), and the suite findings clause of the `commands/manage.md` Re-spec route ("for the suite, its failure list").
   - This order works with verdict.py's rules: one `fail:` per task, and groups equal to the stale-test and impl-defect tasks. It also works with ENG-153's per-line routing.
   - New criterion (respec 5): a scenario with two mixed-class tasks.
2. **Quoted call shape (mechanical gap).** Scope 1 Self-check and Scope 5 Rules now give `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py" <agent> <report>`, which is the Call shape in manage.md Plugin script calls.
   - I searched the branch for other statements of the call. Only `references/common.md` (Self-check) and `commands/manage.md` Rules have one; no agent file restates it.
   - New criterion (respec 5): every `verdict.py` call the change writes uses that shape.

I appended `## Re-spec 5 - 2026-11-27`. The branch work at ca85b97 stands; the rework touches only the four sites named above. ticket-lint (`--spec`, origin/main) exited 0 with no output.

Spec self-check: skipped, because this is a high risk ticket and spec-gate runs that check.

## Diagrams

The existing component flowchart is kept unchanged.

## Open questions

None.

The precedence is a behavior choice. Review 8 left it to the ticket agent, and I chose the order review 8 proposed. The owner may want a different order, but no owner gap was raised.

## Residual for spec-gate

The class precedence is a suite prose rule that no test runs. verdict.py cannot see the per-failure classes, so it cannot check the choice. A wrong pick misroutes one task for one round, and the next suite run sees the same failures. I did not add a script, because ENG-151 is integrated and this ticket adds none. Spec-gate item 16 may judge this differently.

## Overlap

None new. ENG-153 routes each `fail:` line in code and is consistent with one line per task.
