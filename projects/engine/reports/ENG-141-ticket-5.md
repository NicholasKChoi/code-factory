# ENG-141 ticket (report 5, re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-141-merge-denial-handoff.md

## Summary

ENG-141, "Stop the merge-denial handoff from telling the owner to re-run allow.sh when the rule exists". Chore, component commands, Risk standard, prose only, LOC 95 (was 80). No dependencies. This re-spec folds in both gaps and the CHANGELOG note from spec-gate report 4, all checked at origin/main:

- **Command substitution inside an argument (gap 2).** The call-shape rule now bans a command substitution anywhere in an allow-listed script call, including inside an argument. The inner script is called on its own first, and the value it prints is passed as a literal argument. Scope now lists the three `ticket-lint.py --spec "$(bash .../code-repo.sh ...)"` sites (`agents/spec-gate.md` check step, `agents/ticket.md` Lint, `commands/manage.md` spec step). The Unverified assumption now names a command substitution in an argument as a compound form the check denies.
- **`commands/init.md` (gap 1).** The step 1 block is added to the `locate.sh` sites with a stated rewrite. When a state-dir argument is given, that argument is `FACTORY_DIR` and `locate.sh` is not called. Otherwise `locate.sh` is called on its own and its printed path is used. `init-state.sh` stays a separate call.
- **CHANGELOG.** A Scope bullet now asks for a `CHANGELOG.md` `## Unreleased` entry.
- **Criteria.**
  - The shorthand/wrap/chain criterion is widened to cover a substitution in an argument (`respec 2`).
  - Three new `respec 2` criteria: the argument-substitution ban plus the split `ticket-lint.py` sites; the init.md argument-first behavior; the CHANGELOG entry.
  - Added `## Re-spec 2 - 2026-11-22`.

## Diagrams

None. Single-component, prose-only change outside the core control loop.

## Open questions

None.

## Overlap

None with open tickets. Out of scope still excludes `tests/acceptance/test_allow_coverage.py`, which belongs to a separate ticket.

## Notes

- `code-repo.sh` has no allow rule in `scripts/allow.sh`. Once its call is split out, it may stop for approval in a headless run, as the nested form can today. Adding the rule would change `allow.sh`, which this ticket keeps out of scope, so Out of scope now names it. If headless spec-gate or ticket runs should never stop on this call, the rule needs its own follow-up ticket.
- `agents/retro.md` already states part of the call-shape rule for `drive-cost.py`, and its wording agrees with the new rule. I left it as is.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>` exits 0 with no errors or warnings. The ticket is `standard` risk, so it skips the self-check and spec-gate runs on it.
