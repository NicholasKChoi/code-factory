# Tech-lead: batch ENG-045-ENG-045

## Decision

PASS - opened 1 draft PR.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/92 - base `main` - new - head `63a5156d8defccc1f33b04380829d29c33c12304`

  ## Merge risk
  **low** - prompt text only; a revert fully undoes it, and it touches no public surface (API, schema, CLI, config) and no `criticalPaths` symbol.

  ## Review focus
  No hotspots: the manager's definition moves to a shared reference with the same semantics, and the two agents gain a stop that only fires on a rewritten replay, which the script already limits to a checkout that held `origin/<branch>` before the call.

## Reviewed

- Range: `origin/main...63a5156` (commits 9dcffd8, 63a5156).
- Files: references/common.md, commands/manage.md, agents/implementer.md, agents/docs.md, CHANGELOG.md.
- LoC: +42/-17 total; +36/-17 reviewable (CHANGELOG excluded).
- Checked: the "Rules agree across agents" invariant (the patch-id pipeline now appears only in references/common.md; agents/tech-lead.md line 109 still describes the manager's sync correctly; no doc says only the manager checks). The manager-only rules (recorded-head skip, human-stop, dependents) remain in manage.md. The new generic skip for "no origin/<branch>" does not change the manager's behavior, because the manager syncs only open-PR tasks, and those already hold the ref. Agents can find the checkout path before the call (`$FACTORY_DIR/<worktreeRoot>/<branch>`). No issue line: Source names no `GitHub issue #<n>`.

## Non-blocking notes

- The text does not say whether a failure while taking the pre-call list should stop the agent before it calls `checkout.sh task` or after. Both ways end `blocked`, so both are fail-safe.
- If `origin/<branch>` disappears during the call (for example, the branch was deleted on origin after merge), the post-call list fails and the agent blocks. This is fail-safe and rare.
- Merge risk is rated low even though no test can pin prompt text. Nothing above `low` applies.
