# ENG-191 spec-gate report 4

Checked at the ENG-178 branch tip (`eng-178-drive-resume-after-interactive`, not integrated). `ticket-lint.py` printed no errors or warnings. Prior report spec-gate-2 listed four gaps; re-spec 1 closed each of them.

## Notes

- Grounding holds. `take_request`, `request_loop`, `interactive_wait`, `intake.drive_request_path`, and `RequestLoopTest.__init__` (`setattr(self, methodName, self.quiescent(body))`) exist at the tip as the ticket describes. `quiescent` returns a plain function, so the dotted-name cause is right. The class carries `skipIf(discord is None)`, which is why the subprocess criterion needs `discord` importable.
- Tests that depend on the change: a search of `bot/tests`, `tests/`, `scripts/` and `docs/` for `.taken`, `take_request` and `drive_request_path` found the existing `RequestLoopTest` cases and `test_intake`. `scripts/control.py` and `tests/acceptance/test_control.py` only read the request path. The one existing test that places a request mid-read (a full request landing during a lean take) leaves a taken file named for the test process's own pid, which the ticket's "live pid is left alone" rule keeps untouched. Scope's rule for existing tests covers it.
- Docs: the `bot/run.py` module docstring, the `request_loop` and `take_request` docstrings, and the `docs/guide.md` drive request paragraph (lines 419-421) are all in Scope. Lines 299 and 495 describe the lean precedence and are not made untrue.
- Risk `high` matches the strongModelTriggers comment. The hotspots (pid-liveness decision, atomic claim, order of rename/read/remove/start, and a leftover surviving a wait) each have a test criterion that fails when the logic breaks.
- No overlap with another open ticket: ENG-118 and ENG-102 are not in the graph as open work on `take_request`. There is no rule exception against a statement in `agents/`, `commands/`, `pipelines/` or `references/`.
- Non-blocking: a pid that the OS has recycled to an unrelated live process leaves the leftover unrecovered until that process exits. The implementer may note this in the docstring.
- Non-blocking: `request.0.taken` or a negative pid parses as an integer, and `os.kill(0|-n, 0)` signals a process group. The implementer should treat only positive integers as pids. Either outcome starts nothing and loses nothing, so it is not a gap.
- Non-blocking: a leftover the bot's own pid cannot restore stays named for this process until restart. This matches the "live pid is left alone" rule.

## Verdict
verdict: READY
