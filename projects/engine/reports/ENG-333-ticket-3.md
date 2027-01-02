# ENG-333 ticket report (re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-333-drive-notices-digest.md`

Read at `origin/main` (fetched): `bot/run.py`, `scripts/drive-end.py`, `tests/acceptance/test_drive_end_sweep.py`,
`bot/tests/test_discord.py`, `bot/discord_transport.py`, `docs/guide.md`, `design/M8.md`.

## Summary

"Batch quiet drive-end notices into one digest message" (bot, `bot/run.py`, about 340 LOC with about 250
of business logic, Depends on none, Risk high) covers M8.5. This re-spec folds in the three spec-gate-2
gaps and both of its notes:

- **Urgent order (gap 1).** Scope now fixes the urgent path as (1) drop the held entry and save the
  pending file, (2) post, (3) set the record. A failed post leaves the record unchanged, so the next sweep
  posts. Criterion 1 is a stop-and-restart test at the pending file's write for the drop. It fails if the
  post comes first: stopping at the drop's write would then follow a post with no record write, so the
  notice posts twice. Criterion 2 covers a failed urgent post.
- **Board of an unserved project (gap 2).** The design layout stays as it is, with no `board` key. A served
  entry uses `board_of`; any other entry reads `<project>/QUESTIONS.md`, which is what `drive-end.py`
  `open_count` already derives. When that file is absent or unreadable, the drive line posts under the
  folder name and the entry adds no waiting lines. Criterion 14 tests both cases.
- **No digest (gap 3).** With `digest=None`, `drive_end_sweep` keeps the base behavior, `flush_digest` is
  skipped, and a loop with no record runs neither. The existing-tests rule now says a pre-existing test
  that passes no digest keeps its assertions. That covers every base case in `test_drive_end_sweep.py`,
  whose driver passes a record and no digest. The `start_up` test in `test_discord.py` does not pin the
  full set of keyword arguments, so it only gains a digest assertion.
- **Notes 1 and 2.** A "crash" is now the driver exiting with `os._exit` at a chosen `os.replace`, the way
  the existing `die_on_record_replace` does, and a restart is a second driver run. Criterion 3 stops the
  bot at the record write on the held path. The windows the ticket accepts and does not close are listed
  in Scope:
  - a stop between an urgent post and its record write (the base has the same window);
  - a stop between a digest post and its save;
  - a failed drop save followed by a stop.
- **Also found.** The `bot/run.py` module docstring says each drive posts one message and names only the
  notice record's file, so it goes stale too. It is now in Docs Scope and in the docs criterion.

Criteria changed are tagged `(respec 1)`: 1, 2 (new), 3, 12, 14, 16, 17.

## Diagrams

One Mermaid flowchart (core control loop, read/act/record). It now shows the urgent path as drop, post,
record, and the failed-post branch.

## Open questions

none

## Overlap

- ENG-335 also names `docs/guide.md`. `ticket-lint --graph` warns `sibling-overlap`. The warning stands
  because `docs/guide.md` is a REPO.md `hubFiles` entry: its conflicts are mechanical, so no Depends-on is
  added. This matches spec-gate-2.
- ENG-336 depends on ENG-333. This re-spec does not change any name ENG-336 could use (`DriveDigest`,
  `flush_digest`, `drive_end_sweep`, `request_loop`).

## Lint

`code-repo.py` printed `/home/choin/git/code-factory`. After fixes, `ticket-lint.py --graph ... --spec`
prints no errors and two warnings:

- `sibling-overlap`: stands, for the hubFiles reason above.
- `review-only` on the docs criterion: stands, because it covers guide and docstring text that no test can
  run.

Three path errors came from state file names written as repo paths, and one invariants error came from a
`scripts/drive-end.py` path token. I fixed all four by rewording. The ticket changes nothing in
`scripts/`, so "Merging stays gated" does not apply.

The searches behind spec-gate items 2, 11 and 17 were:

- the tests for `request_loop`, `NoticeRecord`, `drive_notice` and `drive_end_sweep`;
- `docs/`, `README.md`, `agents/`, `commands/`, `references/`, `pipelines/`, `bot/` and `scripts/` for
  drive-notice wording.

They found `docs/guide.md`, the `run.py` module docstring, the `drive_end_sweep` and `request_loop`
docstrings, and the two test files, and all are in Scope. No rule needs an exception. This is a high-risk
ticket, so the 1-15/17 self-check is left to spec-gate.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-333-drive-notices-digest.md
risk: high
questions: 0
