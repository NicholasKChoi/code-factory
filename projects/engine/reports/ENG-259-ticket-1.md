# ENG-259 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-259-ticket-lint-skip-fenced-headings.md

Summary: Bug (standalone, component scripts, standard risk, ~15 LOC, no dependencies). `scripts/ticket-lint.py` `lint` builds `h2` from every line starting with `## `, so a fenced `## Rework 9` line breaks numbering. `section` has the same unfenced scan, so the ticket covers both. Scope uses the `verdict.fence_map` rule. Criteria cover:
- backtick and tilde fences;
- fenced section names not tripping the appears-N-times check;
- a fenced `## ` line not ending the Scope section for the spec checks;
- headings after a closed fence still being checked;
- existing tests unchanged.

Docs line names `templates/ticket.md`. No scratch checkout was made.

Diagrams: none (one-line "no diagram required").

Open questions: none.

Overlap: the lint's `sibling-overlap` warning vs ENG-254 stands. ENG-254 only calls `ticket-lint.py` as a subprocess and does not edit it, so they can run in parallel. ENG-260 touches a different file.

Type: launch Type Bug, written Type Bug.

Lint: ran `ticket-lint.py --graph --spec` and got no errors, only the sibling-overlap warning above.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-259-ticket-lint-skip-fenced-headings.md
risk: standard
questions: 0
