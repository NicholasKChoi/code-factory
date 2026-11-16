# ENG-031 review 1

- Branch: eng-031-stacked-rework-batching, tip 341ba912834303c8aa943878844e003031780c8c
- Base: origin/main 95c41777dda9875154d5af0e306593323507d1c5 (not stacked)
- Mode: full review (first review)
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. (respec 1) Scenario read against step 1 - **pass**. commands/manage.md:761-766: lower `in_review`, tip == recorded head, no own dependency in the batch, and upper is an update, so the dependency is satisfied as base-only and the batch is the upper task alone. Lower in another status (`rework`, `in_progress`, `needs_review`, `blocked`, ...) or tip != recorded head: manage.md:769-771 "Any other dependency leaves the task unbatched this pass". (A lower `tested` update is the existing in-batch path, not this rule; a lower `tested` row whose tip equals its head is skipped, so the upper stays unbatched.)
2. (respec 1) New-task rule and unchanged Graph rule - **pass**. manage.md:766-769. Agrees with manage.md:399-400 (Graph rule, unedited) and pipelines/standalone.md:33.
3. (respec 1) Dependency with its own dependency in the batch is never base-only; missing recorded head filled first - **pass**. manage.md:764-766 and the Recorded PR head paragraph, manage.md:829-831 ("also for a dependency's PR whose task is not itself a batch candidate").
4. (respec 1) What a base-only branch is not subjected to - **pass**. manage.md:772-775 lists not simplified, nothing rebased onto it, not suite-tested on its own, not pushed, no PR created or edited, not re-marked, not recorded as pushed, not in the batch name or the risk list; repeated at steps 2 (790-791), 4 (802-805).
5. (respec 1) Marker verbatim in both places - **pass**. manage.md:803 and agents/tech-lead.md:21 both read `**base** (open PR #<n>, not pushed)`.
6. (respec 1) Tech-lead handling - **pass**. Scratch lists base-only (tech-lead.md:23-28); combined diff and no-commits check start at the bottom base (30-37); excluded from flags (41), the all-`low` check (57), Untested hotspots (64-65); never pushed (89), PR never created or edited (101); stack check requires `git merge-base --is-ancestor <base-only> <member>` (81-84); report never lists it (204).
7. One definition across run step 5, step 1, Checkouts row, tech-lead description and Load - **pass**. manage.md:463, 668-669, 756-775; tech-lead.md:3, 18-35. Grep of commands/, agents/, pipelines/, references/ found no conflicting statement.
8. Doc search for the old only-rule - **pass**. Remaining hits of "in the batch or `integrated`" (manage.md:761, tech-lead.md:99) are followed by or scoped to the base-only/new-task rule; "every branch in the batch" (manage.md:463) adds "plus each base-only branch". No hits in docs/guide.md or README.md.
9. (respec 1) manage.md hunks only in Batch gate, run step 5, Checkouts tech-lead row - **pass**. Four hunks: 460 (Checkouts row), 665 (run step 5), 752 and 771 (Batch gate steps 1-4), 808 (Recorded PR head, inside `## Batch gate` before `### Auto-merge`).
10. `commands.lint` and `commands.unit` pass; CHANGELOG entry - **pass**. Lint exit 0 (shellcheck ran); unit: 71 run, OK, 18 skipped (discord.py absent). CHANGELOG.md `## Unreleased` has the entry; each sentence checked against the prose.
11. No INVARIANTS.md regressions - **pass** (below).

## Invariants touched

- Rules agree across agents: holds. Batch definition, marker, and base-only exclusions agree between manage.md and tech-lead.md; suite.md (top branch only, top SHA) is unaffected and consistent with step 3's "contains any base-only branch"; Graph rule (manage.md:399) and pipelines/standalone.md:33 unchanged and consistent with the new-task rule.
- Merging stays gated: holds. No new `gh pr create`, ready, or merge path; base-only branches are explicitly never pushed or PR-edited.
- Plugin paths stay portable: holds; no new paths.
- State upgrades: not touched (no REPO.md field, state file format, or layout change).

