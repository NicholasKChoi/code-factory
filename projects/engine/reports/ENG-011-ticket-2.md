# ENG-011 ticket 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-011-rework-push-owner.md

## Summary

"Name tech-lead as the pusher of rework commits to a branch with an open PR". Bug, component commands, Milestone none, Risk high, about 70 prose lines (up from 45 because of the migration), Depends on none. Changes:

- **Owner answer:** tech-lead rewrites the whole PR body on an update and keeps nothing from the old body. This is now in Rule, Scope and criterion 2. Keeping owner edits to the body is listed as out of scope. The Open questions entry is deleted, so Open questions is `none`.
- **Gap 2, when a task is an update:** an update is a `tested` task with an open PR whose branch tip differs from the PR head SHA the manager last recorded. Otherwise the batch gate skips it.
- **Gap 3, stack footer:** the footer lists every open PR in the dependency stack, taken from the graph rows, not only the PRs in the batch.
- **Gap 4, mixed batches:** pushes go bottom-up across the whole batch, and only new tasks get `gh pr create`.

Criteria 1-4 and 8 are tagged `(respec 1)`. The criteria now cover:
- update versus skip, and where the recorded head lives and what writes it
- plain push, no second PR, whole body rewritten
- the footer lists the whole open stack
- mixed-batch order
- blockers or hotspots push nothing, and a non-fast-forward is a human-stop
- CI and rebase after an update push
- a doc-wording grep
- the migration and the `stateVersion` bump
- CHANGELOG, lint and unit
- invariants

The ticket lints clean.

## A decision you should check: where the recorded PR head lives

The gate assumed the row's `branchTip` could hold the recorded PR head. It cannot. At origin/main, manage.md Batch gate step 2 (Simplify) says "Record the new tips" for local commits, so `branchTip` is also written for local-only commits.

So Scope puts the recorded head in a new key under `checkpoint.json` `openPRs.<PR>`, next to `rerunTally`. The manager writes it after each tech-lead push, after a babysitter FIXED, and after each rebase. When the key is missing, the manager fills it once from `gh pr view --json headRefOid`. The babysit "expected head SHA" reads the same value.

That is a change to the state file format, so CLAUDE.md requires a migration in `migrations/` (next free number, `required: no`) and a `stateVersion` bump in `templates/REPO.md`. Both are now in Scope and criterion 8.

If you prefer no state change, the alternative is to read the PR head live with `gh pr view` every time. That would mean another re-spec.

## Diagrams

One state diagram, updated: it adds the skip transition (tip equals the recorded head) and shows the head being recorded on update and on rebase.

## Open questions

none

## Overlap

- **ENG-012** also edits agents/babysitter.md, on different lines. There is no conflict, but whichever ticket lands second may need a rebase. This is noted in Scope.
- **`stateVersion`:** any other ticket that bumps it first changes ENG-011's migration number. Scope says to use the next free number.
- I checked no other ticket for overlap during this re-spec. The gate found no overlapping open ticket in TASK-GRAPH.

## Checks run

- `ticket-lint.py`: clean.
- I confirmed the quoted base text exists at origin/main: "No PRs exist yet, so nothing is pushed", "Skip tasks that already have a PR", "Restart babysitting after it clears the gates", and the `openPRs.<PR>.rerunTally` usage. All are in commands/manage.md.
- No scratch checkout was made.
