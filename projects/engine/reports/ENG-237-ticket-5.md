# ENG-237 re-spec report (ticket-5)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-237-rebase-conflicting-milestone-prs.md

Summary: re-spec 2 of "Rebase a milestone PR that fell behind or conflicts with the base" (Bug, scripts, high risk, about 5 LOC plus prose and test rows). I applied the owner's headroom rule.

- The byte-budget workaround is gone. The old rule said to replace sentences and then lower `MANAGE_LIMIT` to the end-state size.
- Scope now requires `commands/manage.md` at or under the `MANAGE_LIMIT` that ENG-238 sets. It says this ticket must not edit `MANAGE_LIMIT`, and that any excess is fixed by trimming redundancy in the sentences this ticket edits.
- Criterion 5 is tagged `(respec 2)`. It asserts that `test_load_budget.py` passes and that the diff leaves `MANAGE_LIMIT` unchanged.
- `Depends on` is now ENG-234 (integrated), ENG-236 (not integrated; it edits step 0.5 of `manage.md`, the section this ticket edits) and ENG-238 (sets the headroom, and criterion 5 names the test file). I dropped ENG-224 to ENG-228 and ENG-233, which were listed only because they edit `docs/guide.md` or `manage.md`.
- The Scope preamble and the Re-spec 2 history section are updated. No notes section was added. No branch work exists.

Diagrams: the existing read/act/record flowchart stays.

Open questions: none.

Overlap and lint:
- ticket-lint printed no errors.
- It printed `sibling-overlap` warnings against ENG-225, 226, 227, 228, 233 and 239. They stand on purpose, as you instructed: they come from the hubFiles misread (issue #322), and the overlaps are in different sections of `docs/guide.md` and `manage.md`.
- ENG-233 and ENG-239 also name `test_load_budget.py`. ENG-233 writes a guide subsection about the budget, which ENG-238 says is wrong after the headroom change. It needs its own re-spec; I did not edit it.
- The `review-only` warning at criterion 4 stands: that criterion covers prompt, doc and comment text, which no test can run.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-237-rebase-conflicting-milestone-prs.md
risk: high
questions: 0
