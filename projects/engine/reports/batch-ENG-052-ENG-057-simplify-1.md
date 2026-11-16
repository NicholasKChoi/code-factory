# Simplify, batch ENG-052..ENG-057 (pass 1)

Loaded common.md, styleSources (CLAUDE.md, common.md, commands/upgrade.md), and LESSONS.md (its one entry is Paths scripts/** and migrations/**, so it does not apply to these diffs). All three diffs touch only markdown (manage.md, retro.md, CHANGELOG). The only trim was rewrapping lines the edits pushed far past the files' ~100-column wrap. No wording or behavior changed. Unit tests (`python3 -m unittest discover -s bot/tests`): 71 tests OK (18 skipped, no discord.py). Nothing pushed. ENG-057 skipped (low risk).

| Ticket | Branch | New tip | Change |
|--------|--------|---------|--------|
| ENG-052 | eng-052-state-commit-after-final-summary-writes | 99b5ce97978be5ec1735a203fd17642ff0e6a3c7 | rewrapped 5 long lines in manage.md |
| ENG-053 | eng-053-auto-merge-not-qualified-ready-pr-wording | 682274634eceb47fcea01deabbf324b46af2c444 | rewrapped 1 long line in manage.md |
| ENG-055 | eng-055-open-pr-pass-skip-checks-without-max-merge-risk | 99096b4e1e685fdb2d57a46a55484ea4b4358f53 | rewrapped 2 lines in manage.md, 1 in pipelines/retro.md |

No branch was left unchanged. Each trim is one commit on top of the task's tip.
