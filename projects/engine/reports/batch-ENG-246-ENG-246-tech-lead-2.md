# Tech-lead report: batch ENG-246-ENG-246

Decision: no blockers, no untested hotspots. Opened one draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/338, base main, new, head 2633aa09a09f8bd47e93a848b1b9939a4793fb34

## Merge risk
**medium** - changes the checkpoint write and read paths of `refresh.py` and `next.py` and adds allow-list rules (a public config surface), all backward-compatible and undone by a revert.

## Review focus
- `scripts/state.py:92-107` - a crash or failed write could leave the checkpoint truncated, or a stale temp could block the next write - pinned by `tests/acceptance/test_state.py`: test_a_stale_temp_does_not_block_or_leak, test_a_failed_write_removes_its_temp, test_a_raising_fn_or_a_malformed_file_leaves_the_target_and_no_temp
- `scripts/refresh.py:60-72` - error-class mapping for a malformed or non-object checkpoint - pinned by `tests/acceptance/test_merge.py`: test_a_checkpoint_that_is_not_json_names_the_parser_error_and_the_file_once

## Reviewed
Range: merge-base(origin/main, eng-246-state-py-shared-state-reader)..2633aa0, 6 commits, 8 files, +427/-50 (scripts: state.py +109, next.py, refresh.py, allow.sh +7; the rest tests). Checked invariants (no violation; no state format change, so no migration needed), irreversibility, security, and the producer paths for each behavior change in `next.py` and `refresh.py`.

## Notes
- `allow.sh` adds seven allow rules for scripts that do not exist yet (batch, backlog, reconcile, rework, model, gate-skip, runlog). The ticket asks for this and the rules are scoped to the plugin scripts dir; follow-up tickets must create them.
- Behavior difference, benign: `refresh.write_head` now re-reads the checkpoint inside `update_checkpoint` instead of writing the object read earlier, which narrows a lost-update window.

## Verdict
verdict: OPENED
pr: ENG-246 338 2633aa09a09f8bd47e93a848b1b9939a4793fb34 new
