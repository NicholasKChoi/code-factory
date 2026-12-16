# ENG-234 spec-gate (report 6)

Read at `origin/main`. ticket-lint exited 0 with warnings only: sibling-overlap with ENG-225, 226, 227, 228, 233 (answered by the ticket's "Dependencies with open tickets" paragraph: hubFiles, disjoint sections, no edits to the same scripts or `MANAGE_LIMIT`) and a review-only warning on criterion 8, which is a doc criterion on prompt text. No scratch checkout was made.

Report 4's gap is closed. The same-pass child path is removed. The open-PR pass takes the `next.sh candidates` list once, before any merge. That list holds only rows whose `dependsOn` rows are all `integrated`. A freed child waits for a later pass and gets its own `checks-evidence.sh` call there. The decision lives in the one `next.py` helper that the `merge` rule and the subcommand share. Criteria 5 to 7 test it: dropping or inverting the `dependsOn` check fails, and so does the two selecting different row sets. The `merge.sh` base guard is tested by criterion 7. Both are tested code, not prose.

Checked and fine:
- Grounding. The `manage.md` sites the ticket quotes exist at `origin/main`: line 1146 (Mode `next` merge bullet), 1276 (Mode `merge` opening), 1358-1360 (drive paragraph), 1435-1436 (candidates and "never candidates"), 1466 (stack bullet), 1490 (step 4 "No Rebases ..." wraps a line), 1825 (callers paragraph), 1857 (exit 0 wait), 1934 (`merge-failed` bullet), 2103 (Babysitting clause). `docs/guide.md` lines 494 and 509 and `pipelines/retro.md` line 11 exist. `merge.sh` has `declined()` at line 97 and `gh pr ready` at line 112. It has no base read yet, so the new guard is new code and fails at the base.
- Item 17. The "launch no agent beyond" exception at line 1307 and the open-PR pass step 4 are both in Scope. Other `milestone=none` statements (reconcile lines 1239, 1245, 1301, and 2104) are deliberately kept, with the reason stated.
- Item 15. The `baseRefName` assumption is listed. Item 10: Risk `high` matches merge-path behavior. Item 16: every hotspot has a failing test (hold-back, candidates versus rule agreement, base guard). Item 14: ENG-236 and ENG-237 depend on this ticket, so no throwaway work. There are no open questions, and the Invariants field is present.

## Notes
- The `MANAGE_LIMIT` rule (net size at or under base, with about 628 bytes of headroom) while editing about ten sites is tight. The implementer must compress neighbouring prose. It is tested by `test_load_budget.py`, so it stays.

## Verdict
verdict: READY
