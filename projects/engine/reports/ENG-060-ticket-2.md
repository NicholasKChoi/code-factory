# ENG-060 ticket re-spec 1

**File**: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-060-batch-gate-recheck-simplify-rewrite.md
**Lint**: `ticket-lint.py` exit 0, no errors.

## Summary

ENG-060, "Batch gate step 4 re-check treats a simplify-rewritten branch with unmoved origin as no move" (Bug, component commands, Milestone none, Risk high, ~30 lines of prose in `commands/manage.md` Batch gate steps 1, 2, 4 plus CHANGELOG, Depends on none). Prose only per the owner's Q56 A; `scripts/checkout.sh` stays unchanged.

## Findings resolved

1. **Baseline (gap 1)**: chose the spec gate's option 1. Step 1 records each update task's **synced origin head** (task checkout `origin/<branch>` right after a sync that exits 0 and passes the own-commit check), kept in the manager's run like the suite tip and not written to `checkpoint.json` (a new state field would need a migration). Step 4 compares origin's live head (`ls-remote origin refs/heads/<branch>`, example only) to it. Equal: no move, and the `checkout.sh task` call, its pre-call record, and its own-commit check are skipped. Different, unreadable, or no record: `checkout.sh task` as today. I verified at origin/main that the checkout's own `origin/<branch>` cannot serve as the baseline at step 4: simplify's `checkout.sh fetch` into the upper checkout runs `fetch_origin` (`cmd_fetch`), which moves that ref after step 1. Context explains this. Added a Scope line for Recorded PR head so `headSha` is not read as the step 4 baseline.
2. **Criteria (gap 2)**: criteria 1, 2, and 4 are restated against the synced origin head and tagged `(respec 1)`. New criterion 3 covers this scenario: origin moved before step 1 with no record, `headSha` is stale, the sync pulls the move in, simplify rewrites the branch. Expected outcome: no move and tech-lead launches.
3. **Unverified assumptions (gap 3)**: three are listed:
   - ls-remote reads the real origin (`set_clone_config` copies the code repo's origin url).
   - A missing branch gives exit 0 with empty output, which counts as unreadable.
   - The step 1 fetch can fall back to last-fetched refs when `fetch_origin` fails, and that direction is fail-safe.
   
   In a throwaway repo I confirmed that a bare branch name also matches `refs/heads/x/<branch>` and `refs/tags/<branch>`, so the prose must read the full `refs/heads/<branch>` ref and treat any output other than one line as unreadable. I also confirmed that a missing ref prints nothing and exits 0, or exits 2 with `--exit-code`.

The spec gate's note that skipping the call also skips its fetch is now a Scope line.

## Diagrams

One Mermaid flowchart, updated. It adds the step 1 record node and grouping into read, act, and record phases, and its "no, unreadable, or no record" edge leads to `checkout.sh task`.

## Open questions

none. The Q56 A answer the spec gate could not find is logged in reports/run-20261116-1058.md ("Q56 -> BACKLOG standalone bug"), and Source now cites that log.

## Overlap / notes

- No overlap found with other tickets. No branch work exists (the TASK-GRAPH row is `needs_spec` with no branch).
- Header `Priority: standard` comes from the original ticket. It passes lint but is not one of the template's values (blocker/high/medium/low). By the template's bug severity it would be `high`. I left it unchanged; the manager may set it.
- No scratch checkout was used.
