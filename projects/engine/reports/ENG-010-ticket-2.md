# ENG-010 ticket 2 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-010-shellcheck-in-lint.md
Lint: `ticket-lint.py` exit 0, no errors.

## Summary

"Run shellcheck in lint and CI", Chore, component scripts, Milestone none, ~40 LOC, no dependencies, Risk now high. Folded the owner's decision: the gate is `shellcheck -S warning scripts/*.sh migrations/*.sh` in both the CI Lint step and `commands.lint`; CI fails when shellcheck is missing or reports a finding; local `commands.lint` skips with a printed note and exits 0 when shellcheck is not on PATH. Both Open questions deleted (now `none`).

Gap fixes:
- Gap 1: decision stated in Context, Scope, criteria 1-3; stale "19 scripts" count dropped.
- Gap 2: Risk `high`; Scope and a new criterion limit changes to `scripts/lock.sh` and `scripts/migrate-state.sh` to quoting, `cd` guards, or directives, listed in the report.
- Gap 3: one install route (venv under the scratchpad, `pip install shellcheck-py`; `blocked` with pip output if it fails); split rule if fixes exceed ~400 lines (fixes to a prior ticket, this one keeps the wiring).
- Gap 4: criterion 3 requires the new `commands.lint` as a single line (one YAML scalar), run verbatim from a code checkout with shellcheck present and with a PATH lacking it, recording both exit codes and outputs, plus a `bash -n` failure still exiting non-zero.

Also: the CI step gets renamed (its name says only `bash -n, py_compile`); On merge now also replaces the Repo notes line "`commands.lint` and `commands.unit` are the only automated gates" and notes the install route under Tooling gaps. Doc criterion retargeted to `CLAUDE.md`, `docs/`, `README.md` (Repo notes covered by On merge).

Criteria were checked against origin/main: `ci.yml` Lint step and REPO.md `commands.lint` read as the ticket describes; `criticalPaths` lists both scripts with no symbols.

Diagrams: none (single component, outside the control loop).
Open questions: none.
Overlap: none (spec gate found ENG-011 and ENG-012 do not touch lint or script quoting).
No scratch checkout made.
