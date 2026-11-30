# ENG-186 implementer report 16 (Rework 1, text-only)

- Ticket ENG-186, branch eng-186-enforce-context-cap-with-agent-hook, tip b3e903f6c3ac139ea7208c5929be9d65f7ff4aab (was d2ed43d), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-186-enforce-context-cap-with-agent-hook.
- No origin/<branch> ref existed, so the own-commit check was skipped. checkout.sh reused the checkout.

## Files touched
- commands/manage.md:261 - hook named `agent-cap-guard.sh` without the plugin path (verbatim fix).
- scripts/agent-cap-guard.sh:3-5 - header lines replaced with the three given lines (verbatim fix).
- Ticket Rework 1 checklist: both boxes ticked.

## Tests
- tests/acceptance/test_allow_coverage.py: 19 run, OK.
- tests/acceptance/test_agent_cap_guard.py: 8 run, OK.
- `bash -n` and `shellcheck -S warning` on the script: clean.
- Not run: the full suite, codegen, build, lint (text-only change; only the two files above changed).
- No pre-existing tests edited; no acceptance spec added or edited; no new tests, so no mutation items.

## Mutation checks
Not applicable: no test, row, or assertion added or changed this pass.

## Doc claims
- scripts/agent-cap-guard.sh header: "so an over-cap launch of an agent it denies (below) does not rest on the manager remembering the Context cap checkpoints." The deny set is in the header, and the hook denies it by code.
- commands/manage.md: `agent-cap-guard.sh` is a name only; the claim is unchanged.

## Invariant check
Upheld. The change removes a plugin-path mention that has no allow rule, and narrows an overclaiming header.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: b3e903f6c3ac139ea7208c5929be9d65f7ff4aab
