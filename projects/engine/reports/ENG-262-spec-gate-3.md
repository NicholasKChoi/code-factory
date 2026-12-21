# ENG-262 spec gate 3

Read at origin/main. ticket-lint: no errors. Warnings judged:
- sibling-overlap with ENG-263 (README.md, commands/manage.md, test_load_budget.py): ENG-263 names those only under Out of scope or as read-only references (its edits are docs/guide.md), so they can run in parallel.
- review-only on criteria 1 and 2: both are on prompt prose no test can run, so reviewer confirmation is allowed.

## Notes
- My search found the same stale sites the ticket lists. common.md:287 and :296, and manage.md:202 and :744 (manage.md is 51522 bytes at base). The `scripts/verdict.py` header says "a gate agent's report". `commands/upgrade.md:70` says "every gate agent's verdict check" in an old migration note. It is not a count or a list, so leaving it is fine.
- The common.md Reports bullet (continue only when this session launched the agent) is checked by scripts. `scripts/babysit.py` retries once, then writes a needs-you line. `scripts/rebases.py` and `prs.md` send one `continue rebase`. Scope item 1 tells the implementer to read these and word the bullet to match, so no guess is needed.
- Pointing manage.md at verdict.py WORDS only shrinks the file, so the byte rule and the load-budget test hold.

All 17 items pass for a standard-risk prose Chore.

## Verdict
verdict: READY
