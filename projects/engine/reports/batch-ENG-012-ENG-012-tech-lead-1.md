# Tech-lead gate: ENG-012 (batch ENG-012-ENG-012)

Decision: no blockers, no untested hotspots. Opened draft PR.

PR: https://github.com/NicholasKChoi/code-factory/pull/51 (base main, head eng-012-babysitter-no-git-add-all). Pushed over HTTPS; body set via the API.

## Merge risk
**low** - prompt-text change in one agent file plus a changelog line; a revert undoes it, no public surface or critical path is touched.

## Review focus
No hotspots: documentation-only edit to an agent prompt; no executable logic changes.

## Reviewed
Commit 15d5db8 over origin/main: agents/babysitter.md, CHANGELOG.md (+10/-4 LoC). Low-risk batch: checked invariants (Rules agree across agents: no other restatement of the stage command), irreversibility, and security. Nothing found.

## Notes
Non-blocking: none.
