# Tech-lead report: batch ENG-033-ENG-033 (tech-lead-1)

## Decision

**PASS: one draft PR opened.** No blockers and no untested hotspots.

## PRs (bottom to top)

- ENG-033: https://github.com/NicholasKChoi/code-factory/pull/80, base `main`, **new**, head `fe7bf8eb538e3308f1a40cbc49ee1509e9f66781`

### Merge risk
**low** - prompt text only: a revert fully undoes it, and it touches no public surface (API, schema, CLI arguments, config, state format) and no `criticalPaths` file.

### Review focus
No hotspots: the change is prose in one manager prompt, which no test can pin. It removes work rather than adding it: the new path only changes a row's status, pushes nothing, and opens, edits, or merges no PR.

## What was reviewed

- Range: `origin/main..eng-033-tested-same-head-in-review` (023d680, 56bf323, b370809, fe7bf8e)
- Files: `commands/manage.md` (run gate list item 5; Batch gate step 1, step 4's stop clauses, and the line after step 5), `CHANGELOG.md` (Unreleased entry)
- LoC: +27/-6 in total; +21/-6 in manage.md
- Invariants:
  - Rules agree across agents: I grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and README.md for the skip rule and for `tested`/`in_review` transitions. The only statements are in manage.md's Batch gate. The gate table row "batch of `tested`" and `next` step 2's pending-batch checks stay true, because a skipped task stops being `tested`. The old restatement after step 5 was deleted rather than reworded, so step 1 is now the only statement of the rule.
  - Merging stays gated: the new path only sets a row status. It pushes nothing and opens, un-drafts, or merges no PR. Auto-merge still needs every gate and a tech-lead body at the PR's head.
  - State upgrades and plugin paths: not touched (no state format, template, or path change).
- Irreversibility, security, concurrency: none introduced.
- Open questions: PROJECT.md lists none.
- Stack check: one branch, whose diff against `origin/main` holds only this task. ENG-031 (PR #79) is integrated, so the stack footer lists only #80.
- Issue line: none. The ticket Source is a BACKLOG.md item, not `GitHub issue #<n>`.

## Non-blocking notes

- Run gate list item 5 (manage.md:669-671) gained "or on any `tested` task step 1 would skip". This hunk is outside the Batch gate section. It is needed, because without it a same-head task above an `in_review` dependency would never start a Batch gate. The ticket's Scope had listed the gate table row as unchanged; review approved the hunk.
- Behavior to be aware of: if the task went back to rework after a post-PR review comment and the rework added no commits, the task now returns to `in_review` silently, and nothing is posted on the PR to answer that comment. Previously it stuck at `tested`. This is not a blocker, but the owner may want a PR comment in that case.
- Pre-existing, outside this diff: manage.md step 2 (Simplify) repeats a line, "the lower branch there, so its ref may already be the new tip), run" (around line 801).
- The PR body file was written inside the scratch checkout (`.pr-body-80.md`) and is removed with the scratch.
