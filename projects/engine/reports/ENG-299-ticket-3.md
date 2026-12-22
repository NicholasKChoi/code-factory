# ENG-299 ticket report (re-spec 1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-299-port-batch-risk.md`

Summary: the spec-gate gap [mechanical] is folded in. Scope item 3 now lists new `tests/acceptance/test_gate.py` cases:
a stub `batch-risk.py` exiting non-zero, whose `issue:` line names `batch-risk.py` and the exit code, with every
member treated as high; and an unknown risk word whose warning `issue:` names `batch-risk.py`. It also lists a
`test_run_pass.py` case for the "printed no tech-lead model" reason, next to the edited `test_batch_risk_fails`
for the exit-code reason. The pattern search found the same untested message in `run-pass.py`, so I covered it.
Criterion 55 now says the caller tests pass with the `.sh` deleted, because the callers use the resolver and no
call names a file. Criterion 56 names the new tests. Criterion 58 allows them. A Re-spec 1 section is appended.
Size and risk are unchanged: `standard`, about 50 LOC, no diagrams.

Open questions: 0.

Overlap: ticket-lint prints only `sibling-overlap` warnings, on ENG-269 and ENG-270. They stand on purpose. Each
ticket edits a different line (one script name) in the shared files, so they can run in parallel, at worst
with a rebase conflict in the second to merge. The ticket's Re-spec 1 says so.

Not folded in: the spec-gate note that `run-pass.py` `script()` builds `.sh` names generically. It affects every
ported script, so a generic ticket should take it.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-299-port-batch-risk.md
risk: standard
questions: 0
