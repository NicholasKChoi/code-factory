# ENG-198 ticket 9 (re-spec 3)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-198-standalone-behind-conflict-resolve.md

## Summary

"Resolve a conflicting base-behind standalone PR without the owner" (Bug, commands, standard risk, ~115 prose LOC, Depends on ENG-184, now integrated). I re-specced it for the two spec gaps in review-8. The owner had already chosen the merge route, and I made the remaining decisions:

1. **A merge undone by the next fork-form rebase.** Before calling `rebase.sh`, the base-behind caller now checks the branch's own commits (those not on `origin/<baseBranch>`, read in the task checkout) for a merge commit.
   - When it finds one, it makes no `rebase.sh` call. It launches a new `base-behind merge` case of the rebase agent, passing the expected tip.
   - The agent merges `origin/<baseBranch>` (never rebases) and resolves only mechanical conflicts. It pushes without force through `push.sh`, so a branch that moved on origin is rejected.
   - A semantic conflict takes the same `(rebase)` rework route as before.
   - The rebase agent's linear base-behind conflict case refuses a PR whose commits hold a merge commit. That answers the reviewer's concern about the old-tip derivation and the verify step.
   - I rejected `--rebase-merges`, which would change `rebase.sh` and is out of scope. I also rejected sending every later base move straight to a merge rework, which would cost an implementer and review per base move, and accepting the cap stop.
2. **When the rework's agent runs.** On an abort, reconcile now only appends the `(rebase)` Rework and sets `rework`. It launches no implementer or docs agent; `run` step 2 of the same pass runs it, or else the next pass that runs gates.
   - Scope now covers the statements this makes untrue: Mode `merge` step 3, Open-PR pass step 1, Lean's two "no agent" sentences and its Rows rule (a non-`low` row set to `rework` waits for a full pass), Rework in place step 2's "relaunch", and `run` step 0.5's `behind:` logging, which now covers the merge form.
   - In a lean pass the rebase agent's launch still runs, because it belongs to reconcile and not to a gate. If `REPO.md` `models` sets the rebase agent to opus, a lean pass defers the launch, and the next full pass calls the PR again at the same base tip.

**Criteria:**
- Scenarios A, B, B-Docs, C and D are kept. B and B-Docs are revised for the launch timing, and D now also requires that a branch with no merge commit still gets the fork-form `rebase.sh` call.
- New Scenario E covers the next base move after a merge rework.
- New Scenario F covers where the rework runs, in three cases: a Mode `merge` pass, an open-PR pass, and a lean pass on a standard row. It also covers the lean opus deferral.
- The criteria on the rule statements, the docs and `test_rebase.py` are kept, with the docs criterion extended to the merge case.

**Other changes:**
- `Unverified assumptions` now lists one item: whether GitHub's `rebase` merge method accepts a branch that holds a merge commit. If it refuses, `merge.sh`'s existing decline handling applies.
- I checked `scripts/run-pass.py` and it stays as is. It runs no reconcile, and it already hands a `rework` row with a PR to a session.

**Risk** stays standard. The change is prose only, adds no new status transition (`in_review` to `rework` already exists through babysit), and moves the implementer launch out of reconcile instead of adding one.

**Branch work that stands:** most of commit 949e5ad. The Aborted bullet and Mode `merge` step 3 change. Everything else listed above is new.

## Diagrams

The cross-component flowchart was updated with the merge-commit decision, the merge form, and the rework running at a gate step instead of inside reconcile.

## Open questions

none

## Overlap

`ticket-lint.py --graph --spec` prints no errors. It prints sibling-overlap warnings, which stand:
- **ENG-187 and ENG-195** on `commands/manage.md` and `docs/guide.md`: both files are `REPO.md` `hubFiles`, so their conflicts are mechanical and get no dependency.
- **ENG-195** on `templates/REPO.md`: ENG-198 does not edit that file. Scope only names `REPO.md` `models`.
- **ENG-202** on `README.md` and `commands/upgrade.md`: this ticket leaves `commands/upgrade.md` unchanged, and ENG-202's README change is a conditional numbering-rule fix, a different section from the elided-agents sentence.

ENG-207 depends on this ticket. Nothing in another ticket deletes or replaces the code this one changes.

Self-check: n/a (standard risk; spec-gate runs it). The searches behind spec-gate items 2, 11 and 17 were run:
- Tests: none read the `behind:` line or the prose.
- Docs: the `launch no agent` and `runs no gate` statements in `commands/manage.md`; the guide's `PR` row, `rebase` row and lean paragraphs; the README.
- Rule statements: the Rebase kind and the Rebases last paragraph.

All are listed in Scope.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-198-standalone-behind-conflict-resolve.md
risk: standard
questions: 0
