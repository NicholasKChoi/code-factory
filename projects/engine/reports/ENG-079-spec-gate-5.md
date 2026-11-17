# ENG-079 spec gate 5

**Verdict: NEEDS_SPEC**

Both gaps from gate 3 are closed. The `--verify ... 2>/dev/null || true` form is right, and Scope now puts all four `start` cases in the test file. Two gaps remain, both about how the criteria are verified.

## Gaps

1. Acceptance criterion 5 ("`question-bot.sh` does not fetch or pull") - nothing observable confirms it. It already holds at the base, and no named test or check covers it. Left as written, it is either a search over code (which the gate rules out) or a reviewer reading the script. An implementer cannot tell how it will be checked. Fix: either drop it, since Scope and Out of scope already say it, or make it a case in `test_question_bot_stale.py`. For the case, give the temp checkout a local bare `origin` that is ahead by one commit, run `start` twice, and assert the checkout's `HEAD` and the `bot/` file are unchanged.
2. Acceptance criterion 4 ("the signature falls back to the path and boards, with no git output in it") - the signature is a sha1 prefix, so "no git output in it" cannot be observed. The only observable behavior is that `start` exits 0 and prints "started" in a root with no git ancestor. Fix: state it so. Optionally compare `bot.signature` with the first 16 hex characters of the sha1 of `root` plus the board paths, one per line. That pins the path-based rule from the ticket. Alternatively, assert the signature is the same before and after a change to `bot/` in that root.

## Checked, no gap

- Grounded scope: `boards_list`, `sig`, `start`, the comment above `sig`, `docs/guide.md:311` and `commands/manage.md:433` exist at `origin/main` and carry the quoted wording.
- The hash command: `rev-parse -q --verify HEAD:bot` prints nothing with exit 1 when the path is missing (confirmed in gate 3). With `|| true` it is safe under `set -euo pipefail`.
- Existing tests: no existing acceptance test other than `test_allow_coverage.py` mentions question-bot, and that one only parses call strings. `run_foreground` and `start` both use `boards_list`, so the service path stays consistent.
- The debugger test text in `reports/ENG-079-debugger-1.md` is complete. Its `tearDown` stops the bot.
- Risk `standard` is correct: `question-bot.sh` is not in `criticalPaths`, and `bot/` is not edited. `On merge: none` is valid. Size is about 5 lines of logic plus tests. There is no dependency and no throwaway overlap. The ticket says the optional ENG-078 follow-up is not part of it.
- Docs and the changelog are in Scope, there are no open questions, and no diagram is needed.
- Unverified assumptions list the systemd restart path, which the test cannot reach.

## Notes

- Uncommitted `bot/` edits are not seen, by design (Out of scope).
