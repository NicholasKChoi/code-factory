# ENG-333 spec-gate report

I read at `origin/main` after a fetch. The lint found no errors and two warnings. `sibling-overlap` with ENG-335 on `docs/guide.md` needs no Depends-on, because each ticket edits a different statement in the guide. `review-only` on the doc criterion is fine, because the text is not runnable and review may confirm it.

Report 4 had one gap: the end state of the urgent-drop stop test was wrong. Re-spec 2 closes it. The criterion now gives a rule for each stop point:
- **Stop at the drop write:** the entry stays pending, the urgent path does not post it, and the restart's digest posts it once.
- **Stop after the urgent post and before the record write:** no entry is pending and no digest posts the log.

The base checks from report 4 still hold: the names, the design Layout, Risk `high`, the docs in Scope, and the existing tests that read `request_loop` or `start_up` keyword arguments. Each hotspot has a test criterion that fails when the logic breaks: the drop, post, record order, replace not append, the window timestamps, entries added during a post, and the retry after a failed post. There are no open questions.

## Notes

- The accepted-window sentence "the bot stopped between an urgent post and its record write posts that notice again, as the base does" is not how the base behaves. After a restart the unrecorded log is no newer than `started`, so it is recorded quietly and not re-posted. The window is harmless, but the sentence (and the parenthesis in criterion 1) overstates it. Consider rewording.
- In the criterion 3 test, the restart records the log quietly. The digest then posts it only once the injected clock passes the window in the second run. Say that the second run advances the clock.

## Verdict
verdict: READY
