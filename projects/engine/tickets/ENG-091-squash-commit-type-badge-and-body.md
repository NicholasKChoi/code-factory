# ENG-091: squash and merge commits carry a type badge and a context body

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents (Paths match `commands/**`, `agents/**`; the PR title and merge-message rules are stated in both manage.md and tech-lead.md); Merging stays gated (Paths match `commands/manage.md`, `agents/**`; the change only adds arguments to the merge Auto-merge already runs, no new merge path)
- **Unverified assumptions**: `gh pr merge` accepts `--subject` and `--body-file` together with `--squash` or `--merge`, and rejects them with `--rebase`; `--match-head-commit` and `--admin` still apply alongside them. With `--subject` set, GitHub uses that subject as given and appends no ` (#<n>)` of its own; with `--body-file` set, the file replaces GitHub's default body, so no co-author trailer is added unless the file holds one. `gh api -X PATCH repos/<repo>/pulls/<n>` accepts `-F title=...` in the same call as `-F body=@<file>`. Unit tests cannot run `gh`, so these are only observable in a real auto-merge and a real update batch
- **LOC estimate**: 40 (prose in `commands/manage.md` Auto-merge and `agents/tech-lead.md` steps 4-5)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #86; discovery report `.claude/code-factory/discovery/standalone-2026-11-17-5.md`

## Context

Chore: no behavior the owner sees in the product changes; the factory's own commit messages on the base branch gain a subject prefix and a body.

The change is prose only. `commands/manage.md` Auto-merge runs `gh pr merge <n> --<method> --match-head-commit <pin>` with no `--subject` or `--body-file`, so GitHub's default squash commit is the PR title plus ` (#<n>)` and a co-author line, and the context in the PR body (Summary, Merge risk) never reaches `git log` (issue evidence: a docs-only fix landed as a one-line commit with no stated reason). `agents/tech-lead.md` step 4 opens PRs with `gh pr create --draft --base ... --head ...` and says nothing about the title, and step 5 PATCHes only `body`, so there is no type prefix to carry and nothing rewrites a title on update. No unit test can run a prompt, hence the prose-only criterion below.

Shipped-artifact hygiene (`references/common.md`) forbids ticket ids, milestone ids, and pointers into factory files in commit messages, and says "Never put a PR number like `#123` in a commit message"; `commands/manage.md` Commits says the same for state commits. The PR body's issue line (`Fixes #<n>` / `Refs #<n>`, tech-lead.md PR body) is for the PR only. Owner decisions for this ticket: the commit body carries no ticket ids, and the squash subject carries no ` (#<n>)` suffix; the common.md rule stays as it is, with no exception. Issue #86 proposed both (the suffix and an optional id relaxation); this ticket does neither. Because `--subject` replaces GitHub's default subject, passing the bare title also removes the ` (#<n>)` GitHub appends today.

Issue #86 asks for the `Merge risk:` and `Pipeline:` lines; both are kept. A risk tier and a pipeline kind are facts about the change, not process history, and neither carries an id (the issue's `milestone M<n>` form does; the milestone id is dropped).

Issue #86's proposals 3 (a hidden suggested-message block for hand merges) and 4 (`autoMerge.commitStyle`, which needs a migration and `stateVersion` bump) are not in this ticket.

## Scope

- `agents/tech-lead.md` step 4 (`gh pr create`): the PR title starts with a type badge from the ticket's `Type`: Feature `feat:`, Bug `fix:`, Chore `chore:`, Docs `docs:`. A PR whose tickets differ in type uses the highest (feat > fix > chore > docs). The title, like the body, carries no ticket id, milestone id, or `#<n>`.
- `agents/tech-lead.md` step 5: for an update task, the same PATCH that rewrites the body also rewrites the title by the step 4 rule (add `-F title=...` to that call), so a type change in the PR's tickets reaches the title; a new task's PATCH sets the body only, as today. A failed PATCH keeps today's stale-body handling; the title needs no separate save.
- `commands/manage.md` Auto-merge, the merge command line: with `autoMerge.method` `squash` or `merge`, add `--subject "<PR title>"` and `--body-file <file>` to the existing `gh pr merge` call, keeping `--match-head-commit <pin>` and `--admin` as today. The subject is the PR title exactly as read from the PR at merge time (`gh pr view <n> --json title`), with no ` (#<n>)` or other suffix. With `rebase`, pass neither, so per-commit messages are kept.
- Same section, the body file. The manager builds it from the PR body and the PR's tickets (graph rows and ticket files), in this order:
  - Summary: the first one or two non-empty lines of the PR body's `## Summary` section, skipping the issue line (`Fixes #<n>` / `Refs #<n>`) and any line holding a `#<digits>` reference.
  - `Source:`: the origin kind of each ticket's `Source`, in plain words, with every id, number, `#` reference, Q-number, and file path removed (examples: `GitHub issue #86` gives `GitHub issue`; a discovery report path gives `discovery report`; a design section gives `design`). A PR with several tickets lists each distinct kind once, comma-separated. The line is omitted when no kind is left.
  - `Merge risk:` the tier the tech-lead wrote in the PR body, the one the qualifying check already read.
  - `Pipeline:` derived from the PR's graph rows: `milestone` when any row's `milestone` cell is not `none`, else `docs` when every ticket's `Type` is Docs, else `standalone`. No milestone id.
  - The co-author trailer.
  The file contains no ticket id, milestone id, PR number, issue reference, or factory file path.
