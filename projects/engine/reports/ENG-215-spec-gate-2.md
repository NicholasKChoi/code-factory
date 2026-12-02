# ENG-215 spec-gate (2)

Read at origin/main, plus the ENG-210 task checkout tip 241dbd6 (not integrated). ticket-lint exited 0 with no errors or warnings. I did not need a scratch checkout.

## Checks

- Grounded scope: `docs/guide.md` `### Layers` exists at origin/main (line 177) with the state-branch paragraph and the task/scratch-checkout paragraph. At the ENG-210 tip, `scripts/init-state.sh` line 47 writes `worktrees/`, `scratch/`, `scratch-*/` to `.gitignore`. `migrations/017-state-scratch-ignore.sh` adds `scratch/` and `scratch-*/` to an existing state dir. Both match the ticket's claims. The patterns have no leading slash, so "at any depth" is true.
- Criteria: this is a doc-only ticket, so reviewer-confirmed criteria are acceptable. No test depends on doc wording, and the ticket forbids such tests.
- Docs: `git grep -i gitignore` at the ENG-210 tip finds only `docs/guide.md:193`, `templates/REPO.md:11`, and the new `references/common.md` bullet (ENG-210's own work). No other stale doc found.
- Risk, invariants, On merge, Unverified assumptions, diagrams, open questions, size: consistent. The doc is not made untrue by the change, and no rule exceptions are added.

## Notes

- Scope's third claim says "an agent with no scratchpad uses a temp directory". The ENG-210 `common.md` bullet is narrower. With no scratchpad, an agent uses a dir in its checkout, or a dir under `$TMPDIR` (`/tmp` when unset) only when it has no checkout. The implementer should follow the common.md bullet, not the ticket's shorthand.
- The dependency on ENG-211 (bot mismatch message) has no content link to this doc. It is harmless, but it only delays the ticket.
- ENG-210 is still in review (needs_review). If its scratch wording changes, re-read the bullet before writing the doc sentence.

## Verdict
verdict: READY
