# ENG-125 implementer report 5

- Branch: eng-125-mutation-checks-in-scratch-checkout, tip d2cf731539146e28604989db321fe26968f3a859
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-125-mutation-checks-in-scratch-checkout
- Base: origin/main 8dec12f (ENG-124 merged)

## Files touched
- references/common.md: Tests gets a paragraph: mutation checks run in a scratch of the task branch, removed afterward, non-zero `scratch` exit reported as blocked/BLOCKER per role.
- agents/implementer.md: Unit tests mutation paragraph now has the 5 steps (record, copy and commit, provision, reset each break, remove and compare); Report back Mutation checks item updated.
- agents/acceptance-test.md: Run mutation paragraph and Report back, same steps, BLOCKER vocabulary.
- CHANGELOG.md: one Unreleased entry.

## Tests
- `python3 -m unittest discover -s bot/tests`: 114 run, OK, 37 skipped (discord.py absent locally). No test added or edited (prose only, CLAUDE.md forbids wording tests).
- Acceptance suite not run (acceptance-test's). Lint and build not run: no script changed; no codegen.
- Mutation checks: none (no test written).

## Doc claims
- common.md Tests: "A mutation check runs in a scratch checkout of the task branch, never in the task checkout ... A non-zero exit from `scratch` stops the checks and is reported in the role's own blocked verdict" matches the two agents' step 3.
- Agents' commands use `checkout.sh scratch "$PROJECT_DIR" mutate-<id> <branch> <branch>`, the same argument shape as review.md Setup line 21.

## Other statements checked
- grep for mutation/break in agents, references: review.md, spec-gate.md, ticket.md only consume the record or use `ticket-<id>` scratch; no change. common.md Processes acceptance-spec exception ("mutation-checks it") still true. Did not grep commands/, pipelines/, docs/ for "mutation" beyond the initial grep, which listed only agents/ and references/ files.
- The implementer's acceptance-spec paragraph ("same as to a unit test") and the Bug regression-at-base paragraph are untouched.

## Invariant check
Rules agree across agents: where checks run, scratch setup, and failed-scratch verdict read the same in common.md and both agents, each in its own vocabulary.

## Unverified assumptions added
none

## Out-of-scope findings
none

## Status
needs_review
