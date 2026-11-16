# ENG-036 ticket 3 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-036-checkout-task-replay-local-commits-onto-moved-origin.md
Lint: `ticket-lint.py` exit 0, no errors.

## Summary

"Make `checkout.sh task` replay local-only commits onto a moved origin branch". Bug, component scripts, Milestone none, Risk high, LOC estimate ~60 business logic (plus prose in commands/manage.md and agents/tech-lead.md). No dependencies. The `checkout.sh` Scope, the state diagram, and script criteria 1-6 are unchanged. Re-spec 2 rewrote the manage.md and tech-lead.md prose Scope and the doc criteria (5 criteria tagged `(respec 2)`). I read everything at origin/main after fetching. The owner decision (Q50 option A: re-run tests only, sync before simplify and suite) is kept.

## Gaps resolved (spec-gate-1)

1. **No step 4 sync at the base.** Scope now says the Batch gate has no update-task sync today. Step 1 adds it and step 4 adds a re-check. The old "remove the sync from step 4" line is gone. The tech-lead.md step 3 sentence (quoted from the base) is the claim to rewrite.
2. **Skip and order.**
   - The step 1 sync runs bottom-up on every `tested` candidate with an open PR, before step 1 decides new, update, or skipped. A post-sync tip equal to the recorded head is then skipped by the existing skip rule.
   - A non-zero exit stops only that task. It stays `tested`, nothing is pushed for it, and the message goes under Needs you (on the board when `questionBoard` is true).
   - Every candidate that depends on it leaves the batch without being synced.
   - Step 2's "a non-zero checkout.sh exit stops the batch" is scoped to simplify's `checkout.sh fetch`.
3. **Delta review.**
   - Command: `git range-diff <old fork>..<pre-sync tip> <new fork>..<post-sync tip>`, run in the task checkout. Both forks are merge-bases against the same ref: `origin/<dependency branch>` for a stacked task whose dependency is not integrated, else `origin/<baseBranch>`.
   - Any entry other than `=` counts as changed, `<` and `>` included.
   - The review runs after all step 1 syncs and before simplify, in delta mode, with the pre-sync tip passed as the approved tip.
   - A verdict other than APPROVE routes as a normal review verdict, and the task and its dependents leave the batch.
4. **Step 4 re-check.**
   - A move is an `updated` line, or a tip that differs from the one the suite ran on.
   - If only the top task moved, the suite re-runs once and then tech-lead launches.
   - These are human-stops, with nothing pushed:
     - a moved task with batch members above it (they are no longer stacked on it);
     - a changed own commit;
     - a non-zero exit, including a second exit 4.
   - The check does not repeat. A later move shows up as tech-lead's existing non-fast-forward human-stop.
5. **Docs.** Scope now names manage.md Checkouts ("Task checkouts are at `<branch>`: ...") and the tech-lead.md `description:` frontmatter ("plain push, body rewritten"), as examples alongside the grep rule. The doc criterion covers both. references/common.md line 87 is marked as staying true.

## Where this departs from the gate's proposals

- **Review "from" tip.** The gate proposed "the tip review last approved". I used the pre-sync tip, because a `tested` task has passed every gate at that tip and the manager can record it at sync time. The graph has no field for the tip review approved.
- **Step 4 move of a lower task.** I made this a human-stop instead of restacking in step 4. Once a lower branch replays, the branches above it are off its tip, and only simplify's step 2 recipe restacks them. The owner can approve a batch rerun, where step 2 restacks.

## Diagrams

- State diagram of the reconcile decision (unchanged).
- New Mermaid flowchart of the Batch gate path, grouped into read, act, and record phases (step 1 sync, range-diff and review, simplify and suite, step 4 re-check, tech-lead).

## Open questions

none

## Overlap

None found with open tickets.

## Note for the manager (not blocking)

There is a stacked edge case in step 1: both `origin/<lower>` and `origin/<upper>` moved, and both have local-only commits. The upper's replay onto `origin/<upper>` can carry copies of the lower's unpushed rework commits. Simplify's fork-point rebase in step 2 then relies on git dropping them as patch-equivalent. The ticket does not change simplify's recipe. If this case shows up, it is a follow-up for the rebase and simplify recipe, not for this ticket.

No scratch checkout was made.
