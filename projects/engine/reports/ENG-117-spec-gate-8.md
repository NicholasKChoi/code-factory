# ENG-117 spec gate 8

**Verdict: READY**

ticket-lint printed no errors or warnings. I read `origin/main` for `scripts/lock.sh`, `commands/manage.md`, `docs/guide.md`, `tests/acceptance/test_lock.py`, `INVARIANTS.md`, and `TASK-GRAPH.md`. I did not run a scratch checkout. The three gaps from gate 6 are closed:

- **Board flow**: the wait offer is now an in-session prompt in every mode (Q129, option A), stated as an exception in the manage.md Manager lock text, the Question board section, and the Load state paragraph. Those two sections are the places at the base that state the `retro` exception (manage.md lines 142 and 462).
- **Missing owner**: the ticket now says `wait` passes `acquire`'s no-owner message through from the child. Only a missing `<mode>`, `<PROJECT_DIR>`, or a bad timeout gives the `wait` usage line. This matches the base `need` helper, where the usage line comes only from `len(args) < n` and the no-owner message from `who and not owner`.
- **Final-attempt test**: it now sets the poll interval above the timeout, so the deadline attempt is the only attempt after the release and the test can fail.

Checks against the base:
- Grounding: the `acquire` branch, the `need` helper, the `exec 8>` and `flock 8` lines, `LEASE`, `lapsed_warning`, the final `usage:` line, `$L` in manage.md, and the guide's "Manager locks and the footer label" list all exist as described.
- Existing tests: `LockExitCodeTest.test_exit_codes` has an "unknown command" row that does not assert the usage text, so extending the usage line breaks nothing. `test_allow_coverage` needs no change, because `lock.sh *` is already allowed.
- Hotspots (high risk): each has a criterion with a test that can fail.
  - Takeover of a live holder: criterion 1.
  - Premature `ACQUIRED`, or treating a non-0/3 child exit as success: criterion 7.
  - Mutex held across the sleep: criterion 6.
  - Shared lease clock: criterion 3.
  - Missing final attempt: criterion 5.
  - Releasing the holder only after the first-refusal stderr line: criterion 2.
- Invariants: the three named (Rules agree, Merging stays gated, Plugin paths stay portable) are the ones whose `Paths:` match. The ticket's criteria contradict none of them.
- No other open ticket in TASK-GRAPH.md rewrites `lock.sh`. ENG-116 only shares the CHANGELOG section, and the ticket says to add the bullet without depending on it.

## Notes (non-blocking)

- manage.md has a third statement of the owner-question channel, in the Owner questions paragraph at about line 451. It says the board is the default channel and that `AskUserQuestion` is used only when `questionBoard` is false. It does not name `retro` today, so it is already loose. The implementer may add a half-sentence there pointing at the wait-offer exception, for consistency with the "Rules agree" invariant.
- The default timeout has no test. Criterion 1 only requires a value below 10 minutes and a header statement, and no test can pin that without a stale number. Review's reading of the header covers it.
- `docs/guide.md` line 302 (the `--force` takeover sentence) could mention waiting as an alternative. This is optional, and the ticket already states "the takeover sentence stays true".
