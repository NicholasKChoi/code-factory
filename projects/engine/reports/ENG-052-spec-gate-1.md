# ENG-052 spec gate 1

Verdict: NEEDS_SPEC

Base read: origin/main via the main repo after `git fetch origin`; commands/manage.md lines 64-65, 221-255, 342-346, 726, 806-807, 1031-1035.

## Gaps

1. Scope - leaves the message-order decision to the implementer ("Decide whether the message is built before or after the commit") - the implementer must guess, and the choice changes the Final summary text. Current text (manage.md 226-227) orders: closing board check, sweep, then "build the message from the run log". Fix: dictate the order. Proposed: closing board check, sweep, build the message (read from the run log), append `ended`, commit, `$L release`, then return the message. Or state the other order and why. Also state whether the summary is returned before or after `$L release`; line 64-65 ("Before the final summary ... `$L release` as the mode's last command") already places release before the summary is delivered, so say the commit sits between them.

2. Scope/criteria - the sequence of the `ended` line against the sweep and summary is not fixed. Scope lists "the closing board check and the stale-body sweep, and the `ended` line" as the writes the commit follows, but does not say the `ended` line comes after the sweep. The sweep appends `resolved:` lines, and an `ended` line written before it would not be last in the log. Fix: state the order board check, sweep, `ended`, commit, release.

3. Scope - "Other statements of the ordering" is open-ended. The ticket names the drive text at manage.md 726 and 806-807, but not the other commit statements: 625 (milestone close "delete `checkpoint.json` `milestone` and commit the state") and 519 (wave state commit). They are per-wave and may stay out of scope; say so explicitly, or the implementer guesses whether a milestone-close commit must move after the Final summary writes.

4. Criteria 3 - "with no statement that commits at the `ended` line" is a doc-wording search, which is allowed, but "wherever `commands/` describes the end of a mode" is a closed list in prose ("the drive pass end, the Files phase text"). Rewrite as a rule: every statement in `commands/` of when the mode-end commit happens agrees with the one place that states it; a grep for `commit` and `ended` in commands/ finds no statement that places the commit before the closing board check or the sweep.

5. Criteria 2 - "quote the base prose, file and base SHA" is fine, but it is a report requirement, not a verifiable outcome of the change. Keep it in the report; it adds no testable outcome about the changed text. Not blocking.

## Notes

- The source BACKLOG.md item named in `Source` is not present in `.claude/code-factory/BACKLOG.md` (no match on "state commit" or "mode end"); likely removed when the ticket was cut. Confirm, not blocking.
- Risk `standard` is right: prompt-only, no criticalPaths entry (scripts/lock.sh, migrate-state.sh, bot/sync.py, checkout.sh symbols) is touched.
- Invariants (Rules agree across agents) is correctly named. Other readers: agents/ and pipelines/ have no `ended` or mode-end commit statements outside manage.md (the ticket's own search says the same; I found none in a grep of `ended <`).
- CHANGELOG `## Unreleased` exists; CLAUDE.md requires the entry, covered by a criterion.
- Section 15 (unverified assumptions) is fine: none, prompt-only.
- The Context lines up with the base: manage.md 221-222 reads "append `ended ...` and commit the log with the state", and 248 reads "After each wave or mode, commit the state dir", matching the quoted text.
