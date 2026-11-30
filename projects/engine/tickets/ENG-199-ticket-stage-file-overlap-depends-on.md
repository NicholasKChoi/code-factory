# ENG-199: Make a new standalone or docs ticket depend on every open task or PR that touches the same file

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated (the script calls only read-only `gh pr list`/`gh pr view`); State upgrades are never skipped (adds an optional `REPO.md` field); Plugin paths stay portable
- **Unverified assumptions**: `gh pr view <n> --repo <host>/<repo> --json files` returns `files[].path` for the PR's whole diff (paginated at 100 files by `gh`; a PR over that limit reports a truncated list)
- **LOC estimate**: 150 (new `scripts/ticket-deps.py` about 110 lines reusing ENG-194's `scope_paths`, `depends_on`, `reaches` from `scripts/ticket-lint.py`; a REPO.md reader line; migration and template field about 25; prompt edits; tests excluded)
- **Depends on**: ENG-194
- **On merge**: REPO.md hubFiles: docs/guide.md, commands/manage.md
- **Source**: BACKLOG.md item "Standalone tickets from different passes that touch the same file all base on main and conflict" (owner via session, 2026-11-29); ENG-194 (lint-only sibling warning)

## Context

Standalone and docs tickets from different passes each base on `main` and never stack, so two that edit the same file conflict at merge: 6 of 12 open PRs conflicted on 2026-11-29 (two pairs on `allow.sh`, `init.md`, `upgrade.md` and on `pr.sh`). The ticket stage serializes same-file items only within one launch group (`pipelines/standalone.md` `## ticket` Launch order), and ENG-194 only warns in `ticket-lint.py` when a sibling Scope names the same file; nothing sets `Depends on`, and nothing looks at what an open PR actually changed.

### Cause

`pipelines/standalone.md` and `pipelines/docs.md` (`## ticket`) add the row with `dependsOn` only when the ticket agent chose a sibling in `Depends on`; the agent sees siblings written in its own pass, not rows or PRs from earlier passes, and no script compares file sets. The existing acceptance tests lint or add rows one ticket at a time, so none covers a pair across passes.

Docs: `pipelines/standalone.md` ticket stage, `pipelines/docs.md` ticket stage, `docs/guide.md` SA row

## Scope

- New `scripts/ticket-deps.py` (stdlib only; header states the contract). Call: `ticket-deps.py [--repo-md <REPO.md>] <TASK-GRAPH.md> <ticket file>`, `REPO.md` found as `ticket-lint.py` finds it when not given. It takes the ticket's Scope paths (`scope_paths`, before `**Out of scope:**`), then for every other graph row whose id is not the ticket and whose status is outside integrated, superseded, discarded (ENG-194's `DONE`):
  - takes that row's ticket file Scope paths, plus, when the row has a `pr`, the file paths of that PR from `gh pr view <pr> --repo <host>/<repo> --json files` (read-only); a failed `gh` call prints one `unavailable` line naming the PR and falls back to the Scope paths alone, exit code unaffected;
  - skips every path listed in `REPO.md` `hubFiles` (an optional list, empty when absent) on both sides;
  - on a remaining shared path, when the ticket's `Depends on` does not already reach the row (ENG-194's `reaches`), adds the row's id to the ticket file's `Depends on` header field (replacing `none`, else appending, `, `-separated) and prints one line naming the row, the path, and whether it came from the row's ticket or its PR.
  Import ENG-194's helpers from `ticket-lint.py` (its filename has a hyphen, so by `importlib`) or move them to a shared module both scripts import; do not copy them. Exit 0 whether or not it added anything; exit 1 with a message for an unreadable graph or ticket.
