# ENG-186 review 17 (delta d2ed43d..b3e903f, text-only rework check)

Both Required fixes from review 15 landed verbatim; the change touches only those two places.

- commands/manage.md:261: `${CLAUDE_PLUGIN_ROOT}/scripts/agent-cap-guard.sh` is now `agent-cap-guard.sh`. Script name kept. `tests/acceptance/test_allow_coverage.py` passes (19 tests OK).
- scripts/agent-cap-guard.sh:3-5: the comment now reads the three replacement lines exactly. `bash -n` is clean.

Diffstat: 2 files, 3 insertions, 2 deletions. No test files, code, or other docs changed.

## Blocking findings
None.

## Verdict
verdict: APPROVE
tip: b3e903f6c3ac139ea7208c5929be9d65f7ff4aab
