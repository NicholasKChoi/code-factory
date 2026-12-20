# ENG-258 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-258-lower-manage-limit-to-120000.md

Summary: "Lower MANAGE_LIMIT to 120000 after trimming any remaining shortfall". Type Chore (launch Type kept; the change alters no visible behavior), component commands, Milestone M6, risk standard (the plan said low, but `commands/manage.md` is prose every pass reads and the ticket may trim it, so I took the higher tier). LOC about 1. Depends on ENG-246 to ENG-257. Covers M6.1 (file at most 120,000 B, `MANAGE_LIMIT = 120000`) and M6.5 (full acceptance suite and `test_allow_coverage.py` pass, no assertion edited). Scope lists the J-owned sections (Plugin script calls, Owner questions, Commits, Final summary outside Needs you, Rules, status), about 13 KB at base. The split condition is stated: if the integrated file is more than about 3 KB over 120,000 B, the trim becomes its own ticket ahead of this one and this one stays a one-constant change.

Diagrams: none (the single-component sentence).

Open questions: none.

Overlap: none. The sections other tickets own are out of scope except for deduplicating a rule they left stated twice.

Lint: `ticket-lint.py --graph --spec` prints no errors. It prints one `review-only` warning on the "no diff outside `MANAGE_LIMIT`" criterion. The criterion is a diff check, and a prose Chore has no test to name for it, so the warning stands.

Self-check: risk is standard, so spec-gate runs it, not this agent.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-258-lower-manage-limit-to-120000.md
risk: standard
questions: 0
