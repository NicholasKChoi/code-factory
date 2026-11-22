# Tech-lead gate: batch ENG-121-ENG-126

## Decision

PASS - four draft PRs opened. No blockers and no untested hotspots.

## PRs (each based on main, all new)

- https://github.com/NicholasKChoi/code-factory/pull/182 - base `main` - new - head `7fe13d2270b0720fbc54099fae603d29a7d02123` (ENG-121)

  ## Merge risk
  **medium** - changes what the `ticket-lint.py` CLI rejects (a stricter check that ticket writers and spec review run). Arguments and exit codes are unchanged, and a revert undoes it.

  ## Review focus
  No hotspots: the change is one loop in `lint` that reports every unnamed matching entry. `test_every_unnamed_matching_entry_is_reported` covers each case it can hit: `none`, an unrelated value, one of two named, case-insensitive naming, both named, and a single match. `test_listed_entry_without_matching_scope_passes` covers the opposite direction.

- https://github.com/NicholasKChoi/code-factory/pull/183 - base `main` - new - head `cd22be8d415215c91c66d63e459b38d6a465b9fe` (ENG-122)

  ## Merge risk
  **medium** - changes the drive loop's rerun decision and the manager's agent launch rule for unattended passes. Both stay backward-compatible (the pass log line format is unchanged and a new `issue:` line is added), and a revert undoes them.

  ## Review focus
  - [`scripts/drive-loop.sh:163-209`](https://github.com/NicholasKChoi/code-factory/pull/183/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R163-R209) - if the real stream's launch or notification shape is misread, every pass counts as changed, and an unattended loop reruns up to its pass cap at full cost. Check that launches count only when `parent_tool_use_id` is null, and that both completion forms are matched by id. - pinned by [`tests/acceptance/test_drive_loop.py`: test_unfinished_background_agents](https://github.com/NicholasKChoi/code-factory/pull/183/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR368-R430)
  - [`scripts/drive-loop.sh:272-280`](https://github.com/NicholasKChoi/code-factory/pull/183/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R272-R280) - the forced `changed=yes` sits before the skip branch. If it applied to failed passes, or came after the skip branch, a pass with a killed agent would either take a wrong retry path or stop the loop as a skipped forced pick. - pinned by [`tests/acceptance/test_drive_loop.py`: test_unfinished_pass_with_forced_pick_is_not_a_skip, test_every_pass_unfinished_stops_at_the_cap, test_failed_pass_keeps_its_path](https://github.com/NicholasKChoi/code-factory/pull/183/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR431-R466)

- https://github.com/NicholasKChoi/code-factory/pull/184 - base `main` - new - head `bf8c4266a010ce79d57cf7dff8e414a0e193739f` (ENG-124)

  ## Merge risk
  **low** - prompt text only, a revert fully undoes it, and it touches no API, schema, CLI, config, or `criticalPaths` symbol.

  ## Review focus
  No hotspots: this is a prose-only rule addition, stated once in the shared Tests section and referenced from the two agents that run mutation checks. No code path changes.

- https://github.com/NicholasKChoi/code-factory/pull/185 - base `main` - new - head `998f2d6464f85f5c97b3482dc58421078e1a386e` (ENG-126)

  ## Merge risk
  **low** - prompt text only, a revert fully undoes it, and it touches no API, schema, CLI, config, or `criticalPaths` symbol.

  ## Review focus
  No hotspots: this is a prose-only trigger added to the same search list in the two agents that state it. No code path changes.

Titles were set by `pr.sh create`. Each body was set with `pr.sh body` (`rewritten`). Each PR carries `Fixes #<n>` for its issue: #175, #179, #176, #180. Each of those issues is named by exactly one ticket. Each stack footer lists only that PR.

## Reviewed

The four branches are independent, and each sits on `origin/main` with only its own commits (stack check passed, no PRs existed before):
- ENG-121 `origin/main...7fe13d2` (3 commits): ticket-lint.py, agents/ticket.md, CHANGELOG.md, test_ticket_lint_invariants.py. +48/-10 in total, +16/-10 excluding tests.
- ENG-122 `origin/main...cd22be8` (1 commit): drive-loop.sh, commands/manage.md, docs/guide.md, CHANGELOG.md, test_drive_loop.py. +228/-9 in total, +89/-9 excluding tests.
- ENG-124 `origin/main...bf8c426` (2 commits): references/common.md, agents/implementer.md, agents/acceptance-test.md, CHANGELOG.md. +15/-3.
- ENG-126 `origin/main...998f2d6` (2 commits): agents/ticket.md, agents/spec-gate.md, CHANGELOG.md. +13/-4.

Checks made: INVARIANTS.md (Rules agree across agents, Merging stays gated, Plugin paths stay portable, State upgrades are never skipped), with no violation. PROJECT.md Open questions has none. No migration was needed because no REPO.md field or state format changed. control.py's drive-log pass counter regex (`\d\d:\d\d pass \d+: `) does not match the new `issue:` line.

## Non-blocking notes

- All four branches add an entry to the top of `CHANGELOG.md` `## Unreleased`. Whichever merges second and later will conflict there textually, so a rebase is expected.
- ENG-121 makes the lint stricter for any older in-flight ticket that is linted again (a re-spec or the manager's lint at manage.md 724/768). Such a ticket must name every guarding entry before it passes. This is intended.
- ENG-122: `pipelines/milestone.md` step 5 launches the milestone discovery scanner in the background. That step runs in the interactive new-project session, not in a drive pass, so it does not conflict with the new drive pass rule.
- ENG-122 Preview checks: the ticket's Unverified assumption about the stream shape was confirmed by the implementer against a real pass stream. The PR still carries one check to confirm it on a live drive pass.
