# ENG-057 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-057-upgrade-permissions-check-checks-evidence.md
Lint: clean.

Summary: Bug, component commands, risk low, about 15 lines of prose, no dependencies, On merge none. Root cause: commands/upgrade.md Permissions check detects only a missing `gh pr merge` rule, while scripts/allow.sh already adds the checks-evidence.sh rule (idempotent), so no allow.sh change is needed. Fix: the check also fires on a missing checks-evidence.sh rule (each rule looked up independently across both settings files); manage.md Auto-merge denial paragraph also covers a denied checks-evidence.sh call; CHANGELOG entry. Prose-only criterion with a discriminating scenario (merge rule present, checks-evidence rule absent).

Diagrams: none required.
Open questions: none.
Overlap: none with open tickets. Out of scope noted: plugin path changing across a plugin update would still leave a stale rule.
No scratch checkout created.
