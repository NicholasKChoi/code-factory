# ENG-057 spec gate 2

Verdict: READY

Read at origin/main (after `git fetch origin`): commands/upgrade.md Permissions check (lines 23-29), commands/manage.md checks-evidence call (line 785) and Auto-merge denial paragraph (1069-1073), scripts/allow.sh (checks-evidence rule at line 40, in the always-allowed list).

Both gaps from gate 1 are closed:
- manage.md keeps `--with-merge`. The `--with-prs --with-merge` criterion is limited to upgrade.md. The agreement criterion names the three needs.
- The Invariants field lists Merging stays gated.
- The "fires regardless of `requireChecks`" and "lists a rule" notes are now in Scope.

Checks:
- Grounded scope: the quoted prose matches the base. upgrade.md names only `gh pr merge`. manage.md's denial paragraph names only `gh pr ready` and `gh pr merge`, with `allow.sh --with-merge`. `--with-prs` is a separate `gh pr create` sentence.
- Criteria: each is observable in the changed prose. No test reads this prose, and none depends on the change.
- Open questions: none.
- Risk low, On merge `none`, no migration: correct, since no REPO.md field or state format changes.
- Docs: init.md needs no edit, as the ticket says.
- Overlap: TASK-GRAPH has no open ticket touching these paragraphs.

Notes (non-blocking):
- The manage.md denial paragraph ends "the command that allows them". The implementer must reword it to cover the checks-evidence call, as Scope says.
