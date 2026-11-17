# ENG-079 spec gate 7

**Verdict: READY**

Both gate 5 gaps are closed. Criterion 4 now states the observable outcome (`start` exits 0 and prints "started" in a root with no git ancestor). The no-fetch criterion is dropped, and Scope and Out of scope still say it.

## Checked

- Grounded scope: at origin/main, `boards_list` builds `sig` at line 83 from `$root` and `${list[@]}`. The comment above it says "board set or the plugin version (its path)". `start` compares the sigfile before the systemd branch. `docs/guide.md:311` says "restarts the service when the board set changes". `commands/manage.md:433` says "leaves it running when it already serves this board". The debugger test text exists in `reports/ENG-079-debugger-1.md`.
- Criteria are observable: "started" and "running" are the real stdout prefixes of `start`. The four cases (changed `bot/`, no change, change outside `bot/`, non-git root) each have a discriminating setup. The base fails the first case. The `|| true` form keeps `start` alive under `set -euo pipefail`, which is what the non-git case exercises.
- Existing tests: no acceptance test depends on `sig`; `test_allow_coverage.py` only parses call strings.
- Unverified assumptions list the `rev-parse -q --verify` behavior and the systemd restart path, which the test cannot reach.
- Risk `standard` is correct: `question-bot.sh` is not in `criticalPaths`. Size is about 5 lines of logic. There is no dependency and no overlap with another open ticket.
- Invariants, docs, changelog, `On merge: none`, and the diagram waiver are fine. There are no open questions.
- Migration: the sigfile format is unchanged. The first `start` after upgrade restarts once because `sig` changes. That is harmless and no migration is needed.

## Notes

- Uncommitted `bot/` edits and changes to `question-bot.sh` itself do not restart the bot, by design (Out of scope).
- A git "dubious ownership" error in a plugin checkout owned by another user falls back to the path-based rule through `|| true`, so it does not abort `start`.
