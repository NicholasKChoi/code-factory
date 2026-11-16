# Simplify ENG-031

Branch eng-031-stacked-rework-batching, old tip 341ba91, new tip af3ca8aee47fefdad6d4db4f532edc27b31f91ea. Nothing pushed.

Diff is markdown only (agents/tech-lead.md, commands/manage.md, CHANGELOG.md), so no unit tests apply (commands.unit not run; lint is script-only).

Trims (2 files, -5/+2 lines), each a restated rule:
- tech-lead.md Untested hotspots: dropped "Entries come from batch members' diffs only", already stated under "Flag only these".
- tech-lead.md step 4: dropped "Never create or edit a base-only branch's PR", already covered by step 2 and the step 3 push rule.
- manage.md Batch gate step 1: dropped "A dependency whose own dependency is in the batch is never base-only", which restates the "none of its own dependencies is in the batch" condition.

No style-source or LESSONS rule undone (the one LESSONS entry is scripts-only). Comment bar and shipped-artifact hygiene OK.
