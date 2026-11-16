# ENG-042: Merge the duplicate bullets in CHANGELOG.md Unreleased

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 0 (CHANGELOG.md prose only; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: line 12 of BACKLOG.md (found by the ENG-040 implementer)

## Context

`CHANGELOG.md` `## Unreleased` at `origin/main` holds two bullets for the same change twice over: the
backlog-intake bullets ("Backlog intake now runs once in every pass that holds the manager lock ..." and
"Backlog intake now runs once in every `run`, `discover`, and `next`-picked pass ...") and the
`.gitattributes` bullets ("A root `.gitattributes` sets `CHANGELOG.md merge=union` ..." twice, differing
by "the Unreleased section" versus "Unreleased"). Parallel branches each added their own bullet, and the
union merge driver kept both.

## Scope

- Edit `CHANGELOG.md` under `## Unreleased` only. Replace each duplicate pair with one bullet that
  states the behavior once, keeping every fact either bullet carries (for intake: which passes run it,
  over which items, and the `triage:` log lines the pass writes, including the run-log qualifier and the
  `milestone <id>` case if the later bullet's wording is the accurate one).
- Verify each merged statement against `commands/manage.md` at the base before keeping it.
- Leave every other bullet unchanged, including the `commands/manage.md` intake-paragraph bullet that
  is a separate change.
- Search `tests/acceptance/` for assertions on the Unreleased text (examples found:
  `test_changelog_unreleased_mentions_scratch_and_clean` and
  `test_changelog_unreleased_mentions_checkout_sh` in `test_checkout.py`,
  `test_changelog_unreleased_has_an_entry_for_migration_005` in `test_task_clones_migration.py`). The
  edit must leave them passing without changing their assertions.

This is a Chore: no behavior the owner sees changes, and pre-existing tests keep their assertions.

**Out of scope:** any other CHANGELOG section or bullet, `.gitattributes`, wording changes to bullets
that are not duplicates, other duplicate-looking bullets (report them instead).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `## Unreleased` states the backlog-intake change in one bullet and the `.gitattributes`
  `merge=union` change in one bullet.
- [ ] Each merged bullet keeps every fact that was in the bullets it replaces, and none that
  `commands/manage.md` contradicts.
- [ ] Every other `## Unreleased` bullet, and every section outside it, is byte-for-byte unchanged
  (checked with `git diff`).
- [ ] The acceptance suite passes with no test edited (`commands.acceptance`).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-15 (review, text)

Findings: CHANGELOG.md:60-67 (text): the merged intake bullet says "other picks and a drive's terminal picks right after the lock", but manage.md Intake places a drive's terminal pick before the drive ends and a named `milestone <id>` at stage 0; "every pass that holds the manager lock" overclaims. Details in reports/ENG-042-review-1.md. Tip reviewed: 9e5f0044e264eba4019df16dcf0dc15ad480c875.

### Required fixes
- [x] (text) Replace the whole merged intake bullet (CHANGELOG.md lines 60-67) with exactly:
```
- Backlog intake now runs once in every `run`, `discover`, and `next`-picked pass that holds the
  manager lock, and in a named `milestone <id>` that starts a milestone. It runs at `run` after
  reconcile, at `discover` step 4, right after the lock for other picks, and before the drive ends
  for a drive's terminal picks. It covers every untagged item, so a `milestone`, `debug`, or
  `discover` drive pass no longer leaves them. Each such pass that keeps a run log logs a
  `triage: found <n> untagged, tagged <t>, filed <f>, asked <a>, left <l>` line, plus one `triage:`
  line per item tagged or filed.
```
