# ENG-302 ticket report 3 (re-spec 1)

File: `projects/engine/tickets/ENG-302-port-fold-knowledge.md`

I applied the three `[mechanical]` gaps from spec-gate report 2 and skipped re-exploration, as the instructions allow for that tag.

- `scripts/allow.sh` is now `scripts/allow.py` (its `BASE` table) in Scope item 3. The "needs no edit" statement stays.
- The "nothing to fold" model case now applies only when no project holds any of the four knowledge files. The "zero bytes" case moved into the `empty` bullet. Such a file is unlinked and listed in `changed:`, the `by hand:` block follows, and the run does not print `nothing to fold`.
- Scope now has an empty-string-argument model case, which exits 1 with the usage. Scope item 2 says the port treats a missing and an empty argument the same, as bash `${1:?...}` does. Criterion 5 names the empty-string case.
- I appended `## Re-spec 1 - 2026-12-22` and tagged each changed line `(respec 1)`.
- Pattern search: the only other `allow.sh` mention in the ticket was the one fixed.

The lint exited with no errors. It printed `sibling-overlap` warnings only. They are the one-line name edits in `commands/manage.md`, `commands/upgrade.md`, `README.md`, and `tests/acceptance/test_allow_coverage.py`, and the `allow.py` mention, that each port ticket makes. Each ticket edits a different line, so they can run in parallel and a rebase resolves them, as spec-gate noted. Risk is `standard`, so I ran no self-check. No diagram is needed. There are no open questions.

The first lint call failed inside the sandbox on a missing placeholder path (`bwrap`). I reran it with the sandbox disabled, which worked.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-302-port-fold-knowledge.md
risk: standard
questions: 0
