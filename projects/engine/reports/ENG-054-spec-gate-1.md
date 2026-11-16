# ENG-054 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main f774eaf. The ticket's quotes of manage.md match the base (Auto-merge callers list, "stays draft; list it under Needs you", step 3 and step 5 of the open-PR pass, the open rule). Prose-only and the Risk: high are justified (Merging stays gated / Rules agree across agents paths; Auto-merge qualification behavior changes). Invariants, On merge, Unverified assumptions, diagrams, input validation: fine.

## Gaps

1. Dependencies and no throwaway work (items 6, 14) - ENG-053, ENG-056 and ENG-054 all rewrite the same prose and are all open drafts with `Depends on: none`. ENG-053 rewrites the exact Auto-merge sentence ("A PR that does not qualify stays draft; list it under Needs you with the reason") and open-PR pass step 5 ("a draft stays draft") that ENG-054 rewrites to add the `not auto-merged:` form. ENG-056 rewrites Auto-merge's merge command and the same step 3/5 and Batch gate step 5/babysit sentences, and its decline path logs a `not auto-merged:` line. Whichever lands second conflicts or restates the first's wording, and the "state once under Auto-merge" criterion cannot hold across all three. Proposed fix: ENG-054 `Depends on: ENG-053` (ENG-053 lands first, then ENG-054 adds the line form on top of its wording); order ENG-056 after ENG-054, or merge 053 and 054 into one ticket. Not owner-only; the planner can set the order.

2. Scope, Final summary Needs you (items 2, 8) - the ticket says a decline line is never open, and also that the PR is "listed under Needs you". It does not say whether the Final summary (manage.md "Final summary", item 2) lists a decline line from an earlier pass or session, nor what happens to a stale one (PR since merged, or re-checked and declined again with a different reason). Final summary builds from the whole run log, so "never open" can be read as "never listed" or as "listed forever". Scope only says to fix "if it lists a PR only because of its own decline line without saying it is re-checked", which leaves the implementer to invent the rule. Proposed fix: state the rule in Scope, e.g. a decline line is listed under Needs you only when it is the latest decline for a PR that is still open, and a PR that a later pass merged or re-declined appears once with the latest reason. Also state whether a repeat decline in a later pass logs a new line each time (scenario 2 implies yes, with no once-per-pass rule); say so or require a once-per-reason rule, so the Needs you list has no duplicates.

3. Acceptance criteria (item 2) - the criterion "No doc ... describes a PR's own decline line as an open stop" is a search over docs, which is allowed for doc wording, but it names no grep terms. Fix: name the terms already in Scope ("does not qualify", "stays draft", `needs-you:`) and say it is verified by reading each hit, no match count.

## Notes

- The BACKLOG line numbers and ENG-055 (no `not auto-merged` line when `maxMergeRisk` is empty) are compatible with this ticket. The chore-budget text at manage.md "does not qualify for Auto-merge" does not describe a decline line and needs no change.
- Scenario 3 depends on existing behavior (stale-body and human-stop lines stay open); good, nothing to add.
- The criterion requiring the implementer's report to quote base prose is process, not a product check; keep only if the reviewer is expected to enforce it.
