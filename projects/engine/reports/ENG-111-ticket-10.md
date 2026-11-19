# ENG-111 re-spec 3

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-111-board-lock-state-dir.md

- Scope: the CHANGELOG line now says to delete the existing Unreleased entry that claims `create state dir for drive request`, not reword it. The reason is that `control.py drive` exits at `lock.sh status` first, so no command reaches that step. The Scope line about `drive` taking no board lock is replaced with the same fact. Both are tagged (respec 3).
- Acceptance: the Re-spec 2 CHANGELOG criterion is replaced by "No Unreleased entry claims the `create state dir for drive request` step; doc wording only, no count" (respec 3).
- Appended `## Re-spec 3 - 2026-11-18`. Branch `eng-111-board-lock-state-dir` at 1eb1e5d stands, including the acceptance test change.
- Lint: `ticket-lint.py` exits 0 with no output.
- The CHANGELOG on main today still has no match for the old claim at the lines I grepped; I did not read the branch's CHANGELOG. The implementer should check it.
