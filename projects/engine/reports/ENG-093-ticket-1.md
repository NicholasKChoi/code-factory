# ENG-093 ticket report 1

**Verdict: no ticket written.** The wrong name `/code-factory:allow` is not in any shipped doc at `origin/main`, so there is nothing for a Chore to fix.

## What I searched

At `origin/main` (after `git fetch`), `git grep -n -i -E 'code-factory:allow|/allow[ \`.,)]|rerun.*allow'` over the whole repo: `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, README, CHANGELOG, `scripts/`, `tests/`, `migrations/`.

- Zero hits for `/code-factory:allow` or a bare `/allow` command.
- Every `allow` reference in `CHANGELOG.md`, `commands/init.md`, `commands/manage.md`, `commands/upgrade.md`, `migrations/005-task-clones.sh` and the tests names `scripts/allow.sh` or `allow.sh`, the real script.
- `commands/` holds only `init`, `manage`, `managers`, `new-project` and `upgrade`, which confirms there is no allow command.
- The ENG-088 CHANGELOG entry at `origin/main` already reads "owners rerun `scripts/allow.sh`". The ENG-088 implementer corrected it (ENG-088-implementer-10.md lines 144 and 166).

## Where the wrong name still appears

All of these are factory state, not plugin files:

- `.claude/code-factory/projects/engine/tickets/ENG-088-simplify-must-run-skill.md` line 53 (Scope, CHANGELOG item). ENG-088 is `integrated` (PR 140), so this is history.
- `.claude/code-factory/projects/engine/reports/ENG-088-spec-gate-6.md` and `ENG-088-spec-gate-7.md`, and `ENG-088-implementer-10.md` (which only records that the command does not exist).
- `.claude/code-factory/BACKLOG.md` line 9, the item that triggered this ticket.

## Recommendation

Drop BACKLOG item (line 9, "commands/ has no /code-factory:allow command ..."). No code or doc change is needed. A CHANGELOG bullet would be wrong too, because no plugin user sees a change. If you want the ENG-088 ticket file's line 53 corrected for tidiness, that is a manager edit and not a ticket.

## Other
- No scratch checkout created. No overlap with ENG-092. No open questions.
