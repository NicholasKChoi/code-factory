# ENG-036 spec gate 4

Verdict: READY

Read at origin/main (fetched): scripts/checkout.sh (decide_reconcile, reconcile, reconcile_existing, reconcile_and_fetch, cmd_task, fetch_origin, git_p/git_q), commands/manage.md Checkouts and Batch gate, spec-gate-3 report, LESSONS, INVARIANTS, TASK-GRAPH. Branch names in Scope read in the task checkout at a1fec1e.

## Respec 4 changes, checked

- Guard is implementable as stated. `cmd_task` runs `fetch_origin` (line 458) before `reconcile_existing`, so the previous origin tip can be recorded in the reuse path before the fetch and passed through `reconcile_existing`/`reconcile_and_fetch`/`reconcile`. The new-clone path calls `reconcile "$tmp"` with no tip, so the guard exits 4 there as stated.
- Squash case: the lower commits are `+` under cherry and are ancestors of the previous tip, so the guard stops it. The rework-after-rebase-cascade case (commits above the tip) passes. Both are consistent with the diagram and criteria 2-4.
- Previous-tip availability: the post-push `checkout.sh task` per pushed task is what gives the guard a tip after tech-lead pushes from its scratch. Closes the hole the ticket names. The reuse path prints `reused` with the pushed head, so the "tip other than the pushed head" check is observable.
- Fail-closed: base `decide_reconcile` reads `merge-base --is-ancestor` inside `if`, so exit 128 reads as "no". Scope and criterion 5 demand the new guard reads distinguish exit 1 from other failures (LESSONS destructive-step rule). Stated clearly enough.
- Earlier gates' items still hold: Risk high, Open questions none, Q50 A applied, diagrams present, On merge `none`, Unverified assumptions `none` (tests use real git), no overlapping open ticket in TASK-GRAPH, docs list covered by the grep rule, no schema input.
- Criteria hold in the end state; the doc-wording searches are on prose only. No pinned counts. Existing divergence tests are covered by the existing-tests rule.

## Notes (non-blocking)

- Scope's Tests bullet and the Re-spec section name `assert_replay_aborted`, `rewrite_origin_with_a_clashing_patch`, and `undo_replay`. They exist only on branch a1fec1e (verified), not at origin/main. Fine while the implementer continues that branch; if the work restarts from base, those names are meaningless. Criterion 3 likewise pins the first implementation by SHA.
- Under the guard, a squash-merged lower PR plus a rework commit on the upper branch is a human-stop at every Batch gate step 1 sync. That is the ticket's stated intent (the rebase agent's hand-off), but expect it to be a common Needs-you item.
- Carried over from gate 3, still unaddressed in the ticket: run the rebase with user git config neutralized (`rerere`, `autoStash`, `updateRefs`, `commit.gpgsign`) and set a committer identity in tests; cover the replay starting with HEAD on another branch (abort must restore original HEAD); say in manage.md that a patch-id mismatch from shifted context is an expected, fail-safe stop; `checkout.sh task` calls by implementer rework or acceptance-test now replay silently, outside the own-commit check.
