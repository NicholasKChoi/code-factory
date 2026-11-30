# ENG-195 implementer 13 (Rework 2)

Ticket ENG-195, branch eng-195-retro-due-check, tip c941184793031cdb84e8d360cef2c15ebc7d0b3b, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-195-retro-due-check.

## Files touched
- templates/QUESTIONS.md: Handoffs bullet now reads "until the owner answers it, the manager keeps or clears it only by `retro-gather.sh handoff` ... An answer on it is routed and the item then deleted, as any answered item is." This is the replacement text the Required fixes item gave, rewrapped.
- Ticket Rework 2 checklist box ticked.

## Tests, build, lint
Not run. The change is one text replacement in a template, and there is no test of wording.

## Doc claims
- templates/QUESTIONS.md Handoffs: "An answer on it is routed and the item then deleted, as any answered item is." This matches lines 3-5 of the same file.

## Mutation checks
None. The change adds no test, row, or assertion.

## Invariant check
No code changed.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: c941184793031cdb84e8d360cef2c15ebc7d0b3b
