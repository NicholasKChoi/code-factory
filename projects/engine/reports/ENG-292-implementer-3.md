# ENG-292 implementer report 3

- Ticket ENG-292, branch `eng-292-port-agent-cap-guard`, tip `41aa0588fef3be66a8bc33f5fd16ef03c8d4f5b8` (one commit on `origin/main` f04bd5d), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-292-port-agent-cap-guard`.

## Files touched
- `scripts/agent-cap-guard.py`: new stdlib port; callees run through `plugin.script_cmd`, stderr discarded, fail open.
- `scripts/agent-cap-guard.sh`: deleted.
- `tests/acceptance/models/agent-cap-guard.json`: one-shot model, 7 states, 38 inputs, 164+ transitions; `origin.commit` f04bd5d8268c5ed5bad76cb76831b33077750831 (the PR base tip).
- `tests/acceptance/test_agent_cap_guard_model.py`: `ModelCase` for the model plus a check that the live `.sh` is gone.
- `tests/acceptance/test_agent_cap_guard.py`: runs the `.py` via `sys.executable`; new OrderTest, ParityTest (bytes vs archived `.sh`), CalleeTest (py-only plugin dir, failing callees, empty stream env).
- `tests/acceptance/test_drive_loop.py`: `test_guard_hooks_are_built_per_session` swapped guard changed from `agent-cap-guard` to `agent-phase` (the only guard still `.sh`-only).
- `commands/manage.md`, `scripts/drive-loop.sh`, `scripts/usage-cap.py`, `scripts/agent-foreground-guard.py`: `agent-cap-guard.sh` -> `.py` in prose/comments.

## Tests run
- Before the `.py` existed and the `.sh` was deleted: model passed on the live `.sh` (176 tests; only the `.sh`-is-gone test failed, as intended until deletion).
- After: `test_agent_cap_guard_model`, `test_agent_cap_guard`, `test_modelcheck`, `test_allow_coverage`, `test_load_budget`: 432 tests OK. `test_drive_loop`: 82 tests, 2 subtest failures in the swapped-guard test, fixed as above; the fixed test passes (full module not re-run after the fix; the rest passed in the first run).
- Full `scripts/test-parallel.py` hit my 10-minute tool limit and was not completed; this is a gap, not a pass.
- Invariants encoded: usage check before context (no `.cap` marker when usage wins); empty stream env skips `usage-cap`; fail open on callee failure; the guard calls `pass-context` through the resolver, not a literal `.sh`; deny bytes equal the archived `.sh`; only the eight agents (with/without prefix) are denied.

## Pre-existing tests edited
- `test_drive_loop.py:test_guard_hooks_are_built_per_session`: `swapped = "agent-phase"` instead of `"agent-cap-guard"`; the test needs a guard that still has only a `.sh`, which the cap guard no longer is. Ticket step 3 allows this ("a guard that still has only a `.sh` keeps `bash <.sh>`"). `session_hooks` needed no change (`guard_command` already resolves by file).
- `test_agent_cap_guard.py`: `SCRIPT` path and interpreter (ticket step 3); `guard()` gained an `argv` override.

## Doc claims
- Module docstring of `agent-cap-guard.py` is the old header with `.sh` -> `.py` names; each statement matches the code in `main()`.
- `commands/manage.md`: "(`agent-cap-guard.py`; its header lists them and why)" true: the docstring lists the eight agents.
- Comment edits in drive-loop.sh, usage-cap.py, agent-foreground-guard.py only change the extension; the script exists as `.py`.
- Not done: `drive-loop.sh` line 29 names `agent-cap-guard` without extension, left as is.

## Mutation checks
`mutation-items.sh` line: `at 41aa0588fef3be66a8bc33f5fd16ef03c8d4f5b8 a1bb5bece7eb6ad1`. Ran in scratch `mutate-292` (branch tip, no scratch edits needed; stdlib only, no provisioning). `tree-record.py` of the task checkout before and after: empty status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. Scratch removed. Breaks are in `scripts/agent-cap-guard.py`.

| item | break | failing line |
|---|---|---|
| tests/acceptance/test_agent_cap_guard.py:153 | swap order: context check before usage | tests/acceptance/test_agent_cap_guard.py:156 |
| claim tests/acceptance/test_agent_cap_guard.py:153 usage wins over context | swap order (above) | tests/acceptance/test_agent_cap_guard.py:156 |
| claim tests/acceptance/test_agent_cap_guard.py:153 no marker written when usage wins | usage denial path also runs `pass-context` | tests/acceptance/test_agent_cap_guard.py:157 |
| tests/acceptance/test_agent_cap_guard.py:155 | `deny` prints nothing | tests/acceptance/test_agent_cap_guard.py:155 |
| tests/acceptance/test_agent_cap_guard.py:156 | swap order | tests/acceptance/test_agent_cap_guard.py:156 |
| tests/acceptance/test_agent_cap_guard.py:157 | usage path also runs `pass-context` | tests/acceptance/test_agent_cap_guard.py:157 |
| tests/acceptance/test_agent_cap_guard.py:161 | usage reason "drive's" -> "drive" | tests/acceptance/test_agent_cap_guard.py:168 |
| claim tests/acceptance/test_agent_cap_guard.py:161 usage denial bytes equal the sh | same usage reword | tests/acceptance/test_agent_cap_guard.py:168 |
| claim tests/acceptance/test_agent_cap_guard.py:161 context denial bytes equal the sh | context reason "cap of" -> "cap" | tests/acceptance/test_agent_cap_guard.py:168 |
| tests/acceptance/test_agent_cap_guard.py:164 | usage row: usage-cap `return deny(` replaced by a no-op; context row: reason reworded | tests/acceptance/test_agent_cap_guard.py:167 (usage row), :168 (context row) |
| tests/acceptance/test_agent_cap_guard.py:167 | usage denial prints nothing | tests/acceptance/test_agent_cap_guard.py:167 |
| tests/acceptance/test_agent_cap_guard.py:168 | reworded reasons | tests/acceptance/test_agent_cap_guard.py:168 |
| tests/acceptance/test_agent_cap_guard.py:186 | `run("pass-context.sh", ...)`, a literal `.sh` (the rejected alternative) | tests/acceptance/test_agent_cap_guard.py:188 |
| claim tests/acceptance/test_agent_cap_guard.py:186 context check denies with only a `.py` pass-context | literal `.sh` call | tests/acceptance/test_agent_cap_guard.py:188 |
| tests/acceptance/test_agent_cap_guard.py:188 | literal `.sh` call (stdout empty, JSON parse inside `assert_denied`) | tests/acceptance/test_agent_cap_guard.py:188 |
| tests/acceptance/test_agent_cap_guard.py:190 | drop the fail-open `try/except` (callee missing) | tests/acceptance/test_agent_cap_guard.py:203 |
| claim tests/acceptance/test_agent_cap_guard.py:190 usage-cap error allows | usage exit code ignored; also deny on exit 1 without the `over` line | tests/acceptance/test_agent_cap_guard.py:203 |
| claim tests/acceptance/test_agent_cap_guard.py:190 pass-context error allows | pass-context exit ignored; also deny on non-zero without the `over` line | tests/acceptance/test_agent_cap_guard.py:203 |
| tests/acceptance/test_agent_cap_guard.py:201 | each of six rows broken as above (exit ignored, over line unchecked, no try/except) | tests/acceptance/test_agent_cap_guard.py:203 (row named in the subTest output each time) |
| tests/acceptance/test_agent_cap_guard.py:203 | usage exit code ignored (row "usage-cap exits 2 with an over line") | tests/acceptance/test_agent_cap_guard.py:203 |
| tests/acceptance/test_agent_cap_guard.py:205 | `if stream:` -> `if True:` | tests/acceptance/test_agent_cap_guard.py:214 |
| claim tests/acceptance/test_agent_cap_guard.py:205 empty env skips usage | `if stream:` -> `if True:` | tests/acceptance/test_agent_cap_guard.py:214 |
| claim tests/acceptance/test_agent_cap_guard.py:205 context still runs | return before the context check when the stream is empty | tests/acceptance/test_agent_cap_guard.py:214 |
| tests/acceptance/test_agent_cap_guard.py:210 | row `""`: `if True:`; row with stream: `if False:` | tests/acceptance/test_agent_cap_guard.py:214 |
| tests/acceptance/test_agent_cap_guard.py:214 | `if False:` (usage never runs) | tests/acceptance/test_agent_cap_guard.py:214 |
| tests/acceptance/test_agent_cap_guard_model.py:125 | restore `scripts/agent-cap-guard.sh` | tests/acceptance/test_agent_cap_guard_model.py:126 |
| tests/acceptance/test_agent_cap_guard_model.py:126 | restore `scripts/agent-cap-guard.sh` | tests/acceptance/test_agent_cap_guard_model.py:126 |

Model transitions (the JSON is not an item the script lists) were also broken: prefix not stripped (40 failures), a start-of-unit agent dropped (10), `rpartition(':')` alternative (`code-factory-x:implementer` denied: 5), `.lower()` alternative (`Implementer` denied: 5), list `subagent_type` accepted (5), non-zero exit on bad stdin (42), marker written when usage wins (16), callee stderr not discarded (29). Not breakable: removing the `isinstance(name, str)` check passes, since the catch-all fail-open covers it; the `subagent-type-number` row likewise passes under realistic breaks. I kept the check and row as documentation of behavior; honest gap.

## Codegen, build, lint
- No codegen/build. `py_compile` on `scripts/*.py tests/acceptance/*.py`, `bash -n scripts/drive-loop.sh`, `shellcheck -S warning scripts/*.sh`: pass. `migration-check.sh`: no output errors. `commands.unit` (bot tests) not run: untouched area.
- The full acceptance suite was not completed (see above).

## Invariant check
Rules agree across agents: `commands/manage.md` mention updated. Plugin paths: no new absolute paths. Merging stays gated: the guard only denies launches.

## Unverified assumptions added
None beyond the ticket's list.

## Defects fixed in added code
Plugin-dir helper in CalleeTest reused one directory across rows (a failing row broke later ones); now one `mkdtemp` per call.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 41aa0588fef3be66a8bc33f5fd16ef03c8d4f5b8