- `pipelines/standalone.md` and `pipelines/docs.md` `## ticket`: after the ticket agent returns a ticket (and before the row is added), the manager runs the script on the ticket; the row's `dependsOn` is the ticket file's `Depends on` after the call (so sibling and script-added ids both land), replacing the per-sibling `dependsOn` wording. State that hub files are skipped because their conflicts are mechanical and left to the rebase agent, and that the ENG-194 `sibling-overlap` lint stays as the check for what the script cannot see (a re-spec).
- `REPO.md` `hubFiles` (new optional list of repo paths, empty default): `templates/REPO.md` declares `hubFiles: []` with its comment, in the same entry syntax as `criticalPaths` (bare string entries, `[]` for empty). The script reads it with the same parsing rules as `read_critical_paths` in `scripts/ticket-lint.py` by reusing that helper (generalized to take the field name, with `criticalPaths` behavior and the `tests/acceptance/test_ticket_lint_spec.py` assertions unchanged), not a copy. Then: a migration in `migrations/` numbered one above the highest at the time it is written, bumping `stateVersion` in `templates/REPO.md` (`commands/upgrade.md` Writing a migration), and the readers named in CLAUDE.md (grep `agents/` and `commands/` for readers of REPO.md field lists; examples: `commands/init.md`, `docs/guide.md` REPO.md reference). The factory's own state sets `hubFiles` through `On merge`.
- `scripts/allow.sh`: an allow rule for the script, and every list of allowed scripts it feeds that the search finds (examples: the header, `commands/init.md` Permissions, `commands/upgrade.md` Permissions check and its per-rule cost list, `docs/guide.md`). A rule list that names `ticket-lint.py` and its cost is the place to look.
- `docs/guide.md`: the `SA` and docs-pipeline table rows and any ticket-stage text that says same-file serialization is only the launch order; they now also state the cross-pass `dependsOn` and the hub exception.
- Tests: new `tests/acceptance/test_ticket_deps.py` on `ScratchCase` with a scratch graph, ticket files, and a fake `gh` on PATH (as `tests/acceptance/test_pr.py` does); cases below. Existing tests: a test that pins the template's `stateVersion` to a literal is rewritten to the rule that the template `stateVersion` equals the highest migration number in `migrations/` (as `tests/acceptance/test_task_clones_migration.py` already asserts), so it survives this and later migrations; the search found one, `tests/acceptance/test_pass_driver_migration.py` (example). Every other existing test keeps its assertions.
- Search covered: `pipelines/`, `commands/`, `agents/`, `docs/`, `references/`, `README.md` and `tests/` for statements that dependsOn comes only from the ticket agent or that the ticket stage's only same-file rule is launch order; examples are `pipelines/standalone.md` and `pipelines/docs.md` Depends on bullets.

