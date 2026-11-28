# ENG-171 implementer-9 (Rework 1, text only)

Branch eng-171-merge-pass-retries-open-prs, tip 31cdda28bbb35daa1416fc55ce329226a808a1f6, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-171-merge-pass-retries-open-prs.

Files touched:
- commands/manage.md: Lean Picks text replaced as given (lean prints `pick: merge` in place of `run` or `drained` while a candidate fires); `next` step 2 "Otherwise: run" bullet replaced as given.
- scripts/next.sh: header lean paragraph replaced as given.
- The three Required-fixes boxes in the ticket are ticked.

Tests: `python3 -m unittest discover -s tests/acceptance -p test_next.py` passed, 50 tests. `bash -n` and `shellcheck -S warning` on scripts/next.sh are clean. This pass changed only comments and prose, so I ran no mutation checks, full unit suite, build, or lint.

Doc claims: the three replacement texts are the ticket's own wording. The behavior they describe is the one scripts/next.sh already implements: the merge pick, with `then:` carrying `run` or `drained`.

Unverified assumptions added: none. Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: 31cdda28bbb35daa1416fc55ce329226a808a1f6
