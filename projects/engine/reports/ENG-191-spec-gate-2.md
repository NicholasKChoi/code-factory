# ENG-191 spec-gate report

Checked at the ENG-178 branch tip (`eng-178-drive-resume-after-interactive`) because ENG-178 is not integrated. `ticket-lint.py` printed no errors or warnings.

## Notes

- Grounding holds. `take_request`, `request_loop`, `interactive_wait`, `intake.drive_request_path`, and `RequestLoopTest.__init__` (`setattr(self, methodName, self.quiescent(body))`) exist at the tip as described. A search of `bot` and `tests` for `setattr(self` finds only `RequestLoopTest`, so the "other classes" clause is correct.
- The docs search is correct: `.taken` appears only in `bot/run.py` and in the unrelated `tests/acceptance/test_run_pass.py` `taken` helper.
- Stale-doc search: the `bot/run.py` module docstring (lines 15-19), the `request_loop` docstring, and the `take_request` docstring are in Scope. `docs/guide.md` lines 299, 419-421, and 495 describe the request and the lean precedence. None says what happens on a crash, so none is made untrue.
- Risk `high` matches the trigger. Diagram, Depends-on, size (40 LOC), and On merge `none` are fine. A rule exception exists (the leftover is recovered unless its pid is alive), but it adds no exception against a rule stated in `agents/`, `commands/`, `pipelines/`, or `references/`. Nothing there states the crash behavior.

## Spec gaps

- Acceptance criteria 3 and 4 - the end state after a recovery is stated only for criterion 1 ("no taken file or request remains"). With a leftover and a newer request both present, nothing says what happens to the losing one. For example, leftover lean with newer full: is the lean leftover deleted, or does it stay and start a second drive on the next sweep? Leftover full with newer lean: is the newer lean request consumed or left at the path? An implementer would guess, and a leftover that survives can start a second drive one sweep later. Fix: add a criterion that after the sweep (and a following sweep) in each precedence direction no taken file or request remains and the drive count is still 1. Add that a leftover still waiting (criterion 4) survives byte-identical or as a restored request.
- Scope bullet 1 and criterion 2, an untested hotspot at `high` risk - the decision "is this leftover's pid running" is the one place a wrong answer loses a request (a live take wrongly stolen) or never recovers it. Nothing pins the edge cases: a pid the bot cannot signal (`PermissionError` from `os.kill(pid, 0)`), a malformed pid in the filename (for example `request.abc.taken`), and two bots recovering one leftover (the claim must be atomic, such as a rename to the claimer's own pid name, or the drive starts twice). Fix: add criteria with tests that fail when this logic breaks: an unsignalable-but-live pid is left alone; a filename that does not parse as a pid is not treated as a leftover, or is logged and skipped, and it does not stop the sweep; a leftover claimed by one recoverer is not claimed again, shown by two concurrent recoveries starting one drive. The test also covers a crash during recovery (the recovered file is itself a leftover named for the recoverer's pid).
- Scope, Docs bullet - "need a sentence only if the recovery is owner-visible there, otherwise unedited" leaves the decision to the implementer. [mechanical] Fix: state it. Either `docs/guide.md` lines 419-421 (the drive request paragraph) gain one sentence that a request taken by a bot that dies mid-take is picked up again on a later sweep, or the ticket says the guide is left unedited and why. The module and function docstrings are already required. [mechanical]
- Acceptance criterion 7 - "whether or not `discord` is installed" cannot be shown in one test environment as written. A subprocess run only exercises whichever case the environment is in. Fix: require the subprocess run to pass with `discord` importable, and, if the without-`discord` case is wanted, name how the test simulates it (for example an empty `discord` stub dir on the path of the subprocess). Otherwise drop the clause, since the dotted-name failure is independent of the import.

## Verdict
verdict: NEEDS_SPEC
gaps: 4 owner=0 mechanical=1
