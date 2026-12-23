# ENG-319: Reject a non-port argument in serve.py before it builds state paths

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths include `scripts/**`; the change runs no `gh pr` step); Plugin paths stay portable (Paths include `agents/**`, `commands/**`; the prompt call lines keep `${CLAUDE_PLUGIN_ROOT}`); Rules agree across agents (Paths include `references/**`; the `serve.py` call lines in `references/common.md` must keep agreeing with the script's accepted arguments)
- **Unverified assumptions**: none (the fix is string validation on an argument; a test runs the real script)
- **LOC estimate**: 15 (`scripts/serve.py`: one port-check helper called by `start`, `stop`, and `status`; tests excluded)
- **Depends on**: ENG-288, ENG-283
- **On merge**: none
- **Source**: BACKLOG item "[follow-up ENG-288] scripts/serve.py `serve` builds the `<port>.pid` and `<port>.log` paths from the unvalidated port argument"; `reports/ENG-288-implementer-7.md` and `reports/ENG-288-review-8.md`

## Context

`scripts/serve.py` (ENG-288's port of `serve.sh`, not yet on `main`; read at branch `eng-288-port-serve`) joins the raw `<port>` argument into `<state>/<port>.pid` and `<state>/<port>.log` in `start`, `stop`, and `status`. A value such as `../x` therefore writes the pid file and log outside the state dir, and `stop` reads a pid from, signals the group of, and removes a file outside it. The old `serve.sh` did the same, and ENG-288 kept it under the port rule; nothing validates the port, and no test passes a non-numeric one, so the gates never saw it. The same pattern appears only here: `grep` finds no other script that builds a path from a port argument.

Docs: `references/common.md` Processes

## Scope

1. In `scripts/serve.py`, add one check that a port argument is a canonical TCP port: ASCII decimal digits only, no sign, space, or leading zero, in 1 to 65535. Call it from `start` (the `<port>` argument), `stop`, and `status`, before `state` is joined with the port and before anything is started, signalled, read, or written for it. A failing port makes the script print a message on stderr that names the offending value and exit 2, the usage-error code the script already uses for bad arguments. Wrong argument counts keep their current usage message and exit 2, checked first. A valid port behaves as before in every case.
2. `listening` currently swallows `ValueError` and `OverflowError` from `int(port)`; leave that as is (the check makes it unreachable from the CLI, and the change is not a refactor).
3. `references/common.md` Processes: the sentence that describes the `serve.py` call states what `<port>` is. Add that `<port>` must be a TCP port number and that anything else is rejected with exit 2. The implementer writes the sentence against the code it builds. The other prompt statements of the call (found by grepping `agents/ commands/ pipelines/ references/ docs/ README.md` for `serve.py`) name `<port>` without a rule and need no edit.
4. Tests in `tests/acceptance/test_serve.py` (the regression test lives there; extend its existing case class and helpers). Existing tests are unaffected: every one passes a numeric free port. The serve model test and its model file (both added by ENG-288) are not edited: the model runs the old `serve.sh` as one of its two implementations, which accepts any port, so an invalid-port transition cannot hold for both.

**Out of scope:** a state-dir-relative containment check on the joined path (the port check makes the joined name a plain `<digits>.pid`/`.log`); validating `<dir>` or the command; changing the state dir lookup; other `scripts/*.py` ports.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] For each of `start`, `stop`, and `status`, a port argument that is a path (`../x`, `a/b`), empty, non-numeric, signed, padded with whitespace, zero, over 65535, or has a leading zero exits 2, prints a stderr message naming the value, and creates, reads, signals, and removes nothing outside or inside the state dir for it: a test with a pid file planted outside the state dir at the path the traversal value would reach (holding a live process group's pid) asserts that file and its process survive `stop`, and that no `.pid` or `.log` appears outside the state dir after `start`. At the base the traversal case exits 0 or 1 and writes or deletes outside the state dir, so the test fails there.
- [ ] A canonical port at each end of the range (1 and 65535, with `status`, which touches no server) is accepted and reports `stopped`; a test fails if the check rejects a valid boundary value or accepts a value just past it (65536, 0).
- [ ] `start` with a wrong argument count still prints its usage message and exits 2 whatever the port holds; a test fails if the port check runs first and changes that message.
- [ ] The existing serve acceptance and model test cases pass with their assertions unchanged.
- [ ] `references/common.md` Processes states that `<port>` is a TCP port number and that other values are rejected with exit 2 (review compares it with the script).
- [ ] `commands.lint` passes, and `test_load_budget.py` and `test_allow_coverage.py` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none
