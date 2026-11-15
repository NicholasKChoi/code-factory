# ENG-006 implementer report 2 (Rework 1, text only)

- Ticket: ENG-006-rewrite-checkout-statements
- Branch: eng-006-rewrite-checkout-statements
- Tip: 18c97487bc4d48816b521baa6bf1b6e0a38f7997 (was 73ac991)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-006-rewrite-checkout-statements (reused via `checkout.sh task`)

## Files touched (this pass)

- commands/manage.md: Simplify rebase-up brief now uses the old tip SHA written out, not `$old`; leftover-remove exit 2 list matches `checkout.sh remove`.
- agents/review.md: diff base is the dependency branch when stacked, else `origin/<baseBranch>`.
- agents/tech-lead.md: per-task diff names `origin/<baseBranch>` as the base branch.
- pipelines/debug.md: rewrapped the long line (optional fix).
- docs/guide.md: "the review, suite, and tech-lead gates work in throwaway scratch checkouts they remove after their reports" (optional fix).

All five Required-fixes boxes ticked in the ticket. Replacement text applied verbatim (line wrapping only).

## Doc claims

- manage.md "exit 2 is a refused target (an untagged clone, a dir holding checkouts, a non-directory, or a path inside another checkout)": scripts/checkout.sh `cmd_remove` (die 2 on `blocked_ancestor`, `refuse_inside_checkout`, `link | file`, `untagged`, `refuse_holding_checkouts`) and usage header lines 68-69; a task checkout is removed with exit 0.
- review.md / tech-lead.md "the scratch has no local base branch": `checkout.sh scratch` fetches only the listed branches as local branches; the base is reachable as `origin/<baseBranch>`.
- manage.md "a shell variable does not survive from one command to the next": each Bash call is a separate shell (common.md Shell commands).

## Tests

- Lint (`commands.lint`): pass.
- Unit (`commands.unit`): 71 tests, OK (18 skipped). No tests read prompt text; no pre-existing test edited.
- No mutation checks: docs-only diff, no tests written.
- Codegen/build: not set.

## Scope check

`git diff --name-only main...HEAD` lists only agents/, commands/, pipelines/, references/, docs/, CHANGELOG.md.

## Invariant check

- Rules agree across agents: exit-2 meaning in manage.md now matches the script; common.md:81 keeps "such as a task checkout, ..." which is correct for `scratch` (which refuses a task checkout) and is phrased as examples.
- Plugin paths portable: unchanged, all `${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh`.
- Merging stays gated: unchanged.

## Unverified assumptions added

None.

## Out-of-scope findings

None.

## Status

needs_review
