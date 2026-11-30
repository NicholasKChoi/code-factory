# ENG-186 acceptance-test 18

Branch eng-186-enforce-context-cap-with-agent-hook, tip b3e903f6c3ac139ea7208c5929be9d65f7ff4aab. Task checkout reused as is; no files changed or committed by me.

## Tests written

None. The diff's own specs, `tests/acceptance/test_agent_cap_guard.py` and the edited `tests/acceptance/test_drive_loop.py` (`SessionLaunchTest`, `PassDriverTest`), already cover every criterion observable through the boundary:

- Deny table over the deny set, with and without the `code-factory:` prefix: reason names the context cap, the `.cap` marker is written.
- Allowed agents over the cap: ticket and the other non-deny-set types, plus near-miss names.
- Exact-cap deny and just-under allow.
- Cap off (0, unset, stream unset).
- Fail open on bad stdin, an unreadable stream, and an invalid cap.
- Sub-agent events not counted.
- Every session's `--settings` registers the hook plus `enabledPlugins`; the driver args carry no hook.

I judged them against what they claim and found nothing uncovered. The debug.md CONFIRMED ordering criterion and the docs criterion are prose-only, which review reads.

## Run (harness ran)

- `python3 -m unittest test_agent_cap_guard test_pass_context test_drive_loop` in `tests/acceptance`: 86 tests, OK.
- `test_allow*.py`: 29 tests, OK (the manage.md plugin-path mention passes).
- Lint pieces run by hand in the task checkout: `bash -n scripts/*.sh`, `py_compile` of the specs, and `shellcheck -S warning` on the guard and drive-loop, all clean.

## Mutation checks

None required: I added no tests, rows, or assertions. The specs were the implementer's and were mutation-checked in its report. No scratch checkout was created and the task checkout was not touched.

## Failures

None.

## Criteria not expressible in this harness

- The `pipelines/debug.md` CONFIRMED ordering and the docs wording are prose, left to review.
- Whether Claude Code actually honors the hook (an unverified assumption in the ticket) cannot run here.

## Verdict

verdict: PASS
tip: b3e903f6c3ac139ea7208c5929be9d65f7ff4aab
