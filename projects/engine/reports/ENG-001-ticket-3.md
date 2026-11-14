# ENG-001 ticket author 3 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-001-acceptance-harness-fixture.md

ENG-001 "Acceptance harness fixture with init-state and locate cases" (Feature, scripts, M1, ~360 lines of tests and harness, no business logic, Depends on none) was re-specced against spec-gate-2. All three gaps and both notes are folded in:

1. Isolation observables: the env, gitconfig, and `gh` stub checks now go through `Scratch.run("scripts/run.sh", <dir>, "<command string>")`. At origin/main, run.sh `cd`s into the dir, applies `shellSetup` (empty in templates/REPO.md), then runs `bash -c`. `run`'s contract does not change. The two isolation criteria are tagged (respec 2).
2. Locate setup: Scope 3 and the locate criterion now say every case uses `with_state=False` except the inside-the-state-dir case. That case uses `with_state=True`, because `code-repo.sh` maps the state dir back to the code repo only through `code-factory.repo`. I checked this against code-repo.sh and locate.sh at the base.
3. Invariants: now lists "State upgrades are never skipped" and "Merging stays gated" as adjacent, and says the ticket does not change any path either one covers.
4. Notes:
   - Scope now names the `<root>` layout (`bin`, `tmp`, `state`, `gitconfig`), created in both modes. A criterion asserts `<root>/bin` is first on `PATH` and that `bin` and `tmp` exist.
   - With `with_state=False`, `factory` and `project` keep their paths but do not exist. `add_row` and `legacy_worktree` raise before running any subprocess, and a criterion checks this.

Lint: `ticket-lint.py` printed no errors. A `## Re-spec 2 - 2026-11-14` section was added.

Diagrams: none (single component, outside the control loop).

Open questions: none.

Overlap: none found.
