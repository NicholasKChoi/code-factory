# ENG-060: Batch gate step 4 re-check treats a simplify-rewritten branch with unmoved origin as no move

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: standard
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated
- **Unverified assumptions**: `git ls-remote origin refs/heads/<branch>` run in a task checkout reads the hosting remote's current head of that branch (the checkout's `remote.origin.url` is the code repo's origin url, copied by `scripts/checkout.sh` `set_clone_config`), not a local or cached ref; `git ls-remote` without `--exit-code` exits 0 and prints nothing for a missing branch, and a bare branch name also matches `refs/heads/<x>/<branch>` and tags of that name, so the prose reads the full `refs/heads/<branch>` ref and treats a failed call, empty output, or any output other than exactly one line for that ref as unreadable; the step 1 sync's fetch leaves the task checkout's `origin/<branch>` at origin's head as of that call, except when `checkout.sh` `fetch_origin` fails and keeps the last-fetched refs (then the recorded baseline lags origin, step 4 sees a difference, and runs `checkout.sh task`: the fail-safe direction)
- **LOC estimate**: 30 (prose in commands/manage.md Batch gate steps 1, 2, and 4, plus a CHANGELOG entry; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md standalone bug "Batch gate step 4 re-check stops (replay guard, exit 4)"; reports/ENG-046-ticket-2.md; owner answered Q56 A (reports/run-20261116-1058.md)

## Context

This fix is prose only: `commands/manage.md` is the manager's procedure and no script changes.

Batch gate step 2 (simplify) rebases each upper task branch of a stack onto the lower branch's new tip. When the lower tip moved, that rewrites the upper branch's commits while origin's `<upper>` branch stays where it was. Step 4's re-check then runs `checkout.sh task` on every update task. In `scripts/checkout.sh`, `decide_reconcile` finds the rewritten branch diverged from `origin/<branch>` and `guard_replay` exits 4 (the branch no longer descends from the origin tip the checkout held). Step 4 makes a non-zero exit a human-stop, so every such stacked update batch stops and a human must unstick it, although nothing moved on origin and the rewrite is the intended result of simplify. The step 4 and step 2 prose today even documents this stop as expected.

Root cause: step 4's re-check detects a move only by calling `checkout.sh task`, whose reconcile cannot tell a simplify rewrite from a real origin move. The gap was not caught because no gate exercises the manager's prose end to end; the guard's own tests cover only the script. `checkout.sh`'s guard is correct (it protects against replaying squash-merged commits) and stays as it is. Other callers of `checkout.sh task` with a locally rewritten branch: step 1 sync runs before simplify, and "Record origin's tip" runs after the push, so neither meets a simplify rewrite.

The baseline for "origin moved" must be origin's head as step 1's sync left it, not the recorded PR head (`openPRs.<PR>.headSha`): step 1's sync does not write `headSha`, so an origin move that was never recorded (an owner push, a missed babysitter record) leaves `headSha` stale after the sync pulls the move in. The task checkout's own `origin/<branch>` ref is not a usable baseline at step 4 either: simplify's `checkout.sh fetch` into the upper checkout runs `fetch_origin` there (`cmd_fetch`), which moves that ref after step 1.

Per the owner (Q56 A), a simplify-rewritten branch with origin unmoved counts as no move.

## Scope

- `commands/manage.md` Batch gate step 1, the sync: right after each update task's sync call (one that exits 0 and whose own-commit check passes), record the task checkout's `origin/<branch>` SHA as that task's **synced origin head** (for example `git -C <task checkout> rev-parse origin/<branch>`). The manager keeps it for this Batch gate run only, as it keeps the tip the suite ran on; it is not written to `checkpoint.json` (a new state field would need a migration and is out of scope). Whether a task joins as new, update, or skipped is still decided as today.
- `commands/manage.md` Batch gate step 4, the re-check: before running `checkout.sh task` for an update task, read the branch's current head on origin (for example `git -C <task checkout> ls-remote origin refs/heads/<branch>`; the implementer picks the command and checks it against the checkout's origin remote) and compare it with the task's synced origin head. Equal: origin did not move since step 1, so the task has no move and the `checkout.sh task` call, its pre-call record, and its own-commit check are skipped; its branch tip stays simplify's tip, which is the tip the suite ran on. Say in one line that skipping the call also skips its fetch, by design. Different, unreadable (a failed call, empty output, or anything but one line for `refs/heads/<branch>`), or no synced origin head recorded for the task: run `checkout.sh task` as today, so a real origin move (a babysitter fix, a rebase cascade) still goes through the existing move and human-stop rules, and a guard stop there is still a human-stop.
- `commands/manage.md` Batch gate step 4: reword the statement that a branch simplify rewrote while `origin/<branch>` stayed put "stops here with exit 4, an expected guard stop", since that case no longer reaches the script. Keep the statement that a non-zero exit is a human-stop.
- `commands/manage.md` Batch gate step 2: the sentence saying the rewrite makes step 4's re-check of the upper update task stop on the replay guard (exit 4) becomes untrue; state the end state instead.
- `commands/manage.md` Batch gate step 1: the text naming "a branch rewritten locally (a rebase) while `origin/<branch>` stayed put" as a guard stop and the message that names a local rewrite stays true for a sync (a sync can meet such a branch); re-read it and change only what step 4's change makes untrue.
- `commands/manage.md` Recorded PR head: it says when `headSha` is written; if the new prose could be read as `headSha` being the step 4 baseline, make clear it is not. `headSha` keeps every current use.
- Grep `commands/`, `agents/`, `pipelines/`, and `references/` for other statements that a simplify-rewritten branch stops the re-check (for example in `agents/tech-lead.md`) and fix those the change makes untrue.
- `CHANGELOG.md` Unreleased entry.

