# ENG-042 implementer report 2 (rework)

- Ticket: ENG-042. Branch: eng-042-changelog-merge-duplicate-bullets. Tip: 5dfbb3e92950f7da11bbe24a6fde881109c02455 (prior tip 9e5f004).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-042-changelog-merge-duplicate-bullets

## Files touched
- CHANGELOG.md: replaced the merged intake bullet under `## Unreleased` with the exact text from the Rework 1 Required fix. Diff against 9e5f004 is that bullet only (7 insertions, 6 deletions).
- Ticket: ticked the Required-fixes box.

## Tests
- `python3 -m unittest discover -s tests/acceptance`: 267 run, OK. No test edited.
- Codegen, build, lint: not run (prose-only change to CHANGELOG.md).
- No unit tests written (changelog prose).

## Doc claims
The bullet's placement claims match `commands/manage.md` Intake (lines 162-178):
- `run` after reconcile, `discover` at step 4.
- Other next picks right after the lock.
- A drive's terminal pick before the drive ends.
- A named `milestone <id>` at stage 0 when it starts a milestone.

## Notes
- My first sed removed one line too many (the "A PR that fixes a GitHub issue" bullet's first line). I restored it before committing. The final diff against 9e5f004 shows only the intake bullet changed.
- Mutation checks, pinned outputs, bug regression: not applicable.
- Invariant check: no INVARIANTS regressions (prose only).
- Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
