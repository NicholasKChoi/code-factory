# ENG-201 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-201-run-pass-lint-graph.md

Summary: "Pass --graph to the post-ticket and post-rework lint calls in run-pass.py", component scripts, about 15 LOC, standard risk, Depends on ENG-194. ENG-194 is still `reviewed` and not integrated. On origin/main, `commands/manage.md` still lacks `--graph` on its Rework and re-spec lint calls. The ticket describes manage.md as it will read after ENG-194. The criteria cover the two `--graph` calls, the risk-change handoff, and the logging of lint warnings.

Type change: launch Type was Chore and the written Type is Bug. Passing `--graph` makes the lint raise a new error when a ticket's Risk disagrees with its graph row. On a ticket agent's risk change, that error would replace the existing risk-change handoff. That is behavior the owner sees, and today's behavior is wrong, so Bug rules apply: cause in Context, regression tests that fail at the base, and a `Docs:` line (`docs/guide.md` LOOP, which only names the script).

Scope additions beyond the item, which the owner may cut:
- A warning logged on a clean lint exit. `run-pass.py` discards stdout on exit 0, so `--graph` alone would never surface ENG-194's `sibling-overlap` warning.
- The existing risk-change return handoff stays in place, ahead of or in place of the new Risk error.

No diagrams (single component, not a core control loop). Open questions: none. Overlap: none with other tickets beyond the ENG-194 dependency. I did not use a scratch checkout.

ticket-lint with `--graph` and `--spec` against origin/main passes. It first required `Invariants` to also name "Rules agree across agents" and "Plugin paths stay portable", because Scope names `commands/manage.md`. I added both.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-201-run-pass-lint-graph.md
risk: standard
questions: 0