**Out of scope:** changing `scripts/checkout.sh` (the guard, its exit codes, and its message stay); making a simplify-rewritten branch survive a real origin move (that stays a guard stop and human-stop); how the step 1 sync reconciles, and its new, update, and skip decisions; a `checkpoint.json` field for the synced origin head; the re-run of the suite and the "at most once per Batch gate" rule; new or base-only tasks (step 4 re-checks only update tasks).

## Diagrams

Changes a core control loop (the Batch gate re-check). Read, act, record phases for one update task:

```mermaid
flowchart TD
  S[step 1 sync exits 0, own-commit check passes] --> R[record synced origin head = checkout origin/branch]
  R --> A
  subgraph read
    A[step 4: ls-remote origin refs/heads/branch] --> B{one line, equals synced origin head?}
  end
  subgraph act
    B -- yes --> C[no move: skip checkout.sh task, keep simplify tip]
    B -- no, unreadable, or no record --> D[checkout.sh task]
    D --> E{updated line or tip differs from suite tip?}
    E -- no --> C
    E -- yes --> F[existing move rules and human-stops]
    D -- non-zero exit --> G[human-stop, Needs you]
  end
  subgraph record
    C --> H[launch tech-lead]
    F --> H
  end
```

## Acceptance criteria

- [ ] (respec 1) Prose-only bug: the corrected Batch gate gives, for this scenario, behavior the base prose does not. Scenario: a two-task stack, both update tasks, origin unchanged from step 1 through step 4, where simplify committed a trim to the lower branch so the lower tip moved, and the rebase rewrote the upper branch. Corrected prose: the upper task's re-check compares origin's head with the synced origin head step 1 recorded, finds them equal, calls no `checkout.sh task`, and reports no move; no human-stop, and tech-lead launches. Base prose: the re-check calls `checkout.sh task`, which exits 4, and the task stays `tested`. The implementer's report quotes the base prose (file and base SHA) and the changed prose.
- [ ] (respec 1) A second scenario in the same record: origin's upper branch moved after step 1's sync (a babysitter fix pushed during the batch) while simplify rewrote the branch. Origin's head differs from the synced origin head, so the corrected prose still runs `checkout.sh task` and its stop stays a human-stop (not silently treated as no move).
- [ ] (respec 1) A third scenario in the same record: origin's upper branch moved before step 1 without a `headSha` record (an owner push), so `openPRs.<PR>.headSha` is stale; step 1's sync brings the branch onto the new origin head, and simplify then rewrites it. Origin does not move after step 1. Corrected prose: no move, no `checkout.sh task`, tech-lead launches, because the baseline is the synced origin head; the record shows the prose does not compare against `headSha`.
- [ ] (respec 1) When origin's head cannot be read (a failed call, empty output for a missing branch, or output that is not exactly one line for `refs/heads/<branch>`), or no synced origin head was recorded for the task, the prose runs `checkout.sh task` rather than assuming no move.
- [ ] A rewritten branch with unmoved origin is not described anywhere in `commands/`, `agents/`, `pipelines/`, or `references/` as stopping the re-check; the step 1, step 2, and step 4 statements and Recorded PR head agree with each other and with the script's unchanged behavior.
- [ ] `scripts/checkout.sh` and its tests are unchanged.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: the step 4 baseline was `openPRs.<PR>.headSha`, which step 1's sync never writes, so an unrecorded origin move pulled in by the sync still hit exit 4; the `git ls-remote` assumptions were not listed.
- Changed: step 1 now records each update task's synced origin head (checkout `origin/<branch>` after the sync, kept for the run, not in `checkpoint.json`) and step 4 compares origin's head to it; criteria 1, 2, and 4 restated against that baseline; a stale-`headSha` scenario and the Recorded PR head scope line added; Unverified assumptions list the `ls-remote` behaviors (full ref, empty output is unreadable).
- Branch work: none exists yet (the ticket went back from spec gate 1 before implementation).
