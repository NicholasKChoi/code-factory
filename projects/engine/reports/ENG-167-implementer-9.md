# ENG-167 implementer 9 (Rework 1, text only)

- Branch eng-167-rebased-pr-restarts-babysitting, tip d5d9078dbecb1a56f77c7f930ebc6fe7404a5a5f
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-167-rebased-pr-restarts-babysitting

## Files touched
- commands/manage.md: Rebases-step parenthetical replaced with the exact required text.
- scripts/pass-context.sh: header parenthetical replaced with the exact required text, `#   ` wrapping kept (under 100 columns).

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_pass_context.py`: 16 passed.
- `bash -n` and `shellcheck -S warning` on scripts/pass-context.sh: clean.
- No code logic changed, so no mutation items, codegen, or build apply.

## Doc claims
- manage.md and pass-context.sh: "the push, FIXED, and directed ones end in its babysitting step". True per the Rebases Babysitting step, which is called for update-push, fixed, and direct only.

## Verdict
verdict: needs_review
tip: d5d9078dbecb1a56f77c7f930ebc6fe7404a5a5f