- Same section, where the body file lives: written with the Write tool under `$PROJECT_DIR/reports/` as a `pr-<n>` file (Reports naming in common.md), numbered with the same report counter script the stale-body files use, with a name the Stale PR body file pattern (`pr-<n>-stale-body-<k>.md`) does not match. It is deleted by removing that one path right after the merge call, whether the call succeeded or failed. The merge outcome, Head pin, Failed merge, and Decline line rules do not change.
- Same section: a PR whose title lacks the type badge still merges (the badge is a style rule, not a qualification condition); the subject is then the title as it is.
- Grep `commands/`, `agents/`, `pipelines/`, `references/`, `README.md` and `templates/` for other statements of the PR title, the merge command line, or what a commit message may hold (examples: the Batch gate step 5 summary, the `references/common.md` Shipped-artifact hygiene bullets, `commands/manage.md` Commits) and keep them consistent. The common.md no-PR-number rule is not edited or narrowed.
- `CHANGELOG.md` `## Unreleased`: one entry. No `REPO.md` field or state format changes, so no migration.

**Out of scope:** the hidden suggested-message block for hand merges; `autoMerge.commitStyle`; changing any Auto-merge qualification condition, Head pin, Failed merge, or Decline line rule; retitling already-open PRs outside an update batch; relaxing the commit-message hygiene rules.

## Diagrams

Prose change to two prompts, no new control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) Prose-only fix (no script or code a test can run). Rule: for a `squash` or `merge` auto-merge, the changed prose runs the existing `gh pr merge` call plus `--subject` set to the PR title read at merge time, unchanged, and `--body-file` holding the summary lines, `Source:` (when a kind survives), `Merge risk:`, `Pipeline:`, and the co-author trailer, in that order. Example input: a squash auto-merge of a PR titled `chore: trim drive log`, one Chore ticket with Milestone `none` and `Source` `GitHub issue #86`, whose body Summary ends with `Fixes #86`. The base prose (`commands/manage.md` Auto-merge at the base SHA) passes no subject or body for it; the changed prose must give a subject equal to the title with no ` (#<n>)`, a `Source:` line naming the GitHub issue kind with no `#86`, `Pipeline:` `standalone`, and no `Fixes #86` anywhere. The implementer's report quotes the base prose (file and base SHA) and the changed prose; review treats a missing or non-discriminating record as a `test` finding.
- [ ] Tech-lead's PR title rule gives the `feat:`/`fix:`/`chore:`/`docs:` prefix per ticket `Type`, and the highest type for a mixed batch.
- [ ] (respec 1) An update task's step 5 PATCH rewrites the title by the same rule in the same call as the body; a new task's title is set only at `gh pr create`.
- [ ] With `method` `rebase` the prose passes neither `--subject` nor `--body-file`; with `squash` or `merge` it passes both.
- [ ] The merge call keeps `--match-head-commit <pin>` and the `--admin` addition exactly as before; no qualification, pin, failed-merge, or decline rule changes meaning, and a PR without the badge still merges.
- [ ] (respec 1) Neither the subject nor the body file contains a ticket id, milestone id, PR number, issue reference (`#<n>`), or factory file path; a `Source` with nothing left after removing those omits the `Source:` line, and a multi-ticket PR lists each distinct source kind once.
- [ ] (respec 1) The prose states how each body line is derived: the summary lines from the PR body's `## Summary`, skipping the issue line; `Source:` from each ticket's `Source`; `Merge risk:` from the PR body; `Pipeline:` from the graph rows' milestone cells and the tickets' `Type`.
- [ ] (respec 1) The body file is written under `$PROJECT_DIR/reports/` with a `pr-<n>` name the stale-body pattern does not match, and is removed after the merge call on success and failure.
- [ ] (respec 1) `references/common.md`'s rule against PR numbers in commit messages is unchanged, and every other statement of the PR title, the merge command line, or commit-message content found by the grep agrees with the new rules.
- [ ] `commands.lint` passes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-17

- Underspecified: whether the squash subject may carry ` (#<n>)` against common.md's no-PR-number rule, how `Source:` drops ids and numbers, where `Pipeline:` and the summary lines come from, where the body file lives, and whether an update rewrites the title.
- Changed: owner answers folded in (no ticket ids in the body; no ` (#<n>)` in the subject, common.md unchanged); `Source:` keeps only the origin kind; `Pipeline:` derives from graph milestone cells and ticket Type; body file under `$PROJECT_DIR/reports/` as a `pr-<n>` file, removed after the call; update PATCH rewrites the title; `Merge risk:` kept per issue #86; criteria 1, 3, 6-9 restated as rules.
- Branch work: none exists (status `needs_spec` before implementation).
