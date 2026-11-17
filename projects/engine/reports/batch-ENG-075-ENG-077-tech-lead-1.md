# batch-ENG-075-ENG-077 tech-lead 1

**Decision: APPROVE - 3 draft PRs opened** (no blockers, no untested hotspots)

## PRs (independent, each based on main)

### ENG-075 - https://github.com/NicholasKChoi/code-factory/pull/122 - base main - new - head 57b9eb9f5b1b9fa5664ca5c9261ae6bb8a4b1f7b

## Merge risk
**low** - prompt text in one command; a revert fully undoes it, and it touches no script, schema, config field, or `criticalPaths` entry

## Review focus
No hotspots: the change is instruction text for the upgrade command. It only reports missing rules and prints a command for the owner to run, so a wrong lookup at worst prints an extra or a missing suggestion.

### ENG-076 - https://github.com/NicholasKChoi/code-factory/pull/123 - base main - new - head 7c156a7ed0efd8d8daff155209f8401ead6b7714

## Merge risk
**low** - agent prompt text only; a revert fully undoes it, and it touches no script, schema, config field, or `criticalPaths` entry

## Review focus
No hotspots: each hunk appends one sentence to an existing rule and changes none of its words. The new sentence points at a spec-gate item that already exists.

### ENG-077 - https://github.com/NicholasKChoi/code-factory/pull/124 - base main - new - head 2df98c42d1b739b97592f5e0193ed76af2b205c6

## Merge risk
**medium** - narrows the accepted arguments of the `next.sh` CLI; this is backward-compatible for every agent name the plugin passes, and a revert undoes it

## Review focus
No hotspots: the change is a single argument check. A table test pins its rejections (uppercase, digit, leading `-`, `_`, space), and a second test pins that a hyphenated name still gets the next shared `n`.

## Reviewed

- ENG-075: origin/main...57b9eb9 (1 commit): commands/upgrade.md +22/-10, CHANGELOG.md +4.
- ENG-076: origin/main...7c156a7 (2 commits): agents/implementer.md +3/-1, agents/review.md +3/-2, agents/ticket.md +3/-1, templates/ticket.md +2/-1, CHANGELOG.md +3.
- ENG-077: origin/main...2df98c4 (2 commits): scripts/next.sh +6/-3, tests/acceptance/test_next.py +12, CHANGELOG.md +3.
- Checks: upgrade.md's rule and flag mapping against scripts/allow.sh and init.md Permissions (they agree). Spec-gate item 16 "Untested hotspots" exists under that title. The next.sh agent regex equals the counter regex in `numbered()`, and every agent name the plugin passes (agents/*.md names, `research`, `simplify`) matches it. The manager's handling of a non-zero `next.sh report` exit (log an issue, skip the launch) covers the new exit 2.
- Stack check: each branch's diff against main holds only its own task. There was no existing PR for any branch. Pushes were plain fast-forward pushes of new branches.

## Non-blocking notes

1. agents/implementer.md:88-89 (ENG-076): "report `needs_spec`" applies to every `high` risk prose-only Bug. Spec-gate item 16 bounces only a ticket that has an untested Review focus entry, so a `high` prose-only Bug with no hotspot entry could pass spec-gate and then be bounced by the implementer, and re-spec would loop until respecThreshold. This is unlikely, and the ticket's own criterion asks for this wording. If it shows up, narrow the clause to "when its hotspot logic lives in the prose".
2. Merge conflicts: all three PRs add a line at the top of `CHANGELOG.md` `## Unreleased`, so the second and third to merge need a trivial rebase.
3. PR bodies carry the Claude Code attribution line just above the `cf-stack` marker, so the stack footer still runs to the end of the body.
4. Merge-risk calls: ENG-075 is rated `low` even though no test can pin prose. ENG-077 is rated `medium` because a script CLI is a public surface.
