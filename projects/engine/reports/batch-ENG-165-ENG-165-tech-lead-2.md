# Tech-lead gate, batch ENG-165

Decision: no blockers, no untested hotspots. Draft PR opened.

- PR: https://github.com/NicholasKChoi/code-factory/pull/228 (base main), new, head 7ccb92aac4cf6b9996c75d4e5c40271d64086ce8, branch eng-165-chore-type-mismatch.

Merge risk: **low** - prose-only edits to agent and pipeline prompts; a revert fully undoes it, and no script, schema, or criticalPaths symbol is touched.

Review focus: No hotspots: prompt prose only, no runnable code; the rule agrees with `agents/review.md`'s unchanged Chore bullet.

Reviewed: `origin/main...eng-165-chore-type-mismatch` (2 commits), 5 files (CHANGELOG.md, agents/spec-gate.md, agents/ticket.md, commands/manage.md, pipelines/standalone.md), +27/-4. Invariants checked: rules agree across agents (ticket, spec-gate, review, standalone pipeline, Re-spec route agree); no state format change; no plugin absolute paths; no PR open/merge path.

Non-blocking notes:
- `agents/ticket.md` Write bullet: the new sub-list splits the Type bullet, and the "A Docs ticket names each doc..." sentence is now wrapped oddly after the report sentence.
- `pipelines/standalone.md` and `commands/manage.md` new lines run past the file's ~100-column width.
