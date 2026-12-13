# ENG-224 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-224-filers-add-links.md

Both mechanical gaps from `reports/ENG-224-spec-gate-2.md` are folded in:

- **`state` path form:** Scope now says the Links rule in `templates/QUESTIONS.md` states the form once. The path is absolute (`$PROJECT_DIR/...`) or relative to `$FACTORY_DIR`, never the `PROJECT_DIR`-relative `research=` form. The `commands/manage.md` Filing step, `agents/research.md` and `agents/debugger.md` point at that sentence. The Filing step also passes the report path absolute. Criteria 2 and 6 were updated to match.
- **5-link limit stated twice:** Filing and criterion 4 no longer name the number. The report link is "dropped when the item is already at the Links rule's limit". The diagram label was reworded the same way.

I also made the debugger preview link concrete, per the gate's note. It is the URL token of the RCA `Debug branch` field, and only an `https://` token goes in.

I added `## Re-spec 1 - 2026-12-13`. I searched the ticket for leftover "at most 5" and "has 5" wording. The only match is the template Links rule line in Scope, which is the one allowed statement.

Lint: `ticket-lint.py` printed no errors. It printed the same 11 `sibling-overlap` warnings and 1 `review-only` warning as the gate round. They stand for the reasons in the gate report. `manage.md` and `guide.md` are `hubFiles`, so the rebase resolves their overlaps. The other overlaps touch different lines. The `review-only` warning is on prose criteria no test can run.

Type: Feature, unchanged. Open questions: none.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-224-filers-add-links.md
risk: standard
questions: 0
