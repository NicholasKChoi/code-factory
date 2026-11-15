# ENG-010 ticket re-spec 2

File: tickets/ENG-010-shellcheck-in-lint.md. Lint: clean.

- Invariants: added "State upgrades are never skipped" with the note that quote, guard, and directive changes alter no REPO.md field, state file format, or state dir layout, so no migration or stateVersion bump.
- Unverified assumptions: replaced the stale item with shellcheck 0.9.0 at /usr/bin/shellcheck giving one finding at base (scripts/drive-loop.sh SC2155), none in lock.sh or migrate-state.sh; findings depend on version.
- Scope: added the declare/assign split to the fix list; dropped the ~400-line split rule; install route now prefers shellcheck on PATH, keeps the venv fallback, notes CI version may differ. LOC estimate updated.
- Appended Re-spec 2. No open questions. No overlap with other tickets.
- Not re-run: the shellcheck finding was taken from the gate report, not re-verified.
