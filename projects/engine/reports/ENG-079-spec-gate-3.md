# ENG-079 spec gate 3

**Verdict: NEEDS_SPEC**

## Gaps

1. Scope / Unverified assumptions - The ticket says `git -C "$root" rev-parse -q HEAD:bot` "prints nothing with a non-zero exit" when `HEAD` has no `bot` path or the dir is not a checkout. I ran it, and that is false. Without `--verify`, `-q` does not suppress output. A missing path prints the literal `HEAD:bot` on stdout and exits 128, in both a repo without `bot/` and a non-repo dir. With `--verify`, it prints nothing and exits 1. An implementer following the ticket would get a non-empty fallback contribution, which breaks the stated "empty, path-based rule" behavior. Under `set -euo pipefail` (line 14 of `scripts/question-bot.sh`), the exit status also matters. Fix: say `git -C "$root" rev-parse -q --verify HEAD:bot 2>/dev/null || true` and correct the assumption text. State the rule as "the contribution is empty, and the failure does not abort `start` under `set -e`/`pipefail`".
2. Scope vs. acceptance criteria - Criteria 2-4 each need a test case: no change, a change outside `bot/`, and a non-git root. Scope only names the single test from the debugger report (the `bot/` change case). Fix: Scope should say `test_question_bot_stale.py` also holds those three cases. The non-git case must use a root with no git ancestor, so a temp dir that cannot be found inside another repo. Otherwise `git -C` finds the parent repo and the fallback is not exercised.

## Checked, no gap

- Grounded scope: `boards_list`, `sig`, `start` (line 111), the comment at line 82, and `tests/acceptance/` exist. `docs/guide.md:311` and `commands/manage.md:433` carry the quoted wording.
- Risk `standard`: `question-bot.sh` is not in `criticalPaths` (only `lock.sh`, `migrate-state.sh`, `bot/sync.py`). The ticket does not edit `bot/`.
- Existing tests: no test other than `test_allow_coverage.py` mentions question-bot. It only parses call strings, so it is unaffected.
- No open questions, no dependency, and no throwaway overlap. ENG-078 touches `pull-main.sh` and reconcile text, not `question-bot.sh`.
- On merge `none` is valid. Diagrams are not required.
- Docs and the changelog are in Scope.

## Notes

- The test text lives in `reports/ENG-079-debugger-1.md`. The ticket points there, so the implementer can read it.
- The systemd restart path is already listed as an unverified assumption. That is fine.
