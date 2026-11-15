# ENG-010 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-010-shellcheck-in-lint.md
ticket-lint: passes (exit 0).

Summary: Chore, component scripts, Milestone none, Priority medium, Risk standard, ~40 LOC plus unknown fixes to scripts/*.sh and migrations/*.sh. No dependencies. Adds shellcheck to the CI Lint step (hard fail if missing or any finding) and to REPO.md commands.lint (skip with a note when absent). Existing scripts are made to pass with behavior-preserving fixes or targeted single-code disable directives. Criteria cover: clean run, CI failing on SC2164/SC2086 samples, local skip-when-absent, directive hygiene, unchanged tests, docs.

Findings:
- shellcheck is not installed here, and pip and root apt are unavailable, so the number of findings is unknown. The ticket tells the implementer to get it via venv or binary and to report blocked rather than guess.
- REPO.md Repo notes say "No GitHub Actions workflows", but .github/workflows/ci.yml exists on origin/main and runs lint, unit, and acceptance. The ticket's On merge fixes this note.
- commands.lint is duplicated between REPO.md (state branch) and ci.yml; the ticket requires both to use the same file set and severity.
- The stray commit's cause (a failed cd in a test) is not shellcheck-detectable if it was in Python; fixture.py defaults cwd to the scratch repo, so that part is left out of scope.

Diagrams: none (single-component).

Open questions (both owner): (1) local lint fail vs skip when shellcheck is absent (ticket assumes skip locally, fail in CI); (2) severity gate, default vs -S warning (ticket assumes -S warning).

Overlap: none with existing tickets. Under the ~400-line limit; no design needed.
