# ENG-143 ticket re-spec (report 3)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-143-rebase-open-pr-onto-base-through-script.md (Re-spec 1)

## Summary

"Rebase an open PR that fell behind the base through rebase.sh, not an implementer rework". Bug, component `scripts`, Risk high, Milestone none, about 90 LOC, no dependencies. Read at origin/main 3af2768.

The script half keeps the `fork` old-tip form and adds a required `--expect <tip>`. Step 3 refuses the push (exit 4) unless `origin/<child>` is that tip. The caller passes the task checkout's branch tip, so the check that the branch has no unpushed rework now lives in tested code (gap 7). The form allows only one child, and the usage errors are listed.

`checkout.sh decide_reconcile` gets one new rule: when the local tip equals the origin tip the checkout last fetched and origin has diverged, it resets to the new origin tip. Today `guard_replay` exits 4 in that case whenever the rebase changed context lines. I confirmed this by reading `decide_reconcile` and `guard_replay`. It already affects stack children after a `rebase.sh` push. This rule fixes gap 4 and makes the post-push sync dependable.

On the manager side:
- `run` step 0's batched `gh pr list` also reads `mergeStateStatus`.
- A new reconcile sub-step, Behind PRs, runs only when the base tip moved. It calls the fork form for open `in_review` standalone or docs rows that read `DIRTY` or `BEHIND`, skipping any PR with babysitting in flight. Running only after a base move is the repeat rule (gap 2).
- Every non-zero exit goes to Needs you, and this caller launches no rebase agent. So `agents/rebase.md` is never handed `fork` and stays unchanged (gap 1).
- A conflicting PR goes to the human. The `(rebase)` rework on an open-PR branch only covers a fix committed on top of `origin/<branch>`, which tech-lead's plain push can carry. The "aborted branches" line now matches (gap 3).
- The doc statements spec-gate found (manage.md pass-context, init.md, upgrade.md, README.md, guide.md, Batch gate Sync) are listed in Scope as examples, along with the dirs to grep (gap 5). The doc criteria now state the content each doc must hold (gap 6).
- Scope also says a clean rebase re-runs no gate: Auto-merge's checks on the new head are what gate the merge.

Criteria covered:
- the fork-form regression test (exit 2 at the base);
- the `--expect` mismatch;
- the lease;
- the case where the branch already contains the parent tip;
- a table of usage errors;
- the conflict (exit 3);
- scratch cleanup;
- a checkout.sh regression test (exit 4 at the base), plus a test that a local commit still stops at the guard;
- pre-existing tests;
- manage.md content;
- the doc statements.

## Diagrams

One flowchart: the reconcile, `rebase.sh`, origin, checkpoint, the task checkout, and Needs you. The change crosses the manager-to-script seam and touches the reconcile loop.

## Open questions

- `owner`: should a conflicting base-behind PR be resolved without the owner? (A) The owner keeps it, which is what this ticket does. (B) The implementer merges the base into the branch, so tech-lead can plain-push it. (C) A force-with-lease pusher handles branches the implementer rewrote. B or C would be a separate ticket. This question does not change this ticket's end state.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>`: no errors. The one remaining warning is `open-question`, and it stays because the question above does not decide main-path behavior. I fixed an earlier `code-search` warning by rewording a doc criterion. The lint skip list for low tickets does not apply here because this ticket is high, so spec-gate runs.

## Overlap

- None with ENG-144. This ticket does not touch `agents/ticket.md`, `agents/spec-gate.md`, or manage.md's Re-spec route.
- No open ticket touches `rebase.sh`, `checkout.sh decide_reconcile`, or manage.md Rebases.
- The manage.md edits are in `run` step 0, Open-PR pass step 1, Batch gate step 1 Sync, Rework in place `(rebase)`, Rebases, and the pass-context paragraph. They are close to Re-spec route but separate from it.

## Notes

- `checkout.sh` is a criticalPaths file. `decide_reconcile` is not one of its listed symbols, and the ticket is high anyway.
- Unverified assumptions cover how GitHub's `mergeStateStatus` behaves: what `DIRTY` and `BEHIND` mean, when `BEHIND` is reported, and `UNKNOWN` right after the base moves. Spec-gate pointed out that the git merge-base behavior is exercised by real git in the tests, so I removed it from the list.
