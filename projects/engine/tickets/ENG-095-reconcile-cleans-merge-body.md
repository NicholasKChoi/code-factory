# ENG-095: Reconcile removes a merged PR's leftover merge-body files

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents (the change edits commands/manage.md); Merging stays gated (commands/manage.md is in its `Paths:`; the change adds a cleanup call and no `gh pr create`, `ready`, or `merge` step)
- **Unverified assumptions**: none
- **LOC estimate**: 10 (one short passage in commands/manage.md `Mode: run` step 0 Merges; the CHANGELOG bullet; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: ENG-091 implementer report (follow-up: `scripts/merge-message.sh prepare` leaves a body file behind when the manager stops between `prepare` and `clean`)

## Context

`scripts/merge-message.sh prepare` writes `reports/pr-<n>-merge-body-<k>.md`, and commands/manage.md Auto-merge runs `merge-message.sh clean` after the merge call. A manager that stops between the two (session ended, crash, kill) leaves the file for a PR that later merges, and nothing removes it. The files are inert (no later call reads one) but pile up in `reports/`. This is a cleanup gap, not a behavior change: no output the owner sees changes.

The cleanup hooks onto reconcile's existing merged handling. `Mode: run` step 0, sub-step "Merges", reads the tracked PRs with one batched `gh pr list` only when the base tip moved since `checkpoint.json` `lastBaseSha`; a merge always moves the base tip, so that read reports every tracked PR that merged. A PR closed without merging does not move the base tip and reconcile has no handling for it today; its leftover files are out of scope here.

## Scope

- commands/manage.md, `Mode: run` step 0, sub-step "Merges": for each tracked PR the batched reconcile read reports merged, alongside the existing "Merged -> `integrated`" handling, run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/merge-message.sh" clean "$PROJECT_DIR" <n>` for that PR. State the trigger once. A non-zero `clean` exit logs an `issue:` line naming the path the script printed and changes no reconcile outcome, as Auto-merge already says for its own `clean` call. The open-PR pass (`Mode: drive`) reconciles a merged candidate "per `run` step 0 (Merges)", so no second edit is needed there.
- `scripts/merge-message.sh` is unchanged: `clean` already removes only `pr-<n>-merge-body-<k>.md` and exits 0 when none exist, so it is safe on every merged PR, including one Auto-merge already cleaned. Its permission rule (`allow.sh`, plain group) already covers the call.
- tests/acceptance/test_merge_message.py: add a pin for the new instruction as its own table and test class, keyed on the `## Mode: \`run\`` heading via `manage_sections()`. It is separate from `PROSE`, `prose_problems`, and `AutoMergeProseTest`, which check only the `### Auto-merge` section. It reuses the file's `CLEAN` constant and `norm`, has a dropped-phrase case in the style of `test_each_dropped_phrase_is_missing`, and checks the instruction sits in step 0 (before step 1 of that section begins), not elsewhere in the section.
- CHANGELOG.md `## Unreleased`: one bullet saying reconcile now removes the merge-body files of a PR it records as merged. Name no ticket id.
- Existing tests are unaffected: the change adds text to `Mode: run` step 0 and touches no Auto-merge text or any phrase an existing test pins.

**Out of scope:** changing `prepare` or `clean`; detecting or cleaning PRs closed without merging (a later item); deleting files for PRs that are still open; the Auto-merge section's own `clean` call; any other edit to commands/manage.md Merges or reconcile handling (sibling tickets edit the same file).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) commands/manage.md `Mode: run` step 0 tells the manager to run `merge-message.sh clean "$PROJECT_DIR" <n>` for each tracked PR the reconcile read reports merged, and says a non-zero exit logs an `issue:` line and changes no outcome.
- [ ] (respec 1) A test in tests/acceptance/test_merge_message.py, separate from the Auto-merge prose table, pins that instruction in the `## Mode: \`run\`` section: removing the instruction fails it, and moving it out of step 0 (after step 1 begins) fails it.
- [ ] Pre-existing tests keep their assertions; `scripts/merge-message.sh` has no behavior change.
- [ ] (respec 1) CHANGELOG.md `## Unreleased` has a bullet saying reconcile removes a merged PR's merge-body files.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-17

- Underspecified: "merged or closed" had no hook (reconcile detects no closed-unmerged PR), and the test pin was placed in the Auto-merge-only `PROSE` table, which cannot see `Mode: run`.
- Changed: narrowed to merged PRs (closed-unmerged detection is a later item; old criterion 3 dropped); the pin is now its own table and test on `## Mode: \`run\`` via `manage_sections()`, with a dropped-phrase case and a step-0 position check; CHANGELOG bullet says merged.
- No branch work exists yet; nothing to keep.
