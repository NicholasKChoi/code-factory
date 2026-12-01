# Simplify pass, batch ENG-187..ENG-206

simplify-proof: eng-195-retro-due-check commit 7bbcb651265a0e612dd99bf9f96f9c49ea4e54fe

## Trimmed
- eng-195-retro-due-check: /simplify ran (4 review agents). Applied one fix: `transitions` in scripts/retro-gather.sh parses each TASK-GRAPH version once (memoized `graph_rows`) instead of once per use. `test_retro_gather.py` passes (43 tests); bash -n and shellcheck clean. Committed, not pushed.

## Skipped findings (eng-195)
Behavior changes or work beyond the diff: replacing `stateSha` alias with a migration, moving `trigger` into next.sh, recording covered milestones instead of replaying history, `git log retro.sha..HEAD` narrowing, shared migration/test helper for 015/016, shared markdown-table parser, `board.update` in-process for `handoff`, merging test cases into tables, `decide_due` tuple shape.

## Skipped trims (not trimmed, untouched)
- eng-187-deny-background-agent-launches
- eng-202-migration-check-rejects-000
- eng-206-ci-node24-actions
