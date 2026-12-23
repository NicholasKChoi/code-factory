# ENG-286 acceptance-test 12

Tip checked: b50ed71a339a5376d04edb2ff547ce8216a84814 (task checkout clean, `scripts/locate.sh` gone, `scripts/locate.py` present).

## Tests written

None. The specs the diff already adds (`test_locate.py`, `test_locate_model.py`) and the updated existing tests cover every criterion, so I added no duplicates and committed nothing.

## Run

I ran `python3 scripts/test-parallel.py` through `run.sh` in the task checkout (`commands.acceptanceSetup` is empty). The harness ran: 140/140 modules passed in 320s. That includes `test_stale_body_port`, the module that failed before, which now passes. `test_locate`, `test_locate_model`, `test_code_repo`, `test_allow_coverage`, `test_load_budget`, `test_checkout`, `test_python_allow_rules_migration`, and `test_task_clones_migration` are in that suite and pass.

## Skipped tests

The runner's tail showed per-module ok lines only, not per-test skip counts. No module failed, and I saw no skip reported as setup-caused.

## Mutation checks

None. I added no tests, so there is no new item to break. I created no scratch checkout and made no edits to the task checkout, whose `git status --short` is empty.

## Criteria not expressible

None.

## Verdict

verdict: PASS
tip: b50ed71a339a5376d04edb2ff547ce8216a84814
