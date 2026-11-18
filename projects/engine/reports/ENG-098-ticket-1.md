# ENG-098 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-098-auto-merge-single-quote-body-file-and-trailer.md

Chore, component commands, Milestone none, priority low, risk standard, about 12 lines, no dependencies. Prose only.
Scope: in commands/manage.md Auto-merge, single-quote the `<trailer>` argument of the prepare call and the `--body-file` value (each `'` written as `'\''`), plus a CHANGELOG Unreleased bullet.

Test pins in tests/acceptance/test_merge_message.py that change:
- the `PREPARE` constant, which feeds the prepare PROSE row and the ordering check;
- the PROSE row for `--subject "<subject>" --body-file <path>` exactly when printed;
- the PROSE row for "taken from those lines. Pass the subject ... single-quoted".

Pins that stay: `CLEAN`, the clean-after-merge row, the preparation-failure rows, the permission-paragraph row, and `TECH_LEAD_PROSE`.
New pins are required for the body-file and trailer quoting, with a mutation criterion.

Diagram: none (one-line "no diagram required").
Open questions: none.
Overlap: ENG-096 edits Open-PR pass step 5, a different passage. ENG-097 edits scripts/merge-message.sh, which this ticket leaves alone. No other overlap.
Lint: ticket-lint.py passes with no output.
I did not make a scratch checkout or run the mutation check; the criterion leaves that to the implementer.
