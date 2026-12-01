# Tech-lead gate: batch ENG-187-ENG-206

## Decision

No blockers and no untested hotspots. Four standalone draft PRs opened against `main` (none stacked; stack check passed: each branch's commits since its merge-base with `origin/main` are its own task's).

### Opened PRs (bottom to top, in batch order)

1. ENG-187 - https://github.com/NicholasKChoi/code-factory/pull/281 - base `main` - new - head 77db2548778f1e71ff31456f9c8cb40c1fa6e44a

## Merge risk
**medium** - changes the settings every `drive-loop.sh` pass session runs with (a new deny on every `Agent` launch); backward-compatible and a revert undoes it.

## Review focus
- [`scripts/agent-foreground-guard.sh:19-31`](https://github.com/NicholasKChoi/code-factory/pull/281/files#diff-f771cbdf8ffd6724a6dfcbb5298d02e9f85c8c9b4a57e81d6c06d4cab5479d1e) - if a launch the model sets to `run_in_background: false` reaches the hook without the key, every agent launch in a pass is denied and the pass makes no progress - check the deny rule is "not exactly `False`" and that a malformed payload falls through to allow - pinned by [`tests/acceptance/test_agent_foreground_guard.py`: test_background_and_unset_flag_are_denied_and_false_is_allowed](https://github.com/NicholasKChoi/code-factory/pull/281/files#diff-38cb3b677befc0f1ad0fadc7fa7f03f3a31accc25b6c49df8bf1c0f1a06c71b4R35-R49)

2. ENG-195 - https://github.com/NicholasKChoi/code-factory/pull/282 - base `main` - new - head 7bbcb651265a0e612dd99bf9f96f9c49ea4e54fe

## Merge risk
**high** - ships a state migration that rewrites each project's `QUESTIONS.md` (a revert does not undo it), and replaces the manager's retro-due rule that gates starting the next milestone.

## Review focus
- [`scripts/retro-gather.sh:839-882`](https://github.com/NicholasKChoi/code-factory/pull/282/files#diff-cedb33d62242ca3e1842397ff94296de4bfeb607ac25d60a825670977984e52f) - a wrong `clear` deletes the retro handoff while the retro is still due, and the drive then starts the next milestone with no retro - check `clear` needs kind `handoff`, a single milestone id in `retro`, at least one transition, and every transition covered, and that the delete runs only then - pinned by [`tests/acceptance/test_retro_gather.py`: test_a_retro_handoff_is_kept_while_due_and_deleted_once_covered](https://github.com/NicholasKChoi/code-factory/pull/282/files#diff-60ef73a13a3d51a2cc92254b93b472678f17d0a5be8f16f1ecd24b7e85315897R890-R907)
- [`scripts/retro-gather.sh:676-732`](https://github.com/NicholasKChoi/code-factory/pull/282/files#diff-cedb33d62242ca3e1842397ff94296de4bfeb607ac25d60a825670977984e52f) - a missed transition (a row reopened and integrated again, or one integrated after `retro.sha`) answers `due: no` and skips a retro - check the per-commit compare against the first parent and the ancestor test against `retro.sha` - pinned by [`tests/acceptance/test_retro_gather.py`: test_every_transition_must_be_covered](https://github.com/NicholasKChoi/code-factory/pull/282/files#diff-60ef73a13a3d51a2cc92254b93b472678f17d0a5be8f16f1ecd24b7e85315897R688-R706)
- [`migrations/016-board-retro.sh:24-61`](https://github.com/NicholasKChoi/code-factory/pull/282/files#diff-4e9bd559ed5d9b6d64d2493d5b36a8897a41a3c1b384636380e7080d7391f93d) - runs once on every user's state dir: an insert outside the preamble's item-shape block would corrupt a board item - check it touches only the preamble block and leaves boards without it byte-identical - pinned by [`tests/acceptance/test_board_retro_migration.py`: test_boards_with_the_field_or_without_the_shape_are_byte_identical](https://github.com/NicholasKChoi/code-factory/pull/282/files#diff-198cab50309cf065e39aab56eec640fa600f73571768f9b9a80d17743eaabd13R65-R76)

3. ENG-202 - https://github.com/NicholasKChoi/code-factory/pull/283 - base `main` - new - head 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba

## Merge risk
**low** - a CI check gains one rule; a revert undoes it, it touches no product surface, and tests pin the new rule.

## Review focus
No hotspots: one added violation line in a CI-only check, pinned by a table test over extensions and a lone 000 file.

4. ENG-206 - https://github.com/NicholasKChoi/code-factory/pull/284 - base `main` - new - head f6b17d4d57d0f94cff3d0df3c48271f8fa599b8f

## Merge risk
**low** - version pins of two CI actions; a revert fully undoes it and the PR's own CI run exercises both jobs.

## Review focus
No hotspots: two pin bumps per job, exercised end to end by this PR's CI run.

## What I reviewed

- ENG-187: `origin/main(587b5b3e)...77db2548`, 1 commit, 6 files, +124/-8 (reviewable +42/-6): new `scripts/agent-foreground-guard.sh`, `scripts/drive-loop.sh` hook registration, manage.md/guide.md prose, tests.
- ENG-195: `5a527997...7bbcb651` (merge-base behind main; `git merge-tree` against `origin/main` is clean), 4 commits, 11 files, +946/-50 (reviewable +513/-50): `scripts/retro-gather.sh` `due`/`trigger`/`handoff`, `migrations/016-board-retro.sh`, `templates/QUESTIONS.md`, `templates/REPO.md` stateVersion 16, manage.md, pipelines, guide, tests. Ran the branch's `trigger` and `due` read-only against the real engine state: `retro: no M4 has graph rows and a criterion not done`; `due` M1/M2 no, M3 yes (M3 closed after retro.sha ea11c29 with no retro, the issue's exact failure), each under 0.2 s.
- ENG-202: `587b5b3e...27c7e938`, 1 commit, 3 files, +14/-2.
- ENG-206: `587b5b3e...f6b17d4d`, 1 commit, 1 file, +4/-4. Verified via `gh api` that `actions/checkout@v7` and `actions/setup-python@v7` declare `using: node24`.
- All four branches: no open PR before this run (`gh pr view` found none); bodies set via `pr.sh body` (all `rewritten`).

## Non-blocking notes

- ENG-195 `migrations/016-board-retro.sh` (and the merged `015-board-followup.sh` it copies) rewrites `QUESTIONS.md` read-modify-replace without `board.py`'s board lock; a bot answer synced in that millisecond window during an upgrade would be overwritten. Same pattern as the already merged 015, one-shot per repo; follow-up: have board migrations take the board lock (backlog candidate).
- ENG-195 `handoff` does not check an item's `answered` field; it relies on the closing board check routing answers before Final summary step 4. An answer the bot writes between those steps on a retro handoff whose retro is already covered would be deleted unrouted (the answer is then moot in nearly every case).
- ENG-195: retro handoffs filed before this change lack the `retro` field, so `handoff` always keeps them and the removed "retro ran" condition no longer clears them; they stay until the owner answers.
- ENG-195: with a merge commit on the state branch whose second parent integrated a row, the merge itself counts as a transition; if `retro.sha` sits on the side branch, `due` says yes (an extra retro, fail-safe).
- ENG-195: M3's missed retro stays missed after merge (`trigger` checks only the active milestone and, when opening, the previous one).
- ENG-187: the deny-unless-false rule depends on Claude Code sending `run_in_background: false` through to the hook payload; listed as a Preview check on #281.
- ENG-206: the ticket's CI-annotation criterion can only be verified on the PR's CI run.

## Verdict
verdict: OPENED
pr: ENG-187 281 77db2548778f1e71ff31456f9c8cb40c1fa6e44a new
pr: ENG-195 282 7bbcb651265a0e612dd99bf9f96f9c49ea4e54fe new
pr: ENG-202 283 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba new
pr: ENG-206 284 f6b17d4d57d0f94cff3d0df3c48271f8fa599b8f new
