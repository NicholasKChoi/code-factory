# ENG-247 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-247-batch-gate-steps-2-4-routing-tables.md

Branch: eng-247-batch-gate-steps-2-4-routing-tables; base main (c04359b).

Summary: "Batch gate steps 2 to 4 and Stale PR body read as routing tables". Type Chore (prose only, no visible behavior change), Milestone M6 (criteria M6.2, M6.6), component commands, Risk standard, depends on none, about -2.7 KB in `commands/manage.md`. Scope covers the simplify step and its Proof check (pointer to `simplify-proof.sh`'s header plus an exit-code table, with the rule-preserving brief sentence kept), the Suite table, the Tech-lead re-check and verdict tables, Record origin's tip, and Stale PR body. It excludes step 1, Recorded PR head, step 5, and every other section. Criteria: tests stay green, size cut, every route kept once, the brief's rule-preserving sentence kept, and restatements replaced by pointers. No test asserts wording.

Diagrams: none (single-component, prose).

Open questions: none. Overlap: none with open tickets. Step 1 and step 5 text is left to the other outlines. Headings that other text points at are kept.

Lint: `ticket-lint.py --graph --spec` reports no errors. One warning, `review-only`, stands: the criteria cover prompt prose that no test can run.

Items 1 to 15 and 17 are not run (the ticket is Risk standard, so spec-gate does it).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-247-batch-gate-steps-2-4-routing-tables.md
risk: standard
questions: 0
