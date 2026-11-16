# ENG-047 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-047-checkout-is-ancestor-fail-closed.md
Branch to use: eng-047-checkout-is-ancestor-fail-closed

Bug, scripts, standalone, priority low, risk standard, ~15 LOC, no dependencies, On merge none. Source is BACKLOG.md line 17.

Root cause: in scripts/checkout.sh `decide_reconcile`, both `git merge-base --is-ancestor` calls are plain `if` conditions, so a status other than 0 or 1 reads as "not an ancestor" and falls through to the cherry check, which can choose reset or replay instead of exiting 1 before any move. `guard_replay` already handles it correctly. No other `--is-ancestor` call exists in scripts, migrations, bot, or hooks.

Why the tests missed it: the acceptance test `test_failing_merge_base_probe_still_leads_to_the_cherry_check` pins the defect as intended, and its fake git exits 1, which is the same status as a real "no". The ticket scopes replacing that test and requires failures to be simulated with a status other than 0 or 1 (as the guard_replay test does with 128).

Criteria cover both probes failing, a real exit 1 still reaching the cherry check, and prefixed stderr. Risk is standard rather than low because the decision gates the reset and replay steps and LESSONS.md has a fail-closed rule for destructive steps. decide_reconcile is not a listed criticalPaths symbol.

Diagrams: none. Open questions: none. Overlap: none with open tickets. The implementer adds the CHANGELOG `## Unreleased` entry per CLAUDE.md. I ran no mutation check, because the criteria are behavioral tests. ticket-lint passed with no output.
