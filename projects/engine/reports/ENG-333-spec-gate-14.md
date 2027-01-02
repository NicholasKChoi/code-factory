# ENG-333 spec-gate report

I read at `origin/main` after a fetch. The lint found no errors and the same two warnings as report 6. `sibling-overlap` with ENG-335 on `docs/guide.md` needs no Depends-on, because each ticket edits a different statement. `review-only` on the doc criterion is fine, because the text is not runnable.

Re-spec 3 adds the pass-cap and interrupted urgent-class cases, and they hold up:
- The new criterion is observable: one message posts in the same sweep, and the pending file no longer holds the log. It also names the failing mutation, which is dropping `interrupted` or `cap` from the urgent set.
- The urgent set matches the base. `scripts/drive-end.py` line 245 treats `interrupted` and `ended` with class `stop` or `cap` as urgent, and the base's `bot/run.py` headings map `stop` and `cap` to `stopped`.
- The cases use the injected clock, which never reaches `DIGEST_QUIET` or `DIGEST_HOLD`, so no setup lets the flush post them.
- A held pause entry for the same log makes the cases observable: the drop is visible in the pending file.
- The pinned strings are not guesses. They come from the base's `drive_notice` headings, and the existing test rows at lines 270 and 285 already use the pass-cap and interrupted logs.

All earlier checks still hold: Risk `high`, every hotspot has a failing-test criterion, no open questions, the docs are in Scope, and `On merge` is `none`.

## Notes

- Carried from report 6, and unfixed: the accepted-window sentence "the bot stopped between an urgent post and its record write posts that notice again, as the base does" overstates the base. After a restart the unrecorded log is no newer than `started`, so it is recorded quietly. The window is harmless.

## Verdict
verdict: READY
