# ENG-063: Simplify leaves a branch untrimmed when an update task sits above it

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: standard
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 25 (prose in commands/manage.md Batch gate steps 2 and 4, agents/tech-lead.md only if a claim goes stale, CHANGELOG.md Unreleased)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md `(standalone bug)` item on stacked update branches (owner decision Q63 B, 2026-11-16); reports/ENG-060-implementer-1.md (out-of-scope finding), reports/ENG-060-research-1.md

## Context

Prose only: the change is to prompt prose in `commands/manage.md` (and `CHANGELOG.md`); no script, migration, or code a test can run changes.

Cause: `commands/manage.md` Batch gate step 2 has simplify trim each lower branch, commit it, then `git rebase --onto` the next branch up onto the new tip. For an update task above (a branch with an open PR), that rebase rewrites its commits while `origin/<upper>` stays put. The upper branch then no longer descends from its origin head, so step 4's re-check (`checkout.sh task`, replay guard) exits 4 and stops the batch (the documented, expected stop). Releasing that stop does not help: `agents/tech-lead.md` step 3 pushes with `scripts/push.sh`, never force, so the rewritten upper branch is rejected non-fast-forward after the lower branch is already pushed (a partial push). The withdrawn ENG-060 change (re-check prose) is not shipped and is not a base; the current exit 4 stop in step 4 stays documented as expected.

Owner decision (binding): keep tech-lead's no-force push and the early stop; no new force-push role. Fix at the cause: a rewrite of an update branch must never happen. Chosen option: simplify does not trim a branch that has an update task above it in the batch, so no rebase onto a changed lower tip is ever needed for an update task. It is smaller than teaching the rebase agent about stacks (a new Batch gate path and agent change). An update task's own trim is a commit added on its tip, which descends from its origin head, so it pushes fast-forward.

Push trace after the fix, stack L (update) below U (update), origin unchanged: step 1 sync leaves both tips descending from their origin heads; step 2 skips L (update above), simplifies U in place (trim commit on U's tip, no rebase since L did not move); step 3 suite runs on U's tip; step 4 re-check finds no move (no rewrite, so no exit 4); tech-lead step 3 pushes L then U, each a fast-forward. If a babysitter or owner moved origin in between, the existing step 4 move rules and tech-lead's non-fast-forward human-stop apply unchanged.

## Scope

- `commands/manage.md` Batch gate step 2 (Simplify): the brief tells simplify to skip `/simplify` for any batch member that has an update task above it in the batch (directly or through other members), so such a branch is not trimmed and nothing is rebased onto it. The manager names these tasks in the brief, since "update" is decided in step 1. Every other member is simplified as today, including the update task itself and tasks with only new tasks above. Simplify's report lists each skipped branch so the owner sees the trim was deferred. Fix the sentence stating that the rebase rewrites an update task's upper branch and that step 4 stops on it: that no longer happens for an update task.
- `commands/manage.md` Batch gate step 4: the parenthetical that calls a simplify-rewritten branch stopping with exit 4 an expected guard stop becomes untrue for update tasks; keep the exit 4 stop itself documented for the other causes it still has (a branch rewritten outside simplify while origin stayed put).
- `agents/tech-lead.md` step 3: check the "a plain push suffices only because..." claim and any other text that assumes simplify rewrites update branches; fix only what became untrue.
- Grep `commands/`, `agents/`, `pipelines/`, `references/`, README for other statements that simplify trims every branch or rebases an update task's upper branch, and fix each (examples found: Batch gate step 2).
- `CHANGELOG.md` `## Unreleased` entry.

**Out of scope:** any force push by tech-lead; the rebase agent; re-check or `ls-remote` logic in step 4 (ENG-060 is withdrawn); `scripts/checkout.sh` and `scripts/push.sh`; trimming the skipped branch in a later pass.

## Diagrams

Changes a core control loop (Batch gate), grouped into read, act, record phases.

```mermaid
flowchart LR
  subgraph Read
    A[step 1: sync; mark each task new / update / skipped]
  end
  subgraph Act
    B[step 2: skip simplify for a member with an update task above it; simplify the rest in place]
    C[step 3: suite on top tip]
    D[step 4: re-check; no rewrite so no exit 4; tech-lead pushes bottom-up, fast-forward]
  end
  subgraph Record
    E[record pushed heads; report lists skipped trims]
  end
  A --> B --> C --> D --> E
```

## Acceptance criteria

- [ ] Prose-only scenario: a two-task stack, lower task L and upper task U, both update tasks (open PRs), origin unchanged since step 1, where L has a trimmable change. The corrected step 2 makes simplify skip L, so L's tip is unchanged and U is not rebased; the base prose trims L and rebases U onto it, rewriting U. The implementer's report quotes the base prose (`commands/manage.md` at the base SHA) and the changed prose.
- [ ] Same stack: the prose lets step 4's re-check find no move for both tasks and tech-lead push L then U, each a plain fast-forward from its origin head. A reader tracing the prose reaches no exit 4 and no non-fast-forward rejection from simplify's own work. The report records this trace.
- [ ] A stack with only new tasks, or an update task as the topmost member (nothing above it), is still simplified and rebased as before. A base-only branch is still not in the brief.
- [ ] Step 2's text no longer says simplify's rebase rewrites an update task's branch. Step 4 still documents a non-zero `checkout.sh task` exit, exit 4 included, as a human-stop. The ENG-060 re-check prose (a synced origin head, `ls-remote`) is not added.
- [ ] `commands/manage.md`, `agents/tech-lead.md`, and `CHANGELOG.md` agree: no statement in `commands/`, `agents/`, `pipelines/`, `references/` or README says simplify rewrites an update task's branch or relies on step 4 stopping for it.
- [ ] Tech-lead's no-force push and its non-fast-forward human-stop are unchanged; no push, PR, or merge step is added (Merging stays gated).
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none
