# ENG-087 implementer-7 (rework 1)

- Branch: eng-087-implementer-runs-own-acceptance-specs, tip 29a8f3b7d74aeaa0f813834ca1b80a85036cbf04
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-087-implementer-runs-own-acceptance-specs
- Own-commit check: skipped (no origin/<branch> ref); tip unchanged by checkout.sh.

## Files touched
- references/common.md: dropped "because a criterion names it" from the exception.
- commands/manage.md: skip-rule reason reworded to the given replacement text.
- agents/acceptance-test.md: "Cover exactly, leaving out what the spec files in Load item 4 already cover:".

The line wrapping in common.md and manage.md differed slightly from the ticket's quoted text, so the edits were applied at the actual wrap points. The wording matches.

## Checks
- commands.lint: exit 0. No scripts changed. No unit tests apply (prose only).
- Mutation checks, codegen, build: not applicable.
- Doc claims: the three replacement sentences above, verbatim from the ticket.
- Invariant check: upheld. Text-only, no absolute plugin paths added.
- Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