## Spec checklist

- Key surfaces: no name changes (`headSha`, `openPRs`, statuses used as defined). Pass.
- Out of scope (CONTEXT.md, PROJECT.md, ticket): nothing from the ticket's Out of scope implemented (no new-task stacking on unintegrated deps, no handling of unsettled tips beyond leaving unbatched, rebase agent untouched). Pass.
- No open question answered with a constant: PROJECT.md has none. Pass.
- Names: "base-only" states intent. Pass.
- Engine invariants items: covered above.

## Doc claims checked

- tech-lead.md:26-28 "It fetches origin and each listed branch into the scratch": true, scripts/checkout.sh cmd_scratch clones origin and calls branch_source/fetch_branch for each listed branch (checkout.sh:304-329, 619-622). A base-only task's checkout still exists (in_review rows are live; `clean` removes only retired rows), and otherwise falls back to origin/<branch>, which equals the tip by the base-only condition.
- manage.md:795 "the top-of-stack SHA, which contains any base-only branch": true by the step 1 condition that it sits below every member.
- tech-lead.md:98-100 "A new task never stacks on a base-only branch": true by manage.md:761 ("For an update task only").
- CHANGELOG sentences: each matches the prose.

## Type: Bug

The implementer's report records no regression test failing at base. The ticket's Evidence states the rule is prose run by a model and no test reads it, and its criteria are prose readings; no regression test is possible in this repo for this change. Not filed as a `test` finding since no setup could produce one; see the note below.

## Linter

`commands.lint` exit 0 with shellcheck present. No findings (no script changed).

## Review bot

REPO.md has no `reviewBot` block; skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no UI.

## Bot reconciliation

None (no review bot).

## REPO.md Review checklist

- Every diff: no REPO.md field change; no migration needed; no plugin paths added; rule agreement grep done (above); CHANGELOG entry present.
- Engine prompts: each new step traced. Base-only identification: manager, from graph rows, task checkout tip (`git -C <task checkout> rev-parse`, checkout exists for an in_review row), and `checkpoint.json` headSha (filled by `gh pr view` when absent). Tech-lead input: the marker in the launch list (manage.md step 4). Scratch: checkout.sh scratch resolves the branch locally or from origin. No question dialogs, no writes outside the repo, no `.git/worktrees` writes.
- Scripts, Bot, Hook sections: not touched.

## Non-blocking notes

- manage.md:790-791 "the member above it is simplified with nothing to rebase onto": when that member is `low` risk the earlier "Skip `low` risk tasks" still applies; a reader reconciles it, but "is simplified as usual" would avoid the overlap.
- tech-lead.md:30-31 "the bottom member" assumes one bottom; a batch with two independent stacks each over its own base-only branch has two. The pre-existing combined diff (`merge-base origin/<baseBranch> <top>`) already assumes one linear stack, and the stack check catches a non-linear one, so this is not new.
- Several added lines exceed the surrounding ~100-column wrap (tech-lead.md:57, 85, 89, 204; manage.md:795, 805), matching some pre-existing long lines; cosmetic.
- Bug-type tickets that change only prompt prose cannot meet the "regression test fails at base" rule; the ticket template or review.md could say what stands in for it (a scenario reading criterion, as here).

## Coverage

Reviewed: commands/manage.md (Checkouts, run step 5, Graph rules, Batch gate in full incl. Recorded PR head), agents/tech-lead.md (full), CHANGELOG.md entry, agents/suite.md (run steps), pipelines/standalone.md delivery, scripts/checkout.sh (branch_source, fetch_branch, cmd_scratch), docs/guide.md and README.md batch mentions. LSP not applicable (prose). Nothing left unreviewed.

Out-of-scope findings: none.
