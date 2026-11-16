# ENG-032 spec gate 1

Verdict: NEEDS_SPEC

## Gaps

1. Scope and criterion 1 - "merged or closed" - `commands/manage.md` run step 0.2 (at origin/main) only handles merged PRs (to `integrated`) and the human review signal. It has no closed-unmerged handling. The word "closed" there refers to tickets and rows, not PRs. The ticket tells step 0.4 to remove entries for PRs step 0.2 "found ... closed". An implementer must either invent closed-PR handling, which is out of scope, or guess. Also, when the base tip equals `lastBaseSha`, step 0.2 does one `gh pr list` call only for un-drafted PRs, so it never sees closed PRs. Proposed fix: either limit the rule to merged PRs, which is all the backlog item covers, or state that a tracked PR that the `gh pr list` result reports as `CLOSED` also has its entry removed, and say which call sees it.

## Checked and fine

- Grounding: step 0.4 reads "Update `checkpoint.json` (`lastBaseSha`, `openPRs`)" at line 657, and the "Recorded PR head" paragraph is at line 807. `pipelines/milestone.md:61` and `migrations/006-pr-head-sha.md` match the ticket's description.
- A grep of `openPRs` outside `manage.md` finds only CHANGELOG, migration 006, and `pipelines/milestone.md`. There are no other statements to align.
- The "Rules agree across agents" invariant exists. The ticket is prose-only, so there is no test, contract, or size concern.
- Risk standard and `On merge` none are fine. `Unverified assumptions: none` is fine, since there is no external behavior.
- No overlap with another open ticket was found in the TASK-GRAPH rows I read. ENG-032 is a draft row.

## Notes

- Criterion 2 is a negative doc-wording search. That is acceptable for docs. Consider rewording it as "a merged PR is not refilled from `gh pr view`", the one thing the ticket actually changes.
- The Batch gate, Rebases, and babysit passages also write `openPRs.<PR>.headSha`. They apply only to open PRs, so no change is needed. The ticket could say so, so the implementer does not edit them.
