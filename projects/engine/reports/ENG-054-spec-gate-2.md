# ENG-054 spec gate 2

Verdict: NEEDS_SPEC

Read at origin/main f774eaf plus the ENG-053 branch diff (fdca080). The three gaps from gate 1 are closed: `Depends on: ENG-053` is set, the Final summary and repeat rules exist, and the search criterion names its terms. Quotes match the base and the ENG-053 wording ("keeps its current state ... a draft stays a draft, a PR already ready for review stays ready"). Invariants, Risk high, On merge none, Unverified assumptions none, diagrams, input validation and docs hits (only manage.md and the chore-budget sentence, which needs no change) are fine.

## Gaps

1. Scope, repeat rule and scenarios 2 and 3 (item 2, 13) - "the same reason as its latest one" has no definition of "same". The open-PR pass's `<reason>` is the one output line of `scripts/checks-evidence.sh`, which embeds the head SHA and the bound, for example `#<n>: not qualified at <sha> (checks still pending after 300s)` and `(ci-wait.sh exited <code>)`. Compared as text, any push, or a different exit code for the same cause, counts as a changed reason, so a re-check logs a new line every time the head moves and scenario 2's "logs no new line" fails or passes by accident. An implementer must guess the comparison. Fix: state that reasons are compared by cause, not text, and name the cause classes the rule distinguishes (merge risk above `maxMergeRisk`; checks pending; a check failed or missing; no logged babysit GREEN at the head with `babysit` false; no current head; a gate or stack condition unmet), ignoring head SHA, durations and wording. Scenario 3's pending-to-failed change then differs by class. Also say a `<reason>` line should name its class so a later reader can compare.

2. Scope, Final summary rule (item 2, 8) - "only while the PR is still open" and "a PR merged or closed since its decline" give no source of truth. The Final summary builds from the run log, and the stale-body rule defines open via a `resolved:` line. A merge is logged and the row turns `integrated`; a closed-unmerged PR has no stated record. The implementer must invent how the summary knows. Fix: state the evidence, for example "a later merge or reconcile line for that PR in any run log of the project, or its row being `integrated`, or `openPRs` having no entry for it, means the PR is not open". Say which one decides when they disagree.

## Notes

- Criterion "The implementer's report quotes the base prose ..." is process, not product; keep only if review will enforce it.
- ENG-056 depends on ENG-054, consistent with TASK-GRAPH; its decline path should use the line form and repeat rule defined here.
- Handoff items (`questionBoard` true) for a decline are governed by Handoffs; the repeat rule governs only the logged line, which is worth one clause so a repeat re-check does not re-file a handoff item.
