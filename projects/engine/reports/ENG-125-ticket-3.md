# ENG-125 ticket (3): re-spec 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-125-mutation-checks-in-scratch-checkout.md

## Summary

"Mutation checks run in a scratch checkout of the task branch, not the task checkout". Chore, component agents, standard risk, about 40 lines of prompt prose (`references/common.md` Tests, `agents/implementer.md` Unit tests and Report back, `agents/acceptance-test.md` Run and Report back, `CHANGELOG.md`). Depends on ENG-124 (spec_ready, not integrated): Scope edits ENG-124's end-state paragraphs. All five blocking gaps from spec-gate-2 are folded in. The criteria cover: where checks run; the `mutate-<id>` name; making the scratch match the task checkout's working tree (deletions and renames included) and committing that state in the scratch; provisioning (own dependency install, `commands.codegen`, `commands.acceptanceSetup`, through `run.sh <scratch>`, never the task checkout's dependencies); resetting each break; the before/after record of the task checkout (status listing plus tracked-diff hash); each role's own blocked verdict; no stale statement elsewhere; unchanged test suites; and invariants.

## How each spec-gate-2 gap was folded in

1. Provisioning: Scope step 3 names a single path. The agent installs dependencies in the scratch with the repo's own install (lockfile install plus REPO.md `## Tooling gaps`), runs `commands.codegen` when set, and runs `commands.acceptanceSetup` for an acceptance spec, all through `run.sh <scratch>`. The task checkout's installed dependencies are forbidden. If provisioning fails, the check stops: `blocked` for the implementer, BLOCKER for acceptance-test. The `regress-<id>` step is no longer cited as the provisioning model.
2. Copy step: the scratch ends with the task checkout's version of every path in `git status --porcelain --untracked-files=all`, with deletions and renames applied. Gitignored generated files come from running `codegen` in the scratch.
3. Break reset: the copied state is first committed in the scratch with explicit paths. This is needed because spec-gate's proposed `git checkout -- <file>` alone would revert a copied-in uncommitted file to the branch tip. Each break is then reset with `git checkout -- <file>` plus `git diff --exit-code` before the next.
4. Vocabulary: common.md and acceptance-test use each role's own verdict (`blocked` / BLOCKER), as common.md Checkouts already words it.
5. Baseline: the agent records the status listing and a hash of `git diff --binary HEAD` before the scratch is made, and again after it is removed. The report gives both. The hash was added because porcelain status does not change when a file already listed as modified is edited again.

## Diagrams

None (single component, not a control loop).

## Open questions

none

## Overlap

ENG-129 (Mutation record keyed by break, needs_spec) depends on ENG-125 and will edit the same Report back items. ENG-124 is the dependency whose end state this ticket edits. There is no deletion overlap.

## Lint

`ticket-lint.py --graph --spec origin/main`: no errors, no warnings. This ticket is standard risk, so the spec-gate item walk was skipped; spec-gate runs on it.
