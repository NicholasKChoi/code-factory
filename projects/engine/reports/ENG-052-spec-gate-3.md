# ENG-052 spec gate 3

Verdict: READY

Base: origin/main after `git fetch origin`; commands/manage.md read at lines 58-72, 196-258, 800-812, 1028-1038 (plus a grep of `ended`, `commit`, `final summary`, `release`).

Gate 2's gap is closed. Scope now says that on a mode-end commit failure the built message gets the Needs you item and the Factory issues bullet, and that the `issue:` line is the allowed exception to `ended` being the last log line. Criterion 4 pins it. The phase-recording paragraph is now named correctly. Quoted base prose matches manage.md: Run log "When the mode ends, append `ended ...` and commit the log with the state", Commits "After each wave or mode, commit the state dir", and the Read-only rule.

All 15 checks pass: scope is grounded, the order is dictated in one place, the criteria are rules and not pinned lists, there are no open questions, the INVARIANTS entry is named, and there is no contract, dependency, validation, or unverified-assumption exposure. Risk `standard` fits a prose-only change, the CHANGELOG `## Unreleased` section exists, and no other open ticket rewrites these sections.

## Notes (non-blocking)

- Commits says to push the state branch when `pushState` is true. The order lists commit, then `$L release`. The implementer should keep the push with the commit, before release; the ticket need not say more.
- Modes with no run log (`status`, `plan`, `milestone`, `retro`) have no `ended` line. The ticket's order applies to `run`, `drive`, `babysit`, so the implementer should word the order for those and leave the others alone.
- Criterion 3 is a search over prose, which is allowed for doc wording. Criterion 2 (base reading) is a report requirement, not a testable outcome.
- Base lines 64-65 ("before the final summary ... `$L release` as the mode's last command") and 343 are the sentences that must be reworded or confirmed. Lines 1031-1034 (the sweep after the closing board check) already agree.
