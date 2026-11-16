# ENG-051 ticket re-spec 1

File: tickets/ENG-051-auto-upgrade-state-in-manager-pass.md. Lint passes.

- Scope 1, 3, 4 and the acceptance criteria now state the owner answers: migration 007 writes `upgrade.auto: true` for existing repos too and keeps any value already present; a migration with no `unattended:` header is safe, 001-006 are not edited, shell steps stop themselves with exit 3.
- Added criteria for the 007 value and for a headerless migration being run.
- Both Open questions removed (now `none`); Re-spec 1 section appended.
- No new overlaps. Type stays Chore as before (flagged in Context).
