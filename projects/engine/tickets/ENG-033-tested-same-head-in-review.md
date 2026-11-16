# ENG-033: Return a tested task to in_review when its tip equals its PR's recorded head

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: standard
- **Risk**: high
  <!-- strongModelTriggers: changes an existing state machine (a task status transition in the Batch gate) -->
- **Invariants**: Rules agree across agents (every statement of the skip rule and of the `tested` to `in_review` transition stays consistent, including ENG-031's batch-eligibility rule); Merging stays gated (the change opens, un-drafts, pushes, and merges nothing)
- **Unverified assumptions**: none
- **LOC estimate**: 20 (commands/manage.md Batch gate step 1, step 4's human-stop clause, and the skip sentence after step 5; CHANGELOG.md entry; prose only)
- **Depends on**: ENG-031
- **On merge**: none
- **Source**: BACKLOG.md standalone bug "A `tested` task whose branch tip equals its recorded PR `headSha`..." (found by the ENG-011 implementer)

## Context

`commands/manage.md` Batch gate step 1 skips a `tested` task whose open PR's recorded `headSha` equals its branch tip, and nothing else moves that task. The PR already carries exactly this code, so nothing needs pushing, but the row stays `tested`. The Batch gate's only `tested` to `in_review` transitions are in step 4 (after a tech-lead push), which never runs for a skipped task. Run's pending-batch checks (`next` step 2: "a pending `tested` standalone batch" and "a `tested` batch is pending") keep seeing a `tested` row, so the manager keeps re-entering `run` for a batch that does nothing, and the task is never counted as in review.

The existing tests and gates did not catch it: manage.md is prose with no executable check, and the skip rule was written for the case where one task of a batch is unchanged while its siblings have updates, where step 4 still runs for the siblings.

### Cause

`commands/manage.md`, Batch gate step 1 ("... and is skipped when the two are equal") and the repeated sentence "Skip a task whose open PR's recorded head equals its branch tip (step 1)" after step 5: the skip states what to exclude from the batch but not the resulting status. Same-defect search over `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, README.md at origin/main: no other statement of the skip exists; the only `tested` to `in_review` statements are step 4's two cases (clean push; non-fast-forward partial push), both of which set `in_review` explicitly for tasks tech-lead pushed.

### Relation to ENG-031

ENG-031 (a dependency of this ticket, not yet integrated) rewrites step 1's batch-eligibility rule. In its end state a dependency of a `tested` task is satisfied when it is in the batch or `integrated`, or, as a **base only**, when the `tested` task is itself an update (tip differs from its PR's recorded head) and the dependency's row is `in_review` or `awaiting_merge` with an open PR whose recorded head equals the dependency's tip and none of the dependency's own dependencies is in the batch. ENG-031 keeps the skip rule for an unchanged tip as it is and has no dependency alternative for a skipped task.

That rule decides membership of tasks that will be pushed. It is too strict for the skip: a same-head task is never an update, so under ENG-031's rule a same-head task above an `in_review` dependency would never be eligible and would stay `tested`, which is this bug. This ticket therefore adds a separate, looser dependency rule used only for the skip decision, and leaves ENG-031's rule for batch membership unchanged.

## Scope

Build on step 1 as ENG-031 leaves it. Edit `commands/manage.md` Batch gate, plus any other file the grep below finds untrue, plus CHANGELOG.md. Keep the hunks narrow; do not change ENG-031's batch-membership rule.

- **Dependency rule for the skip** (Batch gate step 1) (respec 3): a `tested` task whose row has an open PR and whose branch tip equals that PR's recorded head is skipped when each of its dependencies is one of: `integrated`; a candidate; or `in_review` or `awaiting_merge` with an open PR whose recorded head equals the dependency's branch tip. Step 1 defines "candidate" once, here, for the skip decision only: any `tested` task of the same standalone or milestone group, whether it ends up a batch member, is skipped, or is left unbatched. Unlike ENG-031's base-only rule, this rule has no update requirement on the skipped task. Batch membership keeps ENG-031's wording (a dependency is satisfied when it is "in the batch or `integrated`", or by ENG-031's base-only rule); the candidate wording does not apply to it.
- **Status change on skip** (Batch gate step 1): a skipped task is set to `in_review` at once. No agent runs and nothing is pushed for it, because its open PR already has this code. It leaves the batch: it is not passed to simplify, suite, or tech-lead, and its recorded `headSha` and PR on the row are unchanged.
- **Order within step 1**: step 1 decides the skip and makes the status change for a task before it checks the dependencies of tasks that depend on it (bottom-up), so a dependent sees a skipped task as an `in_review` dependency with an unchanged tip: an update dependent treats it per ENG-031's base-only rule, and a same-head dependent per the skip rule above.
- **Skipped task above a pushed branch** (respec 3): a skipped task whose dependency is an update batch member is already `in_review` and outside the batch when tech-lead pushes that dependency, so step 4's existing rule to rebase open PRs above a moved branch outside the batch (and the same rebase in the non-fast-forward clause) covers it. Do not change that rule, and do not exclude skipped tasks from it.
- **All skipped**: when every `tested` task of the group is skipped this way, no simplify, suite, tech-lead, or auto-merge runs; the Batch gate ends after the status changes.
- **Human-stop in the same batch** (step 4's "the tasks stay `tested` and nothing is pushed" clause and the non-fast-forward clause): state that these cover batch members only; a task skipped in step 1 is already `in_review` and is not part of the stop.
- **Restatement after step 5** ("Skip a task whose open PR's recorded head equals its branch tip (step 1)"): make it agree with step 1, naming the status change.
- **Babysitting** is not changed: the status change starts no babysitter. The rules that start one stay as they are: Batch gate step 4 (once per stack at the lowest PR the run pushed) and Mode `drive` ("start babysitting ... for each batch that opens or updates PRs"); a skipped task's PR is neither opened nor updated, and Mode `babysit <PR>` still applies to it when run.
- **Other statements**: grep `commands/`, `agents/`, `pipelines/`, `references/` for the skip rule and for statements that a `tested` task leaves only through a push or stays `tested` until pushed, and fix any the change makes untrue. At origin/main the only hits are in manage.md's Batch gate. Examples of statements checked and left as they are because they stay true: the gate table row "batch of `tested`" (it describes batch members, which a skipped task no longer is) and `next` step 2's pending-batch checks (a skipped task stops being `tested`, so they stop firing for it).
- Add an entry under CHANGELOG.md `## Unreleased`.

**Out of scope:** ENG-031's batch-membership rule; a same-head `tested` task with a dependency in any state the skip rule above does not accept (for example `rework`, `in_progress`, `blocked`, a `tested` task of another standalone or milestone group, or an `in_review` or `awaiting_merge` row whose tip differs from its recorded head): it stays `tested` as today (respec 2); the recorded-head fill from `gh pr view`; tech-lead, babysit, and auto-merge behavior.

## Diagrams

State change in the Batch gate; every transition added or altered:

```mermaid
stateDiagram-v2
    tested --> in_review: step 1, open PR with tip == recorded headSha and every dependency integrated, a candidate (tested task of the same group), or in_review/awaiting_merge with tip == its recorded head (new: no push, no gate agents, bottom-up before dependents are checked)
    tested --> in_review: tech-lead pushed it (unchanged)
    tested --> tested: tech-lead human-stop before push, batch members only (clarified)
```

## Acceptance criteria

- [ ] (respec 1) manage.md's Batch gate states that a `tested` task whose open PR's recorded head equals its branch tip, and whose dependencies satisfy the skip rule, becomes `in_review` in step 1 without a push or any gate agent, and leaves the batch.
- [ ] (respec 3) Step 1 states the skip's dependency rule: each dependency is `integrated`, a candidate (defined once as any `tested` task of the same standalone or milestone group, for the skip decision only), or `in_review` or `awaiting_merge` with an open PR whose recorded head equals its tip, with no update requirement on the skipped task; and it states that batch membership keeps ENG-031's "in the batch or `integrated`" wording. Reading the prose against a same-head task whose dependency is `rework` yields: the task stays `tested`.
- [ ] (respec 1) Step 1 states that this status change happens before the dependencies of tasks that depend on the skipped task are checked. Reading the prose against the scenario "lower `tested` with tip equal to its recorded head, upper `tested` with tip different from its PR head" yields: lower `in_review`, and a batch of the upper task alone with the lower as a base only.
- [ ] (respec 2) Reading the prose against the scenario "lower and upper both `tested`, each with tip equal to its PR's recorded head" yields: both `in_review`, and no simplify, suite, tech-lead, or auto-merge runs.
- [ ] (respec 3) Reading the prose against the scenario "lower `tested` with tip different from its PR head, upper `tested` with tip equal to its PR's recorded head" yields: upper `in_review` in step 1, lower pushed by tech-lead, and upper rebased by step 4's rule for open PRs above a moved branch outside the batch.
- [ ] manage.md states that a batch whose `tested` tasks are all skipped this way runs no simplify, suite, tech-lead, or auto-merge.
- [ ] (respec 1) Step 4's human-stop and non-fast-forward clauses state they apply to batch members only, so a task skipped in step 1 stays `in_review` when its siblings hit a stop.
- [ ] (respec 1) A doc search of `commands/`, `agents/`, `pipelines/`, `references/` finds no statement that leaves a skipped task `tested`, and every statement of the skip rule (including the one after step 5) agrees with step 1.
- [ ] (respec 1) In `commands/manage.md`, `git diff` against the base shows no hunk outside the Batch gate section unless a grep hit elsewhere required it (each such hunk named in the implementer's report); step 4's push transitions and recording of `headSha` are unchanged in meaning.
- [ ] (respec 1) `commands.lint` and `commands.unit` pass; CHANGELOG.md `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: Depends on said none while the change edits the step 1 ENG-031 rewrites; no order between the skip's status change and the dependency check; Scope's file limit contradicted its grep; no CHANGELOG, lint, or unit criterion; no rule for a skip in a batch that hits a human-stop.
- Changed: Depends on ENG-031 and Scope reads step 1 at ENG-031's end state; the status change happens bottom-up before dependents are checked; ENG-031's "or it is skipped for that reason" alternative is removed; human-stop clauses cover batch members only; criteria widened to a cross-directory doc search, a section-scoped diff check, and CHANGELOG/lint/unit; babysit rules named.
- Branch work: none (no branch existed).

## Re-spec 2 - 2026-11-15

- Underspecified: the ticket quoted an ENG-031 "skipped for that reason" clause that ENG-031 does not contain, so its reconcile bullet and criterion could not fail; and a same-head task above another skipped task had no dependency rule that admitted it, so it stayed `tested`.
- Changed: dropped the reconcile bullet and quote; added a skip-only dependency rule (`integrated`, same-batch `tested` candidate, or `in_review`/`awaiting_merge` with tip equal to recorded head, no update requirement); restated the `tested`-dependency criterion as a rule a reading can fail; added a both-same-head criterion; narrowed Out of scope to dependencies in other states.
- Branch work: none (no branch exists).

## Re-spec 3 - 2026-11-15

- Underspecified: the "No `tested` out-of-batch dependency" bullet said "candidate of the same batch" without saying whether it edited ENG-031's membership rule ("in the batch or `integrated`") or only the skip, and its criterion could not fail once ENG-031 is built.
- Changed: deleted that bullet and its criterion; "candidate" is defined once in the skip bullet as any `tested` task of the same standalone or milestone group, for the skip decision only, and membership keeps ENG-031's wording; added a Scope line and criterion that a skipped task above a pushed update stays covered by step 4's rebase-open-PRs-above rule.
- Branch work: none (no branch exists).

## Rework 1 - 2026-11-15 (review, text)

Bounced by review at tip 023d680 (reports/ENG-033-review-1.md); no other gate had passed the task.

### Findings

- commands/manage.md:782 (text): "Batch membership keeps the rule above; a candidate does not satisfy it." contradicts the membership rule it points to (a dependency in the batch satisfies it), stopping any stack of `tested` tasks from batching.

### Required fixes

- [ ] Replace that sentence with exactly: "Batch membership keeps the rule above; the candidate wording does not apply to it." (text)
- [ ] Drop the blank line after the new CHANGELOG entry so it matches the entries below it. (text)
