# ENG-281 ticket report 3 (re-spec 1)

File: `tickets/ENG-281-port-push.md`.

Cause: the `run-pass.py` state-push criterion described a case that already holds at the base. The existing `test_plugin_callers.py` row runs with a stub `.py` alone and passes today.

Applied the gap's second option (`[mechanical]`, so no re-exploration):
- Dropped that criterion.
- Folded the coverage into the `script_cmd("push")` criterion, which names the existing row.
- Scope no longer asks for a new state-push test. Both edits are tagged `(respec 1)`.
- Appended `## Re-spec 1`.

Lint: `ticket-lint.py --graph --spec` prints no errors. It prints `sibling-overlap` warnings against ENG-269, ENG-270, ENG-267 and ENG-282 on hub prompt and doc files and one-line comment edits. They were already present at spec-gate 2, which judged them mechanical rebase conflicts. I did not add Depends on edges.

Pattern search: the same defect (an already-true criterion) applies to no other criterion, because each of the others names new-behavior cases.

Open questions: 0. No diagrams.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-281-port-push.md
risk: standard
questions: 0
