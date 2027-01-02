# ENG-331 spec-gate report (4)

Checked against `origin/main` (fetched). ENG-332 and ENG-330 have no branch tip yet, so I read the code at the base. `ticket-lint.py` only ran with the sandbox off, because the sandbox placeholder for `.claude/settings.json` made bwrap fail. It reported no errors. Its one warning (criterion 67, the `agents/retro.md` Metrics criterion) is on a prompt, so review may confirm it.

The three gaps from spec-gate-2 are closed by Re-spec 1:
- A board-write-failure criterion and a concurrent-writer criterion (lock held during the append) are in place. The write-then-append order is now tested.
- Scope states floor display and the exact `matched*100 >= 90*answered` comparison for `propose`. Criteria cover the rounds-to-90 case in both `rate` and `propose`.
- A criterion covers `answers.commit` with and without the log.
- A criterion covers a recommendation whose first letter is not an option's letter.

Checks against the code:
- `update` in `bot/board.py` writes the board only after `fn` returns. `locked` opens a new fd and `flock`s it on each call. The ticket's description of why `update` must be restructured is correct.
- `set_answer` returns `unchanged` or `gone` without changing the board. No line is needed for either.
- `answers.commit` builds its path list from BACKLOG.md, MILESTONES.md and QUESTIONS.md, and filters on `os.path.exists`. Adding the log is the same shape.
- `sync.options` and `answers.label` exist as named. Moving the pick parsing into `board.py` avoids a circular import, since `answers.py` and `sync.py` both import `board`.
- The design C3, C4 and Behavior rows match the ticket's contracts. The design's "rate >= 90" is stated exactly in Scope.
- Hotspots (write-then-append order, append under the lock, floor and threshold arithmetic, last-per-id, commit of the log) each have a failing test named. The opt-in decision is in `propose`, a tested script, not in prose.

## Notes

- `propose` lists classes whatever their opt-in state. The "not opted in" filter is retro prose that reads REPO.md. That is a soft spot, but the threshold logic, which the hotspot rule cares about, is in tested code. It is not a gap.
- ENG-335 and ENG-336 depend on this ticket's `record_answer` signature. `record_answer(path, qid, text, source, thread=None, now=None)` adds `now`, which design C4 does not list. This is harmless, since it is an optional trailing parameter.

## Verdict
verdict: READY
