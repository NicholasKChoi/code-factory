# ENG-050 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-050-stale-worktree-admin-dirs-fetch-gc.md

Bug, component scripts, Priority medium, Risk standard, about 50 LOC, no dependencies, On merge none. Source GitHub issue #66.

Scope:
- `checkout.sh clean` prints a `cleanup:` line with the exact `git worktree prune` command when the code repo's `.git/worktrees` holds admin dirs whose checkout is gone. It never prunes.
- Every fetch the factory runs inside the code repo gets `-c gc.auto=0 -c maintenance.auto=false`: `scripts/discovery.sh due`, the ticket and spec-gate agents, the manage.md Merges step, and any other match.
- Acceptance cases in test_checkout.py (CleanTest) and test_discovery.py, plus a CHANGELOG entry.

Diagrams: none required.

Open question (owner): does `clean` print the prune line every pass (assumed) or once per state dir?

Unverified assumption listed: the two `-c` options stop the post-fetch gc from failing a fetch on read-only worktrees.

Overlap with open tickets: none checked beyond the ticket list. ENG-047 also edits checkout.sh but a different function.

Notes: `git fetch origin` partly failed on stale remote-tracking ref locks (unrelated `origin/eng-*` refs). `gh issue view` failed on a Projects classic GraphQL error, so the issue body came from `gh api`. Lint passed. I ran none of the criteria's commands, because they need the implementation.
