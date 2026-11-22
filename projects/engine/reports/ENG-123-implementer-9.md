# ENG-123 implementer 9 (Rework 1, text fixes)

- Ticket: ENG-123 (`$PROJECT_DIR/tickets/ENG-123-rebase-script-agent-on-conflict.md`)
- Branch: eng-123-rebase-script-agent-on-conflict
- Tip: cbfe2ff8440b36d0ab18b07651adf89c189fd831 (previous tip ec47fc8ed381508707a37e2df278088a2f8edb2e)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-123-rebase-script-agent-on-conflict
- Checkout call: `checkout.sh task ... origin/main` printed `reused ... ec47fc8`. The tip did not change and the checkout has no `origin/<branch>` ref, so the own-commit check was skipped (common.md Checkouts, Skips).

## Required fixes (all ticked in the ticket, applied verbatim)
- [x] `agents/rebase.md` (now lines 53-55): the base-mismatch old-tip sentence replaced with the given text (it now also covers the whole-stack launch).
- [x] `scripts/rebase.sh:46-49`: the outcome-line header replaced with the given four lines.
- [x] `agents/rebase.md:17`: "and its last line," changed to "and its outcome line (a `cleanup:` line may follow it),".
- [x] `commands/manage.md:1454`: changed to "(it pushes each child through `push.sh`, whose timeout is 30 s per attempt)".

## Files touched
- agents/rebase.md: two prose replacements (Inputs outcome line; Cascade old-tip rule).
- scripts/rebase.sh: header comment only (Stdout outcome line).
- commands/manage.md: Rebases timeout parenthetical.

## Doc claims
- "on exit 1, 3, or 4 (not when a signal ends the run), after the pushed lines and before any cleanup line": `scripts/rebase.sh:stop()` (line ~103) prints the outcome line and exits. `cleanup()` runs from `trap cleanup EXIT` and prints `cleanup:` only after that. `trap 'exit 1' INT TERM` exits through cleanup without calling `stop`, so a signal prints no outcome line.
- "a `cleanup:` line may follow it": same `cleanup()`/EXIT trap ordering.
- "whose timeout is 30 s per attempt": the ticket's fix text, from review-8; push.sh was not changed on this pass.
- whole-stack old tip from `gh pr view <n> --json commits`: the review's prose fix for the agent. The agent follows it, and no code path backs it.

## Tests and checks
- lint (`commands.lint`: bash -n, py_compile, shellcheck -S warning): pass.
- `python3 -m unittest discover -s tests/acceptance -p test_rebase.py` (single file): 11 tests, OK. The module form `python3 -m unittest tests/acceptance/test_rebase.py` errored on import because the harness expects `-s tests/acceptance`, so I used the discover form.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 114 run, OK (37 skipped, discord.py absent locally).
- codegen/build: not set in REPO.md.
- No tests added or edited, so no mutation checks were run (the changes are comments and prose only). No pre-existing tests were edited.

## Invariant check
- Merging stays gated: unchanged (comment-only change to the script).
- Rules agree across agents: the agent's input description now matches the script header's output order.
- Plugin paths stay portable: no new paths.

## Unverified assumptions added
none

## Out-of-scope findings
none

## Status
needs_review
