# ENG-331 spec-gate report

Checked against `origin/main` (fetched). ENG-332 and ENG-330 are draft with no branch tip, so I read them from the base. `code-repo.py` and `ticket-lint.py` only ran with the sandbox off, because the sandbox placeholder for `.claude/settings.json` made bwrap fail. Lint reported no errors. Its one warning (criterion 64, review-only) is on `agents/retro.md`, a prompt, so that criterion may stay reviewer-confirmed. The ticket moves the opt-in decision into `answer-log.py propose`, which is the fix item 16 asks for.

## Notes

- `sync.options` lives in `bot/sync.py`, and `sync` imports `board`. The pick and recommendation parsing has to move into `board.py`. `sync.options` and `answers.label` must keep working for every input they handle today, which the ticket already says for `label`.
- `record_answer` cannot call `update` inside `locked`. `locked` takes a new `flock` on a new fd, so nesting in one process deadlocks. `update` writes the board after `fn` returns, so the append cannot live in `fn`. The implementer has to restructure `update`, for example into a shared locked-write helper that also runs the append after the write.
- I checked the existing tests. The `set_answer` callers in `bot/tests` and `tests/acceptance` call it directly, and the ticket keeps that. I found no test that lists the board directory after `Sync.handle`. `tests/acceptance/models/retro-gather.json`, `test_retro_gather.py` and `test_retro_gather_model.py` do enumerate sources, and the ticket covers them.
- The design's `recommended` rule (the recommendation's first letter is an option's letter, else `null`) has no test row for a recommendation whose letter is not an option.

## Spec gaps

- Acceptance criteria / Scope `record_answer` - "appended only after the board write succeeded" is the order of operations a revert cannot undo, because a line for an answer the board never got is a false log. No criterion tests it, and criterion 5's concurrency claim names no test. An implementer could write the line from inside `fn` and pass every listed test. Proposed fix: add a criterion that a board write failure (`os.replace` or the write raises) leaves no log line and the error propagates as `update` does today. Also add one that names a test for concurrent writers: N concurrent `record_answer` calls on separate threads or processes leave exactly N lines, each a complete JSON object. Lock hold during the append then fails a test, not just review.
- `answer-log.py rate` / `propose` - "rate is matched/answered as a whole percentage" does not say whether it is rounded or floored. `propose`'s threshold "at least 90" depends on it: 35 of 39 is 89.7%, so rounding proposes opt-in and flooring does not. The implementer guesses on the one decision that drives auto-accept. Proposed fix: Scope fixes the rule. For example, the displayed rate is floored, and `propose` compares exactly (`matched*100 >= 90*answered`). Criterion 62 then adds a case at that boundary.
- Scope `scripts/answers.py` `commit` - adding `answer-log.jsonl` (when it exists) to the committed paths has no criterion, and a test could fail if it is dropped. Proposed fix: add a criterion that `answers.commit` includes `answer-log.jsonl` in the commit when the file exists, and commits without error when it is absent. It would be tested in a scratch repo like the existing `answers.py` cases. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=1
