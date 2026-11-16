# Tech-lead: batch ENG-032-ENG-032

## Decision

OPENED. No blockers, no untested hotspots.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/78 - base `main` - new - head a1f905e0c218bbe3ef9f5279315814d403e1a46e (draft)

### Merge risk
**low** - prose-only change to manager instructions; a revert fully undoes it, and it touches no public surface, schema, or `criticalPaths` file.

### Review focus
No hotspots: two sentences of manager prose; every reader of `openPRs` (Batch gate, Rebases, babysit) acts only on open PRs, so removing a merged PR's entry changes no decision.

## Reviewed

- Range: origin/main..a1f905e (fa21abd, a1f905e), branch eng-032-prune-merged-openprs.
- Files: commands/manage.md (+4/-2), CHANGELOG.md (+1). Total +6/-3 LoC, prose only.
- Stack check: one task on `main`; the diff holds only this task.
- Invariants: "Rules agree across agents" holds. Grepped agents/, commands/, pipelines/, references/,
  and templates/ for `openPRs` and `rerunTally`. Step 0.4 ("Update checkpoint.json (lastBaseSha,
  openPRs)") does not contradict the new rule. Auto-merge (manage.md:829) and babysit's merge on
  GREEN both reconcile per step 0 (Merges), so both inherit the removal. Rebases and babysit write
  only for open PRs. pipelines/milestone.md starts `openPRs` empty. "Merging stays gated" is
  untouched: no new create, ready, or merge path.
- No issue line: the ticket's Source is a BACKLOG item, not a `GitHub issue #<n>`.

## Non-blocking notes

- The PR body includes the attribution line, placed above the `<!-- cf-stack -->` marker so the
  stack footer stays last in the body.
