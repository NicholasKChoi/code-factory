# ENG-333 spec-gate report

Read at `origin/main` (fetched). The lint ran with no errors and two warnings: `sibling-overlap` with ENG-335 on `docs/guide.md` (a hub file, so no Depends-on is needed) and `review-only` on the doc criterion (text no test can run, so review may confirm it).

The three gaps from report 2 are closed: the urgent order is fixed, the unserved board has a stated derivation and fallback, and `digest=None` is defined.

Checks that pass:

- Every name the Scope quotes exists at the base: `NoticeRecord`, `drive_end_sweep`, `drive_notice`, `waiting_lines`, `board_of`, `board_title`, `request_loop`, `start_up`, `notices_path`, and `drive-end.py` `open_count`, which reads `<project>/QUESTIONS.md`.
- The Layout and the decision rows match `design/M8.md`.
- Risk `high` is right. The hotspots each have a test criterion: the drop, post, record order; the replace-not-append rule; the window timestamps; the entries added during a post; and the retry after a failed post.
- The only stale doc is `docs/guide.md` line 369, plus the `bot/run.py` docstrings, and both are in Scope.
- The existing tests that read `request_loop` or `start_up` keyword arguments are `bot/tests/test_discord.py` `test_heartbeat_first_boot_drives_before_the_request_loop` and the second `start_up` test (`test_a_project_dir_served_by_two_boards_gets_its_first_boards_transport`). Both use `**sweep` kwargs, so they do not break. The acceptance driver passes no digest, so it is unaffected.
- There are no open questions.

## Notes

- The accepted window "the bot stopped between an urgent post and its record write posts that notice again, as the base does" is wrong at the base. After a restart the unrecorded log has an mtime at or before `started`, so it is recorded quietly and not posted again. The window is harmless, but the sentence states a behavior the base does not have. Consider rewording it.
- The same restart rule (a log older than `started` is quiet) decides the restart tests. Criterion 3 passes only through the digest: the record write fails, the restart records the log silently, and the pending entry posts it after the injected clock passes the window. Say that the test advances the clock in the second run.

## Spec gaps

- Acceptance 1 (urgent drop, stop, restart) - the criterion cannot hold as written. The driver exits at the `os.replace` onto the pending file, which is before the drop takes effect. The entry is therefore still pending after the restart, and the log is quiet there (its mtime is at or before `started`), so the urgent path never posts it. The digest flush then posts it once. That contradicts "no later digest posts the log". The test the criterion asks for (fail if the post comes before the drop is saved) still works, but its stated end state is wrong, and an implementer must guess which end state is meant. Fix: state the observable as a rule, "across both runs the log's notice posts exactly once in total, and never in the urgent path and again in a digest". Name the stop point and what the restart shows for it. For a stop at the drop's write, the entry stays pending and the restart's digest flush posts the log once. For a stop after the post and before the record write, the pending file holds no entry and no digest posts the log.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
