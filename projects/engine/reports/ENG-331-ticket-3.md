# ENG-331 ticket report (re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-331-answer-log-record-answer-rate.md`

## Summary

I re-specced "Log every recorded answer and report acceptance rates per item class". It is a `bot` Feature for M8 with high risk. The LOC estimate is now 310, up from 300 to cover the `update` restructure. It depends on ENG-332 and ENG-330. I read the code at `origin/main` 880eafd. Neither dependency has a branch tip.

Spec-gate found three gaps, and each one is now folded in:

- **Order of operations.** Scope now says why the current structure cannot work:
  - `board.locked` is not re-entrant, because each call opens a new fd and `flock`s it.
  - `board.update` writes the board only after `fn` returns.

  So `record_answer` can neither nest `update` in `locked` nor append from inside `fn`. Scope therefore restructures `update` so a step can run after the write, in the same lock hold. Every existing `update` caller keeps its behavior, and the tests that call `board.update(... set_answer ...)` directly keep their assertions. Two criteria are new:
  - If the board write raises, no log line is written and the error propagates.
  - Concurrent writers in separate processes leave exactly one complete JSON line each. A test must also fail if the line is appended after the lock is released. I replaced the old concurrency sentence in the Sync/CLI criterion, which named no test, with this criterion.
- **Rounding.**
  - The `rate` column is now floored.
  - `propose` now compares exactly: `matched*100 >= 90*answered`.

  The rule comes from the design's owner-approved "90% or more", so a rate just under 90% is not proposed. Flooring keeps the shown rate consistent with that comparison. The `rate` and `propose` criteria each gained the boundary case where rounding would say 90.
- **`answers.commit` (`[mechanical]`).** A new criterion says the log is committed with QUESTIONS.md when it exists, and the commit works as today when it is absent. The pattern search also found that the `scripts/answers.py` header sentence listing the files it commits becomes untrue, so I added it to the Scope docs list.

I also handled spec-gate's note that a `recommended` letter which is not an option's letter had no case: criterion 1 now has that case, with `recommended` and `matched` null. Scope now says `sync.options`, alongside `answers.label`, keeps its results.

## Searches (items 2, 11, 17)

- **Tests.** About 20 tests in `bot/tests` (`test_board.py`, `test_sync.py`, `test_discord.py`, `test_lock_tmpdir.py`) call `board.update` with `set_answer` directly. Scope keeps their behavior. The `test_answers.py` commit cases use `set_answer`, so no log file exists and their `status --porcelain == ""` assertions stand. The retro-gather pins were already covered.
- **Docs and comments.** The search added the `scripts/answers.py` header sentence. Nothing in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/` or `README.md` describes which files `answers.py` commits.
- **Rule exceptions.** There are none.

## Lint

- Errors: none.
- Sibling-overlap warnings: none.
- One warning stands: `review-only` on the `agents/retro.md` Metrics criterion. That text is a prompt no test can run, and the opt-in decision it describes already sits in `answer-log.py propose`, which has tests.

## Other notes

- The spec-gate self-check items do not apply: this is a high-risk ticket, so spec-gate runs them.
- Diagram: the cross-component flowchart is unchanged.
- Open questions: none.
- Overlap: ENG-334, ENG-335 and ENG-336 depend on this ticket. I found no code they delete or replace.
- No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-331-answer-log-record-answer-rate.md
risk: high
questions: 0
