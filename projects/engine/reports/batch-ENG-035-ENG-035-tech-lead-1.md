# batch-ENG-035-ENG-035 tech-lead 1

## Decision

OPENED. No blockers and no untested hotspots.

## PRs (bottom to top)

- ENG-035: https://github.com/NicholasKChoi/code-factory/pull/72 (#72), base `main`, **new**, draft, head `e2e96c3876c02879808078ee43af813bf5f61eb8`

### Merge risk
**low** - prompt text only: a revert fully undoes it, and it touches no public surface and no critical-path symbol.

### Review focus
No hotspots: a wording change to one rule in one agent prompt. The worst case is one PR body with `Refs` where it should say `Fixes` (or the reverse), which the owner can fix by hand. No other agent, command, or script states this rule.

## Reviewed

- Range: `origin/main..eng-035-close-issue-discarded-sibling` (27aa2e9, 15b44fa, e2e96c3)
- Files: `agents/tech-lead.md` (Issue line rule, lines 137-154), `CHANGELOG.md` (Unreleased entry)
- LoC: +16/-9
- Checks:
  - Invariants: "Rules agree across agents": only `agents/tech-lead.md` states the Fixes/Refs rule. A grep of agents/, commands/, pipelines/, and references/ for `GitHub issue #`, `Fixes #`, and `whatever` found no other statement of which tickets count. `agents/ticket.md:54` only defines the Source form. "Plugin paths stay portable": the graph.sh call uses `${CLAUDE_PLUGIN_ROOT}`. "Merging stays gated": unaffected.
  - `scripts/graph.sh get <id>` exists. `archive` writes `ARCHIVE.md` beside the graph, which matches the prompt. `discarded` and `superseded` are real graph statuses (graph.sh:95).
  - Tech-lead has `PROJECT_DIR` from its launch, so `$PROJECT_DIR/TASK-GRAPH.md` resolves.
  - Stack check: one branch, and its diff against `origin/main` holds only this task.
  - Issue line: the ticket Source is a BACKLOG.md item, not `GitHub issue #<n>`, so the body has no Fixes or Refs line.

## Non-blocking notes

- The rule sits in prompt text, and no test exercises it. That is acceptable for a prompt-only change, but the Fixes/Refs choice can only be verified by reading PR bodies after the fact.
- I first wrote the temporary PR body file at `worktrees/tech-lead-ENG-035-body.md`, one level above the scratch checkout. I removed it after use, and nothing remains.
