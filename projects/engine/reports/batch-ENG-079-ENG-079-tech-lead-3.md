# Tech-lead gate: batch ENG-079-ENG-079

## Decision

PASS: no blockers, no untested hotspots. Opened 1 draft PR.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/126 - base `main` - new - head `812f70954656fc8dd82b454d64ecf502d29f06fe`

### Merge risk
**medium** - changes when the `question-bot.sh start` CLI restarts the running bot (a public script surface); backward-compatible and a revert undoes it

### Review focus
- [`scripts/question-bot.sh:82-86`](https://github.com/NicholasKChoi/code-factory/pull/126/files#diff-0bd4c7a7951b681d8af0456e062c364fc53d275a12567191dff6a04f36039c16R82-R86) - if the signature hashes the wrong input (all of `HEAD`, or a value that varies between calls), every manager pass restarts the bot, or a `bot/` change never does - check the hash reads only `HEAD:bot` and that the `|| true` fallback yields an empty string, not `HEAD:bot` - pinned by [`tests/acceptance/test_question_bot_stale.py`: test_restarts_after_bot_change, test_change_outside_bot_keeps_running](https://github.com/NicholasKChoi/code-factory/pull/126/files#diff-4cd3421b35d42b545d6c0172689b844454d50ece1fc1200297e01ec5447f2bc5R62-R77)

## Reviewed

- Range `e2dc6b1...812f709` (3 commits: ef8fb40, 4b7630e, 812f709), base `origin/main`.
- Files: scripts/question-bot.sh (+5/-2), commands/manage.md (+2/-1), docs/guide.md (+2/-2), CHANGELOG.md (+3), tests/acceptance/test_question_bot_stale.py (+89, new).
- Reviewable LoC: +12/-5 (test excluded).
- Invariants checked: No owner answer is lost (restarts reuse the existing stop/start and systemd restart paths; sync code untouched), Merging stays gated (no gh PR step), Rules agree across agents (manage.md and guide.md both updated; no other prompt states the restart rule), State upgrades (no REPO.md field or state format change; bot.signature is an internal hash recomputed each start).
- Hotspot pin: test_restarts_after_bot_change fails at base (prints "running"); test_change_outside_bot_keeps_running fails if the whole HEAD is hashed; test_unchanged_head_keeps_running fails if sig varies. Test env isolates XDG_STATE_HOME (fixture) and XDG_CONFIG_HOME, so it never touches a real bot or unit file.
- Issue line: only ENG-079 names `GitHub issue #125`, so the PR carries `Fixes #125`.

## Non-blocking notes

- The signature format changed, so the first `start` after merge restarts a running bot once. In a sandboxed manager session with the systemd service installed, that first mismatch exits 1 with the "run systemctl --user restart" message (existing behavior for any signature mismatch); the manager logs it as an `issue:` once.
- `run_foreground` (systemd) and `start` (manager session) must compute the same `HEAD:bot` hash. If `git` were missing from the unit's PATH or failed under one context only, the signatures would never match and every manager pass would restart the service. Unlikely (the unit keeps the installing shell's PATH), and not covered by a test (the systemd path is a Preview check).
- `HEAD:bot` resolves against the enclosing repo's top level, so a versioned install nested inside some other git repo gets an empty hash (or that repo's `bot/`), which falls back to the path rule. Harmless.
