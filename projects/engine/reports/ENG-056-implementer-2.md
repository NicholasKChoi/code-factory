# ENG-056 implementer report 2 (Rework 1, text)

- Ticket: ENG-056 (Pin Auto-merge's `gh pr merge` to the head its checks evidence judged)
- Branch: eng-056-auto-merge-match-head-commit
- Tip: 1fb16d6846edd5493150f4360fe7e17d3836b1e1 (previous tip 333fa27)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-056-auto-merge-match-head-commit
- Base: origin/main

## Checkout
`checkout.sh task` reused the checkout, and the tip stayed at 333fa27. The checkout has no `origin/eng-056-...` ref, so the pre-call record and the own-commit check were skipped, as common.md Checkouts allows.

## Required fixes (Rework 1), applied verbatim and ticked
- [x] In the Head pin bullet for Batch gate step 5 and babysit GREEN, the text now reads: "the recorded `openPRs.<PR>.headSha` (Recorded PR head, Batch gate); babysit fills it per Recorded PR head when absent, before its first `ci-wait.sh` call. It stays the pin even when `ci-wait.sh` passed on a newer head; GitHub then refuses the merge, which is a failed merge;"
- [x] "The pin is never a head read after the qualifying evidence was taken." is now "The pin is never empty, and never a head read after the qualifying evidence was taken."

## Files touched
- commands/manage.md: Auto-merge Head pin bullet and the sentence after the list (the two replacements above).

## Tests
- Lint (`commands.lint`): passed. shellcheck ran and printed no skip note.
- Acceptance (`python3 -m unittest discover -s tests/acceptance`): 294 ran, OK.
- Unit (`commands.unit`): 71 ran, OK (18 skipped).
- No unit tests were written or edited. The change is prose only.

## Doc claims
- "babysit fills it per Recorded PR head when absent, before its first `ci-wait.sh` call": the text is the ticket's verbatim replacement. commands/manage.md "Recorded PR head" defines the fill, which reads `gh pr view <n> --json headRefOid` once when the value is absent. That paragraph names step 1 as its trigger, and this sentence extends the trigger to babysit.
- "The pin is never empty": with the fix above, every pin source in the Head pin list is either filled when absent or comes from the qualifying output line.

## Mutation checks
None. This is a prose-only rework with no runnable code.

## Codegen and build
Not set for this repo.

## Invariant check
- Merging stays gated: upheld. The fill only closes the empty-pin gap, and the merge still pins a non-empty head.
- Rules agree across agents: upheld. Every caller still refers to the one Head pin rule.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Status
needs_review
