# ENG-237 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-237-rebase-conflicting-milestone-prs.md

Summary: Bug, component scripts, Milestone none, risk high (force push path, core control loop in reconcile's Behind PRs, Merging stays gated adjacent), ~5 business-logic lines plus prose and test edits, Depends on ENG-234 (both edit manage.md and docs/guide.md; ENG-234 depends on none, so no deadlock). Cause: `scripts/rebase.sh` fork form refuses any graph row whose milestone is not `none` (the exit 4 in the log), and manage.md 0.5 Behind PRs, the merge-mode restatement, and the Rebases base-behind caller all select or describe only `milestone=none` rows. `tests/acceptance/test_rebase.py` `ForkTest` pins the milestone row as refused. Fix: accept any milestone with row `in_review`; keep the merge-state check, `awaiting_merge` refusal, and stack-check rules. Criteria cover the accepted milestone case (fails at base), the unchanged refusal cases, conflict exit parity, doc/prompt statements, and the manage.md byte budget. Docs line names docs/guide.md and README.md.

Diagram: one (read/act/record flowchart).

Open questions: none.

Observations:
- A milestone PR that is the bottom of a stack with open PRs above it hits the stack check (exit 4, `failed` result). Selection does not pre-filter it, so it can produce one Needs-you item per base move (deduped per base tip). Left out of scope; the batched read lacks `baseRefName`, so a pre-filter would need a read change.
- ENG-234 (merge retry) and this ticket both touch manage.md; ENG-234's out-of-scope names 0.5 as the later ticket, so the sections do not collide.

Lint: no errors. Warnings standing:
- `sibling-overlap` with ENG-224, 225, 226, 227, 228, 233 on manage.md, docs/guide.md, README.md, upgrade.md, drive-loop.sh, test_load_budget.py. Same reason as ENG-234: those are doc and budget tickets over other sections (hub files, mechanical rebase conflicts), and a Depends on could deadlock the ones blocked on stranded milestone PRs.
- `review-only` on the docs criterion: it covers doc and prompt text, which the rules allow.

Scratch checkout: none made. Nothing started.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-237-rebase-conflicting-milestone-prs.md
risk: high
questions: 0
