# ENG-012 spec gate

Verdict: READY

## Checked
- `agents/babysitter.md:43` at origin/main holds `git add -A && git commit ... && git push origin HEAD:<head>`. It is the only `git add` / `commit -a` across agents, commands, pipelines, references, scripts, templates, hook, bot (git grep confirmed).
- The paragraph after the code block mentions `git status` and "stop and escalate", as the ticket says.
- CHANGELOG.md has `## Unreleased`.
- Invariant "Rules agree across agents" (Paths agents/**, commands/**, ...) applies. It is named, and no other file restates the stage command.
- Risk low, no migration needed (no REPO.md or state change), On merge none, no diagrams needed, no open questions, no external assumptions.

## Notes (non-blocking)
- The status check is only prose after the code block today. "Reachable before the commit" is confirmable by reading: the `git status` step must come before the `git commit` in the block or text order.
- The new text may warn against blanket adds, but must not spell out `git add -A`, `git add .`, or `git add --all`, or criterion 2 fails.
- A grep of BACKLOG.md for "babysitter" found no item; the Source entry may already be removed. Harmless.
