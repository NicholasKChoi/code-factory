# ENG-075 ticket 2 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-075-upgrade-warn-missing-script-allow-rules.md

- Finding 1: Scope now includes the `commands/init.md` Permissions `--with-prs` bullet (says it also allows `push.sh`, which passes any argument to `git push`). The upgrade prose requirement no longer claims init recommends `push.sh`; it says `push.sh` is broad and the owner can decline by omitting `--with-prs`. Docs grep widened to `allow.sh` and `--with-prs` in `commands/`, `docs/`, `README.md`. The sweep also found `manage.md` denial handling and the `allow.sh` header comment (which says `--with-prs` is only `gh pr create`); both are left out of scope.
- Finding 2: flags are the union of what the missing rules need, `--with-prs --with-merge` for any merge gap. Criteria added for a merge-only gap, for the flag union, and for the init bullet.
- LOC estimate raised to 16. Re-spec 1 section appended. No open questions.
- Lint: `ticket-lint.py` printed no errors.
