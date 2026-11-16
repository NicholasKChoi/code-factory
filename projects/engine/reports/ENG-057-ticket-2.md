# ENG-057 ticket 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-057-upgrade-permissions-check-checks-evidence.md

Folded in the spec-gate findings:
1. manage.md keeps `allow.sh --with-merge` and does not add `--with-prs`. The `--with-prs --with-merge` criterion is limited to upgrade.md. The agreement criterion now reads "both files name `checks-evidence.sh`, `gh pr ready` and `gh pr merge`".
2. Invariants now lists "Merging stays gated", and the final criterion cites it.
3. The new check fires regardless of `requireChecks`, with a criterion for it. "Lists a rule" is defined as any `permissions.allow` entry containing `checks-evidence.sh`.

Changed criteria are tagged `(respec 1)` and a `## Re-spec 1` section is appended. Lint is clean. No open questions, no diagrams, and no overlap with other tickets. Size is unchanged, about 15 lines of prose.
