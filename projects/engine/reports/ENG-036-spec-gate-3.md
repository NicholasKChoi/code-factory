# ENG-036 spec gate 3

Verdict: READY

Read at origin/main (fetched): scripts/checkout.sh (decide_reconcile, reconcile, reconcile_existing, cmd_task, fetch_origin), commands/manage.md Batch gate steps 1-4 and Checkouts, agents/tech-lead.md (description frontmatter, step 3), INVARIANTS, the spec-gate-2 report, and a grep of agents/commands/pipelines/references/docs/README for "plain push", "reconcil", "diverged".

## Respec 2 gaps, now closed

1. Range-diff forks read after the fetch: gone. The check records the own-commit list (`origin/<branch>..<branch>` patch-ids) before the call, against the pre-fetch `origin/<branch>`, and again after. `cmd_task` runs `fetch_origin` before `reconcile_existing`, so the ordering the ticket relies on holds. With a rewritten base and rework commits on the old base, the pre list is the rework commits only, the post list is the same rework commits replayed, and the lists are equal, so the rewrite case does not false-stop.
2. Review needing an unreachable pre-sync tip: removed. There is no delta review, and the ticket says `agents/review.md` and the Checkouts review row stay unchanged. The check reads only refs the task checkout holds, so the tip need not stay reachable.

## Verified

- Grounded: `decide_reconcile` has `die 4` at the `ahead > 0` branch. `reconcile` handles ff and reset, and its guards (dirty tree, untracked overwrite) come before any move. `reconcile_existing` prints `updated <path> <sha>` on a tip change and `reused <path> <sha>` otherwise, so the step 4 move test ("an `updated` line or a printed tip that differs from the suite's") is observable.
- The manage.md Batch gate has no update-task sync at the base, as stated. Step 2's "A non-zero `checkout.sh` exit stops the batch" exists to be carved out. The Checkouts sentence and the tech-lead `description:` and step 3 statements the ticket names exist, and the grep finds no other reader.
- Criteria hold in the end state. The doc-wording search criterion is allowed. There are no pinned counts or quoted internal names. The two existing divergence tests are covered by the existing-tests rule.
- Invariants: "Rules agree across agents" is named, and the same-rule-in-tech-lead.md bullet and criterion cover it. Nothing contradicts the other invariants (Merging stays gated: tech-lead remains the only pusher, never force).
- Risk `high` is right (a destructive git step in the checkout path). Open questions none; Q50 A is applied and not left open. Depends on none; Milestone none with no pending design decision. Diagrams are present for both changes. On merge `none`. No schema or migration is involved. No open TASK-GRAPH ticket overlaps.
- Unverified assumptions `none` holds: tests run real git, and the manage.md prose is not faked.

## Notes (non-blocking)

- `git patch-id --stable` hashes diff content including context lines. A replay onto a base that changed lines near the rework hunks can change the patch-id with no conflict, and the check then human-stops a task whose own change is semantically intact. This follows the owner's tests-only decision and fails safe. Say in the manage.md prose that this is expected.
- A rebase can differ from a clean run under user git config: `rerere` could auto-resolve a conflict, `rebase.autoStash` and `rebase.updateRefs` change behavior, and `commit.gpgsign` can fail. The implementer should run the replay with these neutralized (`-c rerere.enabled=false`, and so on) and confirm the tests set a committer identity (spec-gate-2 note, still open).
- When the replay starts with HEAD on another branch, `reconcile` has already checked out `<branch>`. The "HEAD exactly as before" criterion then needs the abort path to restore the original HEAD. The implementer should cover that case, not only the already-on-branch one.
- `checkout.sh task` calls by implementer rework or acceptance-test now also replay silently between review and `tested`, where they used to exit 4. The Batch gate own-commit check does not cover those. This is in line with Q50 A, but tech-lead or the owner may want it noted.
