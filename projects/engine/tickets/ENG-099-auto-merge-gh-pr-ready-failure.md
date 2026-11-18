# ENG-099: Auto-merge names the decline class and PR state when `gh pr ready` fails

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 8 (a sentence in commands/manage.md Auto-merge, readers aligned if they contradict it, one CHANGELOG bullet; prose only)
- **Depends on**: none
- **On merge**: none
- **Source**: ENG-096 review (backlog item on commands/manage.md Auto-merge)

## Context

In `commands/manage.md`, `### Auto-merge`, the exit 0 bullet of the `merge-message.sh prepare` call runs
`gh pr ready <n>` and then `gh pr merge`. It mentions a failed or denied `gh pr ready` only to say that
`merge-message.sh clean` still runs. It never says what a `gh pr ready` failure that is not a permission
denial is: which decline class it logs, and what state the PR is left in. The Failed merge paragraph covers
only a non-zero `gh pr merge`, and the `merge-failed` class bullet in Decline line covers only a failed
merge or a preparation failure ("neither `gh pr ready` nor `gh pr merge` ran"). A reader must infer that
the failure is `merge-failed`, that the PR stays a draft, and that no `gh pr merge` ran. This is a
prose-only wording gap; no script or behavior changes. The intended behavior: the failure is a
`merge-failed` decline, the PR stays a draft (a PR that was already ready stays ready), and `gh pr merge`
does not run.

## Scope

- `commands/manage.md`, `### Auto-merge`, the exit 0 bullet of the `prepare` call (and the nearby
  Failed merge and Decline line `merge-failed` bullet): state that a non-zero `gh pr ready` that is not a
  permission denial is not auto-merged this call, runs no `gh pr merge`, is not retried, keeps its current
  state, and is logged under Decline line with the `merge-failed` class. Say what the detail is for it
  (the first line of the `gh pr ready` stderr, matching how a failed merge's detail is given). Extend the
  `merge-failed` class bullet so its definition covers this case. A permission denial stays as the
  permission paragraph says.
- The stack effect: say whether PRs above it fail the `stack` condition, agreeing with how the
  preparation-failure bullet states it.
- Every reader of these statements: grep `commands/`, `pipelines/`, and `agents/` for `Failed merge`,
  `Decline line`, `merge-failed`, and `gh pr ready` and edit only a statement the new rule contradicts or
  leaves wrong. Examples to check: `### Open-PR pass` step 5 (a candidate whose merge failed "already ran
  `gh pr ready`"; a `gh pr ready` failure did not, so it keeps its state like a preparation failure), the
  paragraph at the end of Auto-merge's exit handling ("A PR whose merge failed ... already ran
  `gh pr ready`"), and Batch gate step 5.
- `CHANGELOG.md`, `## Unreleased`: one bullet stating that Auto-merge names the decline class and PR
  state when `gh pr ready` fails.

**Out of scope:** any change to `scripts/` (including `merge-message.sh`), any change to how a decline is
logged, listed, or handed off beyond naming this case, and the permission-denial handling.

## Diagrams

Single-component prose change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Auto-merge states that a `gh pr ready` failure that is not a permission denial logs a `merge-failed` decline, leaves the PR in its current state (a draft stays a draft), and runs no `gh pr merge` and no retry.
- [ ] The Decline line `merge-failed` class definition covers a `gh pr ready` failure and says what its detail is.
- [ ] No statement in `commands/` or `pipelines/` says or implies that a PR whose `gh pr ready` failed is ready for review or that `gh pr merge` ran for it. Open-PR pass step 5 and Batch gate step 5 agree with Auto-merge on this case.
- [ ] A permission denial of `gh pr ready` is still handled by the permission paragraph, not as a `merge-failed` decline.
- [ ] Chore: no behavior changes. Only `commands/manage.md` (and any other doc found to contradict the new statement) and `CHANGELOG.md` change; `git diff --stat` shows no script or test file, and the existing acceptance tests keep their assertions.
- [ ] `CHANGELOG.md` `## Unreleased` has a bullet for this change.
- [ ] No INVARIANTS.md regressions
- [ ] `bash -n` and `shellcheck -S warning` pass over the scripts (unchanged, run as the CLAUDE.md check) and `python3 -m unittest discover -s tests/acceptance` passes.

## Open questions

none

## Rework 1 - 2026-11-17 (review, text)

Findings:
- commands/manage.md:1477-1479 (text): the babysit GREEN paragraph (Mode: babysit) omits a `gh pr ready` failure, unlike Batch gate step 5 and Open-PR pass step 5.

Required fixes:
- [x] Replace that paragraph with exactly: "On GREEN, with `autoMerge.maxMergeRisk` set, merge the PR, pinned per Auto-merge (Head pin), if it qualifies under Auto-merge, or log its decline per Auto-merge (Decline line) if it does not or its commit message preparation, `gh pr ready`, or merge fails. Never merge or un-draft outside Auto-merge."

Gate that bounced: review (tip dba5db5). No other gate has run.
