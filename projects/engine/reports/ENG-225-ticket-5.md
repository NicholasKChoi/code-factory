# ENG-225 ticket author (5): re-spec 1

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-225-drive-end-classify.md`

## Summary

I re-specced "Mark the board in drive logs and classify a log's end with `drive-end.py`" (scripts, about 230 LOC, standard risk, no dependencies). The review-4 spec gap is folded in. The `pause` rule, which applies only with `end: running`, is now checked before `nochange`. I checked `drive-loop.sh` at `origin/main`: a usage-limited pass writes its own `pass N: <result> changed=<moved>` line, then any `cap:`/`issue:` lines, then `pass N hit the usage limit; paused until HH:MM`, and then sleeps. With `nochange` first, a real pause could never classify as `pause` or notify. Moving the rule changes no `ended` or `interrupted` log.

The `stop`, `yield`, `cap`, `wait`, and `drained` lines all end the loop (`break`), so they never come before a live pause, and the rest of the order needs no change. ENG-226's assumption still holds: pass lines after a pause keep the class `pause` while the loop runs. The new order makes it hold for `changed=no` passes too.

Changed criteria (tagged `(respec 1)`):
- The class-fixture criterion now needs the `pause` fixture in the loop's real shape: the limited pass's `changed=no` line directly before the pause line.
- New: a running log in that shape gives `pause`, `notify: yes`, with the pause line as `reason`. A test of the old order fails. The same lines followed by `ended` give `nochange`.
- The last-line-decides criterion now covers pass lines after a pause with either `changed` value.
- The `new` criterion now covers review-4 Blocking finding 1: an unreadable board argument exits 1 even when the log has no mark or has `board: none`. It also covers the spec-gate-2 note: a mark path that is missing or a directory gives `-`, exit 0. That matches what the branch does today.

Spec-gate-2 was READY with no `## Spec gaps`. Its only open note, the mark path that exists but cannot be read, is folded in as above.

Review-4 Blocking finding 2 (the mutation record) is implementer work, not a spec gap. It is not folded in. The Re-spec section says the record is redone at the new tip.

Branch work that still stands at `3c11ae1`: the mark line, the docs, the `end` rules, the counts, `notify`, and the CLI/API. Two functions change: `classify` (the order) and `new_items` (read the board argument before the mark check). The pause fixtures and their tests change with them.

## Design edit

`design/M5.md` Contracts, `class` paragraph: the `pause` rule now comes before `nochange`, with a short parenthetical giving the reason. It was a one-sentence contract fix, so the edit is done. Nothing else in the design states the order. The Behavior rules row "re-exec ... ends `nochange` or `drained`" is about ended logs and is unaffected.

## Searches

- `nochange` across `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `scripts/`, `tests/`, and `bot/` at `origin/main` finds nothing.
- The branch's docs and commands do not state the class order. The `drive-end.py` header on the branch lists the classes but not their order.
- ENG-227 treats `pause`/`running` as not stopped, so it is unaffected.
- ENG-226 respec 2 already assumes `pause` persists through later pass lines, so it is consistent.

## Diagrams

None. This is a single-component change outside the core control loop (the ticket's sentence is unchanged).

## Open questions

none

## Overlap

None new.

## Lint

`ticket-lint.py --spec` gives 0 errors.

- The `sibling-overlap` warnings (ENG-223, 224, 228, 231 on `bot/board.py`, `docs/guide.md`, `commands/manage.md`) stand, for the reason spec-gate-2 gave. This ticket only imports `parse`/`is_open` from `bot/board.py`, and it edits only the drive-log sentence in the guide and in manage.md, which no sibling touches.
- The `review-only` warning on the docs criterion stands: it is about doc prose.

Risk is `standard`, so spec-gate runs the item self-check.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-225-drive-end-classify.md
risk: standard
questions: 0