**Out of scope:** milestone tickets (their dependencies come from the plan); a re-spec that adds an overlap (ENG-194's warning covers it); resolving conflicts or the rebase agent; reading branch diffs other than through the PR's file list; PRs with no graph row (not factory work); making hub detection automatic.

## Diagrams

```mermaid
flowchart LR
  M[manager ticket stage] -->|new ticket file| S[ticket-deps.py]
  S -->|read rows, Scope paths| G[TASK-GRAPH.md and ticket files]
  S -->|REPO.md hubFiles| R[REPO.md]
  S -->|gh pr view files, read-only| P[open PRs]
  S -->|Depends on field| T[new ticket file]
  T -->|dependsOn on add| G
```

## Acceptance criteria

- [ ] A new ticket whose Scope names a file that a non-integrated row's ticket Scope also names gets that row's id in its `Depends on` and the script prints the row and path. A regression test covers it; at the base nothing sets the dependency, so it fails there.
- [ ] A new ticket whose file appears only in an open PR's file list (the row's Scope does not name it) gets the PR's row as a dependency. A test with a fake `gh` covers it and fails if only Scope paths are read.
- [ ] A file listed in `hubFiles` creates no dependency, whether it comes from the row's Scope or the PR's files; the same ticket with `hubFiles` empty does get it. A test covers both.
- [ ] (respec 1) `hubFiles` is read with the same rules as `criticalPaths`: bare string entries (with trailing comments) count and `hubFiles: []` is empty. A test with a block-list `hubFiles` fails if the script reads only the `criticalPaths` key or ignores entries after the first; `tests/acceptance/test_ticket_lint_spec.py` keeps its `criticalPaths` assertions.
- [ ] Rows with status integrated, superseded, or discarded, and the ticket's own row, add nothing; a row the ticket's `Depends on` already reaches (directly or through other tickets) is not added again. A test covers each.
- [ ] A ticket with `Depends on: none` ends with only the added ids (no `none`); one with existing ids keeps them and appends the new ones without duplicates. A test covers both.
- [ ] When `gh` fails for one PR, the script still exits 0, prints an `unavailable` line, and uses the Scope paths of that row. A test covers it.
- [ ] (respec 1) The standalone and docs `## ticket` stages call the script before adding the row, take `dependsOn` from the ticket file's `Depends on`, and state the hub exception; `docs/guide.md` agrees with it; review reads that prose against the script. Every prompt call of the script has an allow rule: `tests/acceptance/test_allow_coverage.py` passes, and fails if the `scripts/allow.sh` rule is removed.
- [ ] (respec 1) A repo whose `REPO.md` lacks `hubFiles` works (empty list); the migration adds the field and bumps `stateVersion`, and a migration test follows `tests/acceptance/test_pass_driver_migration.py`. No test pins the template `stateVersion` to a literal: the pass-driver migration test asserts it equals the highest migration number, and the suite passes after the bump.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: "existing tests keep their assertions" missed the literal `stateVersion: 12` pin in `tests/acceptance/test_pass_driver_migration.py`, and the `hubFiles` syntax and parser were unstated.
- Changed: Scope states the `hubFiles: []` syntax (as `criticalPaths`) and reuse of a generalized `read_critical_paths`; the stateVersion pin becomes the highest-migration rule; criteria for `hubFiles` parsing, the pin, and `test_allow_coverage.py` added.
- No branch work exists yet.

## Rework 1 - 2026-11-29 (review)

Source: reports/ENG-199-review-6.md; passed tips: none; bounced tip: 0355f78e1b117b327897b2c1db7cf8a6176f5c62

### Findings

- docs/guide.md:146 wording; test_hub_files_migration.py:56 and test_ticket_deps.py:78 lack failing mutation or base-run records.

### Required fixes

- [x] docs/guide.md:146 - (text) Replace the `SA` row's middle cell with exactly: "`pipelines/standalone.md` and `pipelines/docs.md`: `agents/ticket.md` writes the ticket; the manager then runs `ticket-deps.py`, which adds to its `Depends on` every row not `integrated`, `superseded`, or `discarded` (ticket Scope, or the open PR's files) that shares a file with it, except `REPO.md` `hubFiles`, whose conflicts are left to the rebase agent; the row's `dependsOn` is that field". Leave the tools column as it is.
- [x] tests/acceptance/test_hub_files_migration.py:56 - In the `mutate-ENG-199` scratch, change `migrations/013-hub-files.sh:53` to `lines[end:end] = ["hubFiles: none\n"] + FIELD[1:]` and record the failure at hub:56 (line 2 changes from `hubFiles: []` to `hubFiles: none`). Restate every `hub:` row of the Mutation checks table at the current line numbers (44, 49, 50, 54-57, 63, 65, 70, 74, 78, 82, 85, 86, 91, 92), each with a failing `file:line` on its own item.
- [x] tests/acceptance/test_ticket_deps.py:78 - Run `test_a_row_whose_ticket_scope_shares_a_file_is_added` at base `bb628173` (the branch's test file copied into a scratch) and record the result. Add the base-behavior mutation: `scripts/ticket-deps.py` `main` (line 84) returns 0 at once, leaving the ticket untouched. Record that it fails at td:78 (field `ENG-1` before, `none` after).
