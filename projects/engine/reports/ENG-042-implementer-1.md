# ENG-042 implementer report 1

- Branch eng-042-changelog-merge-duplicate-bullets, tip 9e5f0044e264eba4019df16dcf0dc15ad480c875, base origin/main (4e8a59d).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-042-changelog-merge-duplicate-bullets

## Files touched
- CHANGELOG.md: under `## Unreleased` only. Removed the first backlog-intake bullet and the first `.gitattributes` bullet (the "Unreleased section" one was kept: identical meaning to the removed one). Kept the later intake bullet and added "in a pass that holds the manager lock" from the removed one. Net 2 insertions, 7 deletions.

## Doc claims (verified against commands/manage.md "Intake")
- "Backlog intake now runs once in every pass that holds the manager lock: every `run`, `discover`, and `next`-picked pass, and a named `milestone <id>` that starts a milestone": manage.md Intake ("in a pass that holds the manager lock, intake runs exactly once"; milestone named: stage 0 when it starts a milestone).
- Placement parentheses, `triage: found <n> untagged, ...` line with run-log qualifier, and per-item `triage:` lines: manage.md Intake placements and the triage-line paragraph. Wording otherwise unchanged from the kept bullet.

## Tests
- `python3 -m unittest discover -s tests/acceptance`: 267 run, OK. No test edited. Mutation checks and regression test: not applicable (prose-only Chore, no new tests).
- codegen, build, lint, unit: not run; unset or not applicable (only CHANGELOG.md changed).

## Invariants / other
- `git diff origin/main` touches only the two duplicate pairs; every other bullet and section is unchanged.
- Unverified assumptions added: none.

Out-of-scope findings: none (no other duplicate-looking bullets examined beyond the ticket's two pairs).

Status: needs_review
