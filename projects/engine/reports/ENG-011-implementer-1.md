# ENG-011 implementer report 1

- Ticket: tickets/ENG-011-rework-push-owner.md
- Branch: eng-011-rework-push-owner, base origin/main (9caa17e)
- Tip: 35c8d2786b520dd283f924d3bf62ce25436c8e31
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-011-rework-push-owner

## Files touched

- commands/manage.md: Gate order row; Batch gate steps 1, 2, 4 and closing line; new "Recorded PR head" paragraph (`openPRs.<PR>.headSha`); Rebases; babysit expected head, FIXED recording, ESCALATE restart point.
- agents/tech-lead.md: description; Load step 2-3 (new/update marking); Blockers found (update tasks push nothing); open-drafts steps 2-6 (push bottom-up across batch, create only for new, whole-body rewrite, footer from graph rows); Report back lists new/update and pushed SHA.
- docs/guide.md: two sentences that said tech-lead pushes only to open PRs.
- migrations/006-pr-head-sha.md: new, `required: no`, documents the key and fill-on-first-read; changes nothing.
- templates/REPO.md: `stateVersion: 6`.
- CHANGELOG.md: Unreleased entry.
- $FACTORY_DIR/CONTEXT.md (state dir, NOT committed; manager commits it): checkpoint.json key line now names `openPRs.<PR>.headSha` and `rerunTally`.

## Tests

No code changed; no unit tests written (prose ticket). Existing tests: searched `tests/` and `bot/tests` for the edited prose; none depend on it. `tests/acceptance/test_task_clones_migration.py` asserts template `stateVersion` equals the highest migration number: 6 == 006, holds (not run; acceptance belongs to acceptance-test). No pre-existing test edited.

- lint (`commands.lint`): pass.
- unit (`commands.unit`): 71 run, OK, 18 skipped (discord.py absent, known).
- codegen, build: not set.

## Bug regression

The ticket names no regression test and the change is prose only; there is no executable check to run against the base. Not reproduced by a test.

## Mutation checks

None: no tests written.

## Doc claims (reread against the edited text)

- manage.md "Tech-lead is the only agent that pushes a task's rework commits; the implementer commits locally" - agents/implementer.md:101 "Do not push"; agents/docs.md:50 "Do not push"; babysitter pushes only tool-made mechanical fixes, rebase only rewritten branches.
- manage.md "The row's `branchTip` cannot stand in for it: simplify's new tips are recorded there before any push" - manage.md Batch gate step 2 "Record the new tips".
- manage.md "Simplify pushes nothing, for new and update tasks alike" - step 2 brief contains no push.
- tech-lead.md "After a rebase cascade or a babysitter fix a plain push still suffices, because `checkout.sh task` reconciles each task branch onto a moved `origin/<branch>`" - ticket Unverified assumptions (already listed); CHANGELOG "A reused checkout is reconciled with `origin/<branch>`".
- tech-lead.md "an update task's `origin/<branch>` is still the old PR head" - true by the batch rule (tip differs from recorded head); scratch fetch overwrites the local branch from the task checkout (scripts/checkout.sh header lines 12-15).
- guide.md "reach GitHub only when tech-lead pushes them, to open their PRs or to bring an open PR up to a reworked branch" - tech-lead.md steps 3-5.
- migration 006 / CHANGELOG: key semantics match manage.md "Recorded PR head".

## Doc-wording check (criterion 7)

`grep -rn -i "no PRs exist\|already have a PR\|clears the gates\|pushes them to open\|only.*push\|push.*only" commands agents pipelines references docs/guide.md README.md` returns no sentence saying tech-lead pushes only when opening PRs or that no PR exists at simplify. Remaining hits: manage.md:760/773 and tech-lead.md:79 (the new rule), init.md:184, rebase/babysitter descriptions (unrelated).

## Invariant check

- Rules agree across agents: manage.md and tech-lead.md state the same new/update rule, push rule, blocker rule; implementer.md, docs.md, babysitter.md, rebase.md unchanged and consistent; review.md/spec-gate.md/ticket.md "off origin until tech-lead pushes them" still true.
- Merging stays gated: only pushes added; no new create/ready/merge path. `gh pr create` stays in tech-lead, new tasks only.
- State upgrades are never skipped: migration 006 + stateVersion 6.

## Deviations and judgment calls

- ci-wait restart for update PRs is conditioned on `babysit` true, matching the new-PR path and Mode `babysit` ("When `babysit` is false, the factory never watches CI on its own"). Scope's literal text is unconditional.
- tech-lead.md adds "A branch with an open PR is an update even when the manager marked it new", keeping the existing "update an existing PR instead of duplicating it".

## Unverified assumptions added

None.

## Out-of-scope findings

- Stacked update gap: Batch gate step 1 requires every dependency to be in the batch or `integrated`. A reworked upper task whose lower PR is still `in_review` (not `tested`) can never form a batch, so its update is never pushed. Only a reworked bottom task (or one whose dependencies merged) gets updated. Needs a rule letting an update task's dependencies be open-PR rows (and tech-lead's scratch base `origin/<dep>`). Evidence: commands/manage.md:730.
- The `openPRs.<PR>` entry for a merged PR is never removed by any stated step (manage.md `run` step 0.4 only says "Update checkpoint.json (lastBaseSha, openPRs)").

## Status

needs_review
