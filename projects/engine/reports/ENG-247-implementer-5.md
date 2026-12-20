# ENG-247 implementer report 5 (Rework 1, text)

- Ticket: ENG-247, branch eng-247-batch-gate-routing-tables, tip de4dc6c4747a99701e5ae3c983271e00a81beaaa
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-247-batch-gate-routing-tables
- Checkout call: `checkout.sh task` reused the checkout at ff65387. The checkout had no `origin/<branch>` ref, so no own-commit check applied.

## Files touched
- commands/manage.md: step 2 trim sentence (line ~1690) replaced with the exact text from Required fixes. The `skip` exception is now inside the "is trimmed" sentence, so it no longer conflicts with "every other member is trimmed". The line wrapping differs from the ticket's text; the words are identical.

## Checklist status
Rework 1 checklist item at commands/manage.md:1690: done, replaced as specified.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'`: 4 run, OK.
- `python3 -m unittest discover -s tests/acceptance -p 'test_allow_coverage.py'`: 19 run, OK.
- No code, script, or test changed, so there is nothing to mutation-check, and there is no pre-existing test edit.
- Codegen, build, and lint: not applicable (prose-only change to commands/manage.md).

## Doc claims
- The sentence quoted in the ticket's Required fixes, taken verbatim. It states the step 1 Risk `skip` rule, which the base text also stated.

## Byte counts
- manage.md whole file: 178617 B at origin/main, 176244 B now. This rework changed 4 insertions and 3 deletions (`git diff --stat HEAD~1`); the section byte counts from the earlier passes are unchanged by it, to within a few bytes.

## Invariant check
Rules agree across agents, Merging stays gated, and Plugin paths stay portable are all upheld. The edit is a wording fix to one sentence, and no route changed.

## Mutation checks
None: no test added or changed (`mutation-items.sh` lists nothing for this rework).

## Verdict
verdict: needs_review
tip: de4dc6c4747a99701e5ae3c983271e00a81beaaa
