# ENG-141 ticket 9 (re-spec 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-141-merge-denial-handoff.md

## Summary

ENG-141 "Stop the merge-denial handoff from telling the owner to re-run allow.sh when the rule exists". Component: commands. Size: about 105 prose LOC (was 95). Depends on: none. Risk: standard, so spec-gate runs next.

This re-spec folds in both spec gaps from reports/ENG-141-review-8.md and the manager's decisions:

- **Retyped Chore -> Bug.** Source is GitHub issue #188. I also changed Priority from medium to high. Under the template's Bug severity scale this is "main path wrong, workaround exists": auto-merge stops, and the owner can merge by hand.
  - Context now names the cause: the `commands/manage.md` Auto-merge paragraph hands off `allow.sh` without checking for the rule, the prompt examples teach compound calls, and `references/common.md` allows `&&` chains. It says why no test caught this (prompt prose; CLAUDE.md bans wording tests) and that the change is prose only.
  - It ends with `Docs: \`docs/guide.md\` Flow`. That doc describes handoff items only generically ("run a command at a terminal"), which still matches, so no doc change is needed.
  - Two new `(respec 3)` regression scenarios:
    - merge.sh is denied while its current rule is in settings.local.json. The new prose gives no `allow.sh` command; it says the rule exists and names the denied call. The base prose gives `--with-merge` unconditionally.
    - An agent commits and then pushes, making the `push.sh` call its own Bash call. Base common.md allows the `&&` chain.
  - In both, the implementer's report quotes the base prose (file and base SHA) beside the changed prose.
- **common.md carries the rule.** Scope adds a `references/common.md` Shell commands item: a short statement that an allow-listed script call is one command alone in its own Bash call, plus a pointer to `commands/manage.md` "Plugin script calls". The `&&`-chain allowance no longer covers these calls, and the banned-form list is not copied into common.md. There is a new criterion for it, and the CHANGELOG criterion now names the pointer.
- **Handoff wording.**
  - When the rule is present, the handoff says a headless pass cannot get the call approved and asks the owner to report it or run it by hand.
  - The flag list follows `scripts/allow.sh` and includes `--with-run` for `run.sh` and `serve.sh start`.
  - I also added the review's non-blocking suggestion: a missing or unreadable settings file counts as having no rule, which is the safe default that leads to the `allow.sh` handoff.
- The old "Chore:" criterion is kept as a plain "no script/migration/code change; pre-existing tests unchanged" criterion.
- `## Re-spec 3 - 2026-11-22` is appended. Branch work at a833c8a stands. It still needs:
  - the common.md sentence
  - `--with-run` in the flag list
  - the headless wording
  - the unreadable-file case
  - the CHANGELOG update
  - the base-vs-changed prose records in the report

ticket-lint (`--graph`, `--spec /home/choin/git/code-factory origin/main`) exits 0 with no output.

Note for the manager: the TASK-GRAPH row has no type column, so retyping needs no row edit.

## Diagrams

None. The ticket keeps the "no diagram required" line, because the change is prose in one component and outside the control loop.

## Open questions

none

## Overlap

- ENG-142 (allow coverage, `tests/acceptance/test_allow_coverage.py`) stays out of scope here, as before.
- No other ticket deletes or replaces the prose this ticket changes.

## Lint items

Skipped: the ticket is standard risk, so spec-gate runs items 1-17.
