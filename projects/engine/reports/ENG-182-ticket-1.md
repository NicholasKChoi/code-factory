# ENG-182 ticket report 1

No ticket written. verdict: NEEDS_DESIGN.

Reasons (from the launch item; I did not read code, and BACKLOG.md was not at `$PROJECT_DIR`):
1. The item says which kinds qualify for auto-accept is gated on the answer log. That log is the unbuilt `(milestone)` bullet "Question bot: log each board answer ...". The ticket would depend on work that does not exist.
2. An opt-in per kind needs a new config surface (a `REPO.md` or `PROJECT.md` field). Under CLAUDE.md that needs a migration in `migrations/` and a `stateVersion` bump. That is a design decision, not a standalone bug.
3. The item adds new behavior (auto-accept with an Override button, an "Accept all recommended" digest button), not a fix to wrong behavior. As a Milestone `none` ticket it has no Type that fits.

Suggested plan: build the answer log milestone first. Then plan a milestone covering the per-kind opt-in field with its migration, the auto-accept post with Override, and the digest button.

verdict: NEEDS_DESIGN
