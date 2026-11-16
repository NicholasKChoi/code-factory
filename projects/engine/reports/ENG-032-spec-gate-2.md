# ENG-032 spec gate 2

Verdict: READY

Gap 1 from gate 1 is closed. The rule is limited to merged PRs, which step 0.2 does detect. Closed-unmerged PRs are explicitly out of scope, and criterion 3 forbids adding handling for them.

## Checked at origin/main

- Step 0.4 of Mode `run` reads "Update `checkpoint.json` (`lastBaseSha`, `openPRs`)" (manage.md line 657). Step 0.2 marks merged PRs `integrated`, so the trigger exists.
- The "Recorded PR head" paragraph (line 807) already says the fill-once rule applies "for an open PR". The ticket only needs to make the no-refill statement explicit.
- The Batch gate, Rebases, and babysit passages (lines 840 to 864) act on open PRs only, and the ticket says they stay unchanged.
- A grep of `openPRs` in commands, pipelines, agents, references, templates, scripts, and tests finds only manage.md and `pipelines/milestone.md:61` (the initial `{}`, no change needed). Migration 006 stays unchanged.
- Criteria are checkable doc wording. The wording is a rule (removed; names `headSha` and `rerunTally`), not a quoted current name or count.
- Risk is standard, the change is prose only, `On merge` is none, and `Unverified assumptions` is none. There is no input validation, contract, or diagram trigger and no overlap with other tickets.

## Notes

- Step 0.2 skips the merge check when the base tip equals `lastBaseSha`. Pruning therefore happens only in passes where step 0.2 actually finds the merge, which matches the ticket's wording ("found merged in this pass").
