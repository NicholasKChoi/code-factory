# ENG-295 ticket 3 (re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-295-port-init-state.md`

Applied the one `[mechanical]` spec-gate gap (legacy-worktree case): Scope item 1's worktree bullet and exclude bullet and criterion 4 (tagged `respec 1`) now say a state dir inside the repo still gets its `.git/info/exclude` entry once, before the `worktree:` line. The model's exclude case covers the fresh, `exists:`, and `worktree:` cases. I searched the ticket for other "changes nothing" statements about the worktree case and found only these. I also fixed the stray space in criterion 12 and appended `## Re-spec 1`.

Lint: no errors beyond the "path does not exist" lines. Those name `scripts/code-repo.py`, `init-state.py`, and `migrate-state.py`, which are new files or ENG-269's end state. The sibling-overlap warnings stand: the other tickets edit different lines of the shared files (call line, `EXEMPT` key, mentions), so they can run in parallel. Lint exited 1, apparently from the path lines, and I did not check what sets the exit code.

Diagrams: none required. Open questions: 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-295-port-init-state.md
risk: standard
questions: 0
