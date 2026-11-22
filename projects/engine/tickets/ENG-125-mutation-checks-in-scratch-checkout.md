# ENG-125: Mutation checks run in a scratch checkout of the task branch, not the task checkout

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/**`, `references/**` match `agents/implementer.md`, `agents/acceptance-test.md`, `references/common.md`: where a mutation check runs, how its scratch is set up, and what a failed `scratch` call returns must read the same in the shared Tests section and in both agents that run it, each in its own verdict vocabulary)
- **Unverified assumptions**: none
- **LOC estimate**: 40 (prose only: `references/common.md` Tests, `agents/implementer.md` Unit tests and Report back, `agents/acceptance-test.md` Run and Report back, `CHANGELOG.md`)
- **Depends on**: ENG-124
- **On merge**: none
- **Source**: GitHub issue #178; discovery/standalone-2026-11-21-12.md

## Context

Implementer and acceptance-test break production code in the task checkout (`agents/implementer.md` Unit tests, `agents/acceptance-test.md` Run) and undo the break by hand, so an interrupted or forgotten undo leaves a break in the checkout the branch is committed from, and `git add -u` can commit it ("Never commit a break" is the only guard). Running each break in a scratch checkout of the branch, as the Bug regression-at-base step and review already do, keeps the task checkout free of breaks by construction; `scripts/checkout.sh` `scratch` is a fresh clone at the branch's committed tip with no installed dependencies and none of the task checkout's uncommitted or gitignored files, so the agent has to bring the working tree and dependencies over itself. This changes prompt prose only: no behavior the factory's users see, no script.

## Scope

End state after ENG-124: the common.md Tests mutation paragraph and the two agents' mutation paragraphs and Report back "Mutation checks" items require a rejected-alternative mutation and name the alternative substituted. Edit those same paragraphs; do not restate what ENG-124 adds.

- `references/common.md` Tests, mutation-check paragraph: a mutation check runs in a scratch checkout of the task branch (`checkout.sh scratch`, `<ref>` the branch, the branch and any dependency branch listed, as `agents/review.md` Setup does), never in the task checkout; the scratch is removed afterward (a failed remove is deferred cleanup, common.md Checkouts). A non-zero exit from `scratch` stops the checks and is reported as the agent's blocked verdict with the script's message: `blocked` for the implementer, BLOCKER for acceptance-test, matching common.md Checkouts' "`blocked`, or as your role's BLOCKER-style verdict". (respec 1)
- `agents/implementer.md` Unit tests, mutation paragraph: run the breaks in that scratch, named `mutate-<id>`. State these steps, in order (respec 1):
  1. Before creating the scratch, record the task checkout's state: the `git status --porcelain --untracked-files=all` listing and a hash of its tracked diff against `HEAD` (for example `git diff --binary HEAD | git hash-object --stdin`). Status alone misses a further edit to a file already listed as modified, so both are taken.
  2. Bring the task checkout's working tree into the scratch: for every path that listing names, the scratch ends with the task checkout's version: modified, added, and untracked files copied in; deleted files deleted; a rename's old path deleted and its new path copied. Then commit that state in the scratch with explicit paths (never `-A`), so each break can be reset to it. The commit stays in the scratch and is never fetched back.
  3. Provision the scratch: install its dependencies with the repo's own dependency install (the package manager's lockfile install, plus anything `REPO.md` `## Tooling gaps` names), run `commands.codegen` when set so gitignored generated files the tests need exist, and run `commands.acceptanceSetup` when set and an acceptance spec is under check. Run every command in the scratch through `run.sh <scratch>` (it loads `commands.shellSetup`). Never link to, point at, or write into the task checkout's installed dependencies. When the dependencies or harness cannot be provisioned in the scratch, the checks are `blocked` with the failing command and its output; never fall back to the task checkout.
  4. For each break: make it, run the test, confirm it fails on its own check (ENG-124's rule and the existing row/case/assertion rule are unchanged), then reset the file in the scratch (`git checkout -- <file>`, then `git diff --exit-code`) before the next break, so breaks never stack.
  5. Remove the scratch, then take the step 1 record again in the task checkout and confirm both parts are identical.
  The "undo the break" and "Never commit a break" wording is revised to match: a mutation check never edits the task checkout. Do not cite the Bug `regress-<id>` step as the model for provisioning (it provisions nothing); it stays the model only for creating and removing a scratch. The acceptance-spec paragraph and the Bug regression-at-base paragraph stay as they are, except that the acceptance-spec paragraph's "same as to a unit test" still holds.
- `agents/implementer.md` Report back, Mutation checks item: say the checks ran in the `mutate-<id>` scratch, give the step 1 record taken before and after and that they match, and name the provisioning commands run in the scratch. Replace "confirmation it was undone" with the scratch reset. Keep ENG-124's per-choice alternative naming. (respec 1)
- `agents/acceptance-test.md` Run and Report back: the same steps and record, since its mutation paragraph (including `git checkout -- <file>` and `git diff --exit-code` on non-test files) restates the rule; the scratch name is `mutate-<id>`, its uncommitted tests are brought over by step 2, and a non-zero `scratch` exit or a scratch it cannot provision is a BLOCKER with the script's message or the failing command, in its existing vocabulary (no `blocked` status). Its Commit section's "Never edit non-test files" stays true. (respec 1)
- Other statements of the mutation rule: grep `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/` for "mutation" and "break" and fix any the change makes untrue; the search at ticket time found `agents/review.md`, `agents/spec-gate.md`, and `agents/ticket.md` mentions that only consume the record or already use a scratch (`ticket-<id>`), so expect no change there. Check `references/common.md` Processes (the acceptance-spec exception) still reads true.
- `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** the rejected-alternative requirement and per-break reporting (ENG-124 and a separate item), any script (no new `checkout.sh` mode), a test of prompt wording (CLAUDE.md forbids one), changes to review's checks.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `references/common.md` Tests states that a mutation check runs in a scratch checkout of the task branch and never in the task checkout, that the scratch is removed afterward, and that a non-zero `scratch` exit is reported in each role's own blocked verdict with the script's message. (respec 1)
- [ ] `agents/implementer.md` and `agents/acceptance-test.md` each tell the agent to run its mutation checks in a scratch checkout named `mutate-<id>`; neither still tells the agent to break and undo production code in the task checkout.
- [ ] Each of the two agents tells the agent to make the scratch's working tree match the task checkout's for every path `git status` lists, deletions and renames included, and to commit that state in the scratch before the first break. (respec 1)
- [ ] Each of the two agents tells the agent how the scratch is provisioned (its own dependency install, `commands.codegen` when set, `commands.acceptanceSetup` when set for an acceptance spec, all through `run.sh <scratch>`), forbids using the task checkout's installed dependencies, and makes an unprovisionable scratch a stop in its own vocabulary (`blocked` for the implementer, BLOCKER for acceptance-test); neither cites the `regress-<id>` step as the provisioning model. (respec 1)
- [ ] Each of the two agents tells the agent to reset each break in the scratch before the next one. (respec 1)
- [ ] Each agent records the task checkout's status listing and tracked-diff hash before the checks and again after, and its Report back gives both records and says they match; ENG-124's per-choice alternative naming is still present. (respec 1)
- [ ] No agent, command, pipeline, reference, or doc states where mutation checks run, or which verdict a failed scratch returns, in a way the change makes untrue. (respec 1)
- [ ] `python3 -m unittest discover -s bot/tests` and `python3 -m unittest discover -s tests/acceptance` pass with every pre-existing test keeping its assertions; no test asserts prompt wording.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-21

- Underspecified: Scope claimed the scratch is provisioned like the `regress-<id>` scratch (which provisions nothing), the copy-in missed deletions, renames, and gitignored generated files, breaks had no reset inside the scratch, acceptance-test was told to return `blocked` (its verdict is BLOCKER), and the "unchanged task checkout" report had no baseline.
- Changed: Scope now states the steps in order (record, copy and commit in the scratch, provision through `run.sh` with `codegen` and `acceptanceSetup`, reset each break, remove and compare), each role's own blocked verdict, and the before/after record; criteria split per rule and tagged.
- No branch work exists; nothing to keep.
