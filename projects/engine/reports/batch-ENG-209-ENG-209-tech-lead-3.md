# Tech-lead gate: batch ENG-209-ENG-209

## Decision

No blockers and no untested hotspots, so I opened the draft PR.

- ENG-209: https://github.com/NicholasKChoi/code-factory/pull/288, base `main`, `new`, head pushed `aa6786b8797e7f198704a1d59cf09541eac4ac70` (draft; title set by pr.sh: "fix: Keep an answered retro handoff instead of deleting it unrouted").

### Merge risk
**medium** - adds a flag and a new exit code to the `board.py` CLI, a public surface; backward-compatible (plain `delete` unchanged) and a revert undoes it.

### Review focus
- [`bot/board.py:284-290`](https://github.com/NicholasKChoi/code-factory/pull/288/files#diff-d7d2ef93a6420aec1e55223655a747773deee4942c558fb227c43d8417603730R284-R290) - if the answered check ran outside the locked `update` (or on a board read earlier), an answer the bot writes while the delete waits on the lock would be deleted unrouted - check the check runs on the board parsed inside `update`, and that the raised `Answered` aborts before any write - pinned by [`bot/tests/test_board.py`: test_delete_unanswered_sees_an_answer_written_while_it_waits_on_the_lock](https://github.com/NicholasKChoi/code-factory/pull/288/files#diff-2bb0964f0be91c232cc5a8a3bbf5f7f261f7115f15fc00fb25c690cd8a3aa508R344-R360)
- [`scripts/retro-gather.sh:887-897`](https://github.com/NicholasKChoi/code-factory/pull/288/files#diff-cedb33d62242ca3e1842397ff94296de4bfeb607ac25d60a825670977984e52fR887-R897) - a missing `--unanswered`, or exit 3 treated as a failure, would delete a late-answered handoff or stop the pass with exit 1 - check the flag is passed and exit 3 maps to `keep` before the generic failure branch - pinned by [`tests/acceptance/test_retro_gather.py`: test_an_answer_landing_after_the_read_keeps_the_item](https://github.com/NicholasKChoi/code-factory/pull/288/files#diff-60ef73a13a3d51a2cc92254b93b472678f17d0a5be8f16f1ecd24b7e85315897R963-R972)

## What I reviewed

- Range: `02c74de8..aa6786b8` (merge-base with origin/main to the tip): 3 commits.
- Files: `bot/board.py` (+18/-4), `scripts/retro-gather.sh` (+29/-14), `commands/manage.md` (+3/-3), `docs/guide.md` (+1/-1), `bot/tests/test_board.py` (+61), `tests/acceptance/test_retro_gather.py` (+52). Reviewable change without tests: +51/-22.
- Checks:
  - Invariants: this strengthens "No owner answer is lost".
  - "Rules agree across agents": manage.md and guide.md now agree with the script header. The other `$B delete` (manage.md:731) is the routed-answer delete, which the ticket says stays unguarded.
  - "Merging stays gated" and "Plugin paths stay portable" are untouched.
  - Exit 3 was unused by `board.py` before this change.
  - `Answered` is raised inside the `fn` given to `update`, so the board is never written on a refusal.
  - The only caller of `board.delete` is the `board.py` CLI.
  - No REPO.md or state-format change, so no migration is needed.
- The stack check passes: ENG-209 is standalone on `main`, and the diff holds only its own commits.
- Issue line omitted: the ticket Source names no `GitHub issue #<n>`. No Preview checks: the ticket says `Unverified assumptions: none`.

## Non-blocking notes

- `waits_on_flock` in `bot/tests/test_board.py` reads `/proc/locks`, which only exists on Linux. That matches the CI runner and the sandbox.

## Verdict
verdict: OPENED
pr: ENG-209 288 aa6786b8797e7f198704a1d59cf09541eac4ac70 new
