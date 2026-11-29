# ENG-183 implementer-5 (rework 1)

- Ticket ENG-183, branch eng-183-allow-rules-single-source, tip d3296c27a8814ce5f51ebaacf15796142add25e1
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-183-allow-rules-single-source
- Own-commit check skipped: the checkout had no origin/<branch> ref before the call.

## Files touched
- commands/upgrade.md: after the `retro-gather.sh` line, a blank line and "From the `lock.sh status` output, which prints one JSON line per live lock:", then the lock bullet unchanged.

## Checklist
- [x] commands/upgrade.md:71 - done.

## Tests, mutation, build
Text-only change. No code, tests, codegen, build, or lint were run, and no mutation checks apply. The diff is 2 insertions in one file.

## Doc claims
- commands/upgrade.md: "From the `lock.sh status` output, which prints one JSON line per live lock:". I did not reread scripts/lock.sh to check that `status` prints one JSON line per live lock. The wording is the review's own.

## Out-of-scope findings
none

## Verdict
verdict: needs_review
tip: d3296c27a8814ce5f51ebaacf15796142add25e1
