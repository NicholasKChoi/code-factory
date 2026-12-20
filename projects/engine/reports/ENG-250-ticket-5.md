# ENG-250 ticket report (5): re-spec 2

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-250-batch-py-batch-gate-step-1.md

## Summary

"Add scripts/batch.py to decide Batch gate step 1 (sync order, recorded-head fill, sync record, membership)". Component scripts, M6, risk high. Size about 430 business-logic LOC (it was 350). The estimate says why it stays one ticket: `order` and `members` share the sync-id function and the sync record. Depends on ENG-246 and ENG-247. The criteria cover the head fill, `sync` order, new/update/skip, skip propagation, base-only, stopped and dep-stopped, the hand-off check, the new own-commit check, idempotence, cycles and malformed state, the manage.md rewrite (prose), doc sites (prose), and gh/git use. I folded in all three gaps from spec-gate-4:

1. **ENG-247 overlap.** ENG-247 is now in Depends on. Scope says to read steps 2 to 4 at ENG-247's end state (branch `eng-247-batch-gate-routing-tables`, de4dc6c) and lists only the sentences this ticket edits there, read at that tip. The "replay guard (step 1)" site is already gone at ENG-247's tip (it now points at `checkout.sh`'s header), so I dropped it. One site is new: the step 4 re-check says "take a fresh pre-call record (as in step 1)". It must point at `references/common.md` Checkouts, because step 1 no longer describes taking a pre-call record.
2. **Own-commit check moves into code.**
   - `order` now writes a sync record before any `gh` call: `<FACTORY_DIR>/<worktreeRoot>/.batch-sync-<project slug>.json`, written atomically. Per sync id it holds the common.md pre-call record: whether the checkout is absent, has no origin ref, or is recorded; the tip; and the own-commit patch-id list.
   - `members` runs the check for each `--synced` id. It applies common.md's skips plus step 1's "post-sync tip equals recorded head" skip. On a mismatch it prints `leave <id> own-commits`, and that task's dependents print `dep-stopped`.
   - `--synced` now means only that the sync exited 0.
   - A missing or stale record (its id set differs from the sync ids) is exit 2. That puts "order ran before members" in code.
   - The record lives under worktreeRoot because that directory is gitignored there and `checkout.sh` never lists or removes plain files there (`walk_checkouts` lists dirs only, and `clean` removes only `.tmp-<slug>@*`). worktreeRoot already holds a plain file (`tl-body-ENG-221.md`). The record is not a state format, so no migration is needed.
   - Two hand-offs stay prose, and Scope gives the reason for each:
     - **Syncs run between the two calls.** No ref can tell a skipped sync from one that fetched nothing. A missed origin move is caught later by step 4's re-check and by the rejection of tech-lead's non-fast-forward push.
     - **The checkpoint re-read.** `members` reads the file itself. The re-read only guards the manager's own later writes, which is the design's existing Behavior rule.
   - New or changed criteria: the hand-off check (record missing or stale), a new own-commit criterion (changed commits leave; a same-patch replay passes; a post-sync tip equal to the recorded head is skipped; no check without a pre-call checkout), and the manage.md and doc-site criteria.
3. **design/M6.md.** It is in the state dir (`$PROJECT_DIR/design/M6.md`), not the code repo, so the implementer cannot edit it. Scope lists the statements that become untrue: the `members` usage line and `--stopped` sentence, the `sync` line note, the reason list, the Caller table row, and the sample's missing `skip` line. The On merge field carries the update, along with the CONTEXT.md Key surfaces additions for `--synced`, the sync record, and `own-commits`.

## Re-explore: why the ticket was wrong

- The step 2 to 4 sentence edits were scoped against `origin/main` instead of ENG-247's rewrite of those steps.
- The ticket also accepted "unavoidable prose" for the own-commit check without trying to record the pre-call state from `order`, which runs before the syncs and can take it.

## Searches

- **own-commit / pre-call record** across agents, commands, pipelines, references, docs, scripts, and tests. The other callers are `agents/docs.md`, `agents/implementer.md`, `commands/manage.md` Rebases (around lines 2026, 2063, 2080 at origin/main) and the step 4 re-check. They keep taking the record and check themselves, so `references/common.md` is unchanged and there is no rule exception. Scope says so.
- **step 1 references** in manage.md at ENG-247's tip: the Checkouts table row, Risk and model choice, Mode run step 5, steps 2 to 4 and Recorded PR head. All are listed in Scope.
- **`agents/tech-lead.md`**, the **`docs/guide.md` BATCH row**, and **`commands/upgrade.md`**: unchanged from re-spec 1.
- **Tests:** none pin step 1 prose.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>` exits 0. I fixed two `path` errors: lines naming `batch.py` and `state.py` now say they are new. These warnings remain:

- **sibling-overlap** with ENG-248, 249, 252, 253, 254, 255 and others, on `commands/manage.md`, `docs/guide.md`, script-header exemplars, and the load-budget and allow-coverage tests. They name hub files or exemplars this ticket only reads, which spec-gate-4 already accepted. ENG-247 no longer appears.
- **loc 430**: one unit, and the estimate says why.
- **review-only** on the two prose criteria (manage.md and doc sites): text no test can run.

## Diagrams

One flowchart (read, decide, act). It now includes the sync record and the pre- and post-sync checkout reads.

## Open questions

none.

## Overlap

- The ENG-247 overlap is resolved by the dependency.
- ENG-251 already depends on ENG-250.
- ENG-253 also cites design/M6.md, but this ticket makes no code edit to that file.

## Graph change needed

Set ENG-250's `dependsOn` to `ENG-246,ENG-247` (today it is `ENG-246`).

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-250-batch-py-batch-gate-step-1.md
risk: high
questions: 0
