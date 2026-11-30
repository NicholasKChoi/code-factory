# ENG-198 spec gate 6

Read at `origin/eng-184-rebase-above-hand-merged-pr` (tip b8f2007, ahead of the graph's 7d5c8ed). `ticket-lint.py` printed no errors. Its only output was sibling-overlap warnings, judged below.

## Checked, no gap

- Grounding (1) and correctness (13): every quoted sentence matches the tip. They are "launches no rebase agent on any exit" and "A conflict (3) stays with the owner" in `commands/manage.md` Rebases, and the last Rebases paragraph about an aborted branch with an open PR. In the Rework in place Rebase kind, the "caused only by rebasing onto a sibling" and "never to an implementer" sentences match too. `docs/guide.md` has the `PR` row and the agents-table `rebase` row. `README.md` has the "steps in on a stack conflict" sentence. `agents/docs.md` (Rework pass in step 1, `needs_spec` rule, "Changes no code", Clean before handoff) and `agents/rebase.md` (description, Inputs, Conflicts rule, Report back) are as described.
- The base-behind call passes `fork` as the old tip. The rebase agent already derives the old tip from `gh pr view --json commits` on a whole-stack launch, so "no old tip is passed, the agent derives it" is workable.
- Criteria (2): the change is prose only, so reviewer-confirmed text criteria are allowed. No stale counts or lists. `test_rebase.py` is unaffected.
- Open questions (3), decisions (8), contracts (5), dependencies and size (6), diagram (7), On merge (9), risk (10), input validation (12), unverified assumptions (15), and the `high`-only item 16: no gap. Risk `standard` fits: no `criticalPaths` symbol and no strong-model trigger is touched.
- Docs (11) and rule exceptions (17): I searched `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and `templates/`. The statements of "implementer never rebases a branch with an open PR; only `rebase.sh` and the rebase agent force-push" are manage.md Rework in place, the Rebases last paragraph, and implementer.md. Scope lists all of them, plus docs.md. `agents/tech-lead.md` lines 103 and 119 ("only the rebase step force-pushes") stay true. The `pipelines/*.md` hubFiles lines and `templates/REPO.md` already say the rebase agent resolves mechanical conflicts, so they are consistent. The guide `PR` row, the guide `rebase` row, and the README sentence are all in Scope.
- Earlier gaps (gate 2 guide `rebase` row, gate 4 Docs-row route) are closed in Scope and criteria.

## Notes

- Sibling-overlap warnings (ENG-180, 183, 185, 186, 187, 193, 195, 197, 202 on `commands/manage.md`, `docs/guide.md`, `README.md`, `agents/implementer.md`, `commands/upgrade.md`, `commands/init.md`): these are prose edits in separate sections of shared files. ENG-198 already depends on ENG-184, which edits the same Rebases section. The overlaps cost only a textual merge conflict, so the tickets can run in parallel.
- `commands/init.md` and `commands/upgrade.md` are named in Scope only as "stay as they are". That is fine, and the overlap warnings for them are noise.

## Verdict

verdict: READY
