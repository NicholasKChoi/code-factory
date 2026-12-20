# ENG-251 ticket re-spec (Re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-251-rebase-caller-action-lines.md`

## Summary

ENG-251, "rebase.sh --caller prints the next action and records pushed heads" (component scripts, M6, risk high, about 130 business-logic lines). With `--caller`, `rebase.sh` writes `openPRs.<PR>.headSha` for each pushed child and ends stdout with one `action:` line. `commands/manage.md` Rebases then routes on that line. Depends on ENG-246 and now also ENG-250. Re-spec 1 folds in the three spec gaps from `reports/ENG-251-spec-gate-2.md`. Code read at `origin/main`.

1. **[mechanical] Recorded PR head paragraph.** Scope now includes `commands/manage.md` **Recorded PR head** as a second manage.md site.
   - The statement that the manager writes the head for the tips `rebase.sh` pushes becomes untrue. After this ticket the manager writes only the tips the rebase agent reports.
   - The sentence on scripts that write the head themselves also names `rebase.sh --caller`.
   - I searched the whole pattern in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and `scripts/`. One more site came up: the Auto-merge exit 0 pin sentence ("headSha Rebases recorded ... a tip `rebase.sh` printed"). It stays true, so Scope lists it as checked and unchanged.
   - ENG-250 also rewrites the Recorded PR head paragraph. Both tickets now edit the same section, so I added ENG-250 to Depends on. There is no cycle, because ENG-250 does not depend on ENG-251. Scope describes the paragraph as it stands after ENG-250.
2. **`--caller behind` tie.** `--caller behind` is accepted only with the fork form, and the fork form with `--caller` accepts only `behind`. Either mismatch is a usage error after the caller parsed: exit 2, `action: needs-you`, and no checkout or `gh` call. So `<branch>` in the behind rows is always the fork form's one child. Criterion 2 (respec 1) and a test row cover this.
3. **`pr` cell.** A `pr` cell that is not a bare PR number counts as no PR: stderr line, no write, exit code and `action:` unchanged. A bare number means digits with no leading zero, the same rule `babysit-start.sh` applies to that cell. Criterion 4 (respec 1) and the no-write test row include it. Criterion 7 (respec 1) adds the Recorded PR head site.

Diagrams: the existing read/act/record flowchart is kept unchanged.

Open questions: none.

Overlap and lint:
- **TASK-GRAPH.** The manager should add ENG-250 to ENG-251's Depends-on cell in `TASK-GRAPH.md`.
- **Lint errors.** `ticket-lint.py --graph --spec` reports no errors.
- **`sibling-overlap` warnings.** The ENG-250 warnings are gone now that the dependency is set. The rest are the ones spec-gate round 2 already judged: ENG-247, ENG-248, ENG-249, ENG-252, ENG-253, ENG-254 and ENG-255 edit other sections of shared files (manage.md, guide.md, test files, allow.sh, state.py, which ENG-251 only reads).
  - I checked that ENG-247 and ENG-256 put Recorded PR head out of their Scope.
- **`review-only` and `code-search` warnings** (criteria 6 and 7). Both are about manage.md prose and the header comment wording, which no test can run, so they stand.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-251-rebase-caller-action-lines.md
risk: high
questions: 0
