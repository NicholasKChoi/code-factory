# ENG-211 implementer report 9 (Rework 1, text-only)

- Ticket ENG-211, branch eng-211-question-bot-bot-tree-mismatch, tip a7ea89a35f7456a13a405a340faf2e4b38a60689
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-211-question-bot-bot-tree-mismatch
- checkout.sh task reused the checkout; tip unchanged (92b7c1e), no origin branch ref, so the own-commit check was skipped.

## Files touched
- scripts/question-bot.sh:29 - comment now says the running bot, bot.pid, and bot.signature are left as they are (the board registry keeps this call's change).
- docs/guide.md:419 - same replacement, as the ticket gave it.
- Ticket Rework 1 checklist: both boxes ticked (state-dir file, not committed).

## Tests
None run; text-only change. No mutation checks apply (no test added or changed).

## Doc claims
Both sentences are the ticket's exact replacement text; the ticket gave it verbatim.

## Lint
commands.lint: exit 0 (bash -n, py_compile, shellcheck if present). Build/codegen/unit not set or not affected by text.

## Invariant check
No code changed; invariants upheld.

## Verdict
verdict: needs_review
tip: a7ea89a35f7456a13a405a340faf2e4b38a60689
