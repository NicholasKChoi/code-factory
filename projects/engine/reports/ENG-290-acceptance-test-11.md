# ENG-290 acceptance-test report 11

Harness ran: `python3 -m unittest test_agent_phase test_agent_phase_model test_drive_loop test_allow_coverage` from `tests/acceptance` via run.sh at tip a82a912: 227 tests, OK, no skips. After my commit, `test_agent_phase` reran: 5 tests OK.

## Tests written

The implementer's specs already cover the ticket criteria: model tests on both impls, exit 0 with empty output, owner gating, NUL removal, recursion-limit payload, missing lock script, and drive-loop hooks. I added one row.

- `tests/acceptance/test_agent_phase.py` `test_phases` row "whitespace collapsed before the cut": a description of 100 `a` tokens separated by whitespace runs records `PREFIX: docs - a a a ...` cut to 120 characters. It pins the `.sh` order, collapse then cut.

Commit: 7c63868fe7a1b688f44eb18e38e1a0a65b0b9fe7 (test file only). Pass: 5/5 in `test_agent_phase`.

## Skipped tests

None.

## Mutation checks

Ran in scratch `mutate-ENG-290`, each break in `scripts/agent-phase.py`. Each was reset with `git checkout --` and `git diff --exit-code`. No provisioning commands were needed, because the repo has no dependencies. Run against `test_agent_phase` and `test_agent_phase_model`.

- `[:120]` to `[:121]`: fails "long text cut", "nul dropped after the cut", and the model `text_cut` test.
- `removeprefix("code-factory:")` removed: fails "agent and description" and the model prefix tests.
- Description `.strip()` removed: fails "blank description" and the model `description_blank` test.
- Agent `.strip()` removed: fails the model `agent_blank` test.
- Collapse removed: fails "whitespace collapsed" and the model `whitespace_collapsed` test.
- Rejected alternative, cut before collapse: passed at first. After my row it fails "whitespace collapsed before the cut".
- NUL dropped before the cut: fails "nul dropped after the cut".
- NUL replace removed: fails "nul dropped" and "nul dropped after the cut".
- Empty project not checked: fails the "no project" row of the call-count test and the model `project_empty` tests.
- Empty prefix not checked: fails the "no prefix" rows.
- Whitespace project treated as unset: fails the "project of only whitespace" row.
- Whitespace prefix treated as unset: fails the "prefix of only whitespace" row.
- Owner variable dropped from the subprocess env: fails every `test_phases` row.
- Only `ValueError` swallowed: fails the recursion-limit rows and the model `deep_nesting` and `json_array` tests.
- Lock stdout not discarded: fails "another owner's lock" and the model tests.
- Surrogate encode check removed: fails "a description stdout cannot print".
- `sys.exit(1)`: fails the exit-code assertions.
- `check=True` on the lock call: passes, but it is an equivalent mutation. The raised error is swallowed by `except Exception`, so exit 0 and empty output are unchanged. It is not a gap.

Tree record of the task checkout before and after (status clean, since the only change in between is the commit): hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, identical both times. The scratch was removed.

## Failures

None.

## Criteria not expressible

None. The hook-runs-as-`.py` assumption inside Claude Code is outside the harness, as the ticket states.

## Verdict
verdict: PASS
tip: 7c63868fe7a1b688f44eb18e38e1a0a65b0b9fe7
