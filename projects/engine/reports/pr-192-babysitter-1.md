# PR #192 babysitter tick 1: ESCALATE

- PR: #192, ENG-130, branch `eng-130-board-questions-link-code-permalinks`
- Head SHA: fecb52ef115bed8923f3c1b6b27b2060b3c929e0 (matches expected). Open, draft.
- Rerun tally: none (unchanged, zeros). No rerun, no fix, no push.

## Failed check

- Job: `check`, run 45047532107, job 137285289888 (4m40s)
- Failing step: `Acceptance tests` (`python3 -m unittest discover -s tests/acceptance`), 568 tests, 1 failure
- Test: `test_allow_coverage.AllowCoverageTest.test_every_prompt_call_is_allowed_or_exempt`, `tests/acceptance/test_allow_coverage.py:199`
- Signature: `bash code-repo.sh: no allow.sh rule matches and the script is not exempt`

## Classification

Scoped code defect tied to the diff, not a flake or infra issue. The PR adds a prompt call to `code-repo.sh` that has no matching `allow.sh` rule and is not on the exempt list. The diff touches `agents/research.md`, which has `bash ${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.sh "$PROJECT_DIR"` at line 56. The same call pattern also appears in `agents/spec-gate.md:38`, `agents/ticket.md:238`, and `commands/manage.md:615`. Those three are not in the diff, so the coverage test probably flags the research.md call.

## Why not mechanical

The fix is to add an allow rule or an exemption, or to restructure the prompt call (for example, move it into a script). Each of these is a design choice about permissions or prompt structure, not a tool-determined output. Per common.md, that is ESCALATE. Nothing was tried in a scratch checkout.

## Suggested owner action

Either add an `allow.sh` rule covering the `code-repo.sh` call from `agents/research.md`, or move that lookup into a script under `scripts/` that the prompt calls. Then rerun `python3 -m unittest discover -s tests/acceptance` locally.
