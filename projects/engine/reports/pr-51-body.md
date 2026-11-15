## Summary
The babysitter's mechanical-fix step now reads `git status --short`, stages tracked changes with `git add -u`, and names any newly generated file by explicit path, instead of `git add -A`. `git add -A` fails on the placeholder dotfiles the sandbox mounts, so the fix was never pushed, and it staged stray untracked files. The stop-and-escalate rule for unintended `git status` output is kept and now runs before staging. Non-goals: verdicts, rerun tally, escalation rules, scripts.

## Merge risk
**low** - prompt-text change in one agent file plus a changelog line; a revert undoes it, no public surface or critical path is touched.

## Review focus
No hotspots: documentation-only edit to an agent prompt; no executable logic changes.

## Reviewer guide
Reviewable change: +10/-4 LoC (agent prompt and changelog; no generated or test files)
- [`agents/babysitter.md`](https://github.com/NicholasKChoi/code-factory/pull/51/files#diff-5cb3210da87db0cd78b028585323c763b8bbada6c0fcd8ca4695688705eccfcb) - Mechanical fix block and the paragraph after it; verify status is read before staging and no whole-tree add remains.

## Invariants and scope
Invariants touched: none. No other agent, command, or pipeline restates the stage command.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #51
