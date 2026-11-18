# ENG-091: squash and merge commits carry a type badge and a context body

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents (Paths match `commands/**`, `agents/**`; the PR title and merge-message rules are stated in both manage.md and tech-lead.md); Merging stays gated (Paths match `commands/manage.md`, `agents/**`; the change only adds arguments to the merge Auto-merge already runs, no new merge path)
- **Unverified assumptions**: `gh pr merge` accepts `--subject` and `--body-file` together with `--squash` or `--merge`, and rejects them with `--rebase`; `--match-head-commit` and `--admin` still apply alongside them. Unit tests cannot run `gh`, so this is only observable in a real auto-merge
- **LOC estimate**: 30 (prose in `commands/manage.md` Auto-merge and `agents/tech-lead.md`)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #86; discovery report `.claude/code-factory/discovery/standalone-2026-11-17-5.md`

## Context

Chore: no behavior the owner sees in the product changes; the factory's own commit messages on the base branch gain a subject prefix and a body.

The change is prose only. `commands/manage.md` Auto-merge runs `gh pr merge <n> --<method> --match-head-commit <pin>` with no `--subject` or `--body-file`, so GitHub's default squash commit is the PR title plus a co-author line, and the context in the PR body (Summary, Merge risk) never reaches `git log` (issue evidence: a docs-only fix landed as a one-line commit with no stated reason). `agents/tech-lead.md` step 4 opens PRs with `gh pr create --draft --base ... --head ...` and says nothing about the title, so there is no type prefix to carry. No unit test can run a prompt, hence the prose-only criterion below.

Shipped-artifact hygiene (`references/common.md`) forbids ticket ids and PR numbers in commit messages and says the PR body's issue line (`Fixes #<n>` / `Refs #<n>`) never goes in a commit message. Issue #86 proposes relaxing the id rule; that is an owner decision (Open questions). Until answered, the body carries none.

Issue #86's proposals 3 (a hidden suggested-message block for hand merges) and 4 (`autoMerge.commitStyle`, which needs a migration and `stateVersion` bump) are not in this ticket.

## Scope

- `agents/tech-lead.md` step 4 (`gh pr create`): the PR title starts with a type badge from the ticket's `Type`: Feature `feat:`, Bug `fix:`, Chore `chore:`, Docs `docs:`. A PR whose tickets differ in type uses the highest (feat > fix > chore > docs). An update task keeps its PR; state whether the title is rewritten on update when the type changes (the body is already regenerated whole on update).
- `commands/manage.md` Auto-merge, the merge command line: with `autoMerge.method` `squash` or `merge`, add `--subject "<PR title> (#<n>)"` and `--body-file <file>` to the existing `gh pr merge` call, keeping `--match-head-commit <pin>` and `--admin` as today. With `rebase`, pass neither, so per-commit messages are kept. The PR title is read from the PR at merge time, not remembered.
- Same section: the body file is built by the manager from the PR body and ticket, with these parts: one or two lines taken from the PR's `## Summary` (what and why; never the issue line), a `Source:` line from the ticket's `Source` with no ticket ids and no PR numbers, a `Merge risk:` line with the tech-lead tier the qualifying check already read, a `Pipeline:` line (milestone, standalone, or docs), and the co-author trailer. Say where the body file lives and that it is deleted after the merge call, whether the call succeeded or failed; the merge outcome, pin, Failed merge, and Decline line rules do not change.
- Same section: a PR whose title lacks the type badge still merges (the badge is a style rule, not a qualification condition); the subject is then the title as it is.
- Grep `commands/`, `agents/`, `pipelines/`, `references/`, `README.md` and `templates/` for other statements of the PR title or the merge command line (examples: the Batch gate step 5 summary, the `references/common.md` shipped-artifact hygiene bullets about commit messages) and keep them consistent.
- `CHANGELOG.md` `## Unreleased`: one entry. No `REPO.md` field or state format changes, so no migration.

**Out of scope:** the hidden suggested-message block for hand merges; `autoMerge.commitStyle`; changing any Auto-merge qualification condition, Head pin, Failed merge, or Decline line rule; retitling already-open PRs.

## Diagrams

Prose change to two prompts, no new control loop; no diagram required.

## Acceptance criteria

- [ ] Prose-only fix (no script or code a test can run). Scenario: a squash auto-merge of PR #12 titled `chore: trim drive log` whose ticket `Source` is `GitHub issue #86` and whose body Summary ends with `Fixes #86`. The base prose (Auto-merge at the base SHA, `commands/manage.md`) runs `gh pr merge 12 --squash --match-head-commit <pin>` with no subject or body; the corrected prose must run it with `--subject "chore: trim drive log (#12)"` and a body file holding the summary lines, `Source:`, `Merge risk:`, `Pipeline:`, and the co-author trailer, and not `Fixes #86`. The implementer's report quotes the base prose (file and base SHA) and the changed prose; review treats a missing or non-discriminating record as a `test` finding.
- [ ] Tech-lead's PR title rule gives the `feat:`/`fix:`/`chore:`/`docs:` prefix per ticket `Type`, and the highest type for a mixed batch.
- [ ] With `method` `rebase` the prose passes neither `--subject` nor `--body-file`; with `squash` or `merge` it passes both.
- [ ] The merge call keeps `--match-head-commit <pin>` and the `--admin` addition exactly as before; no qualification, pin, failed-merge, or decline rule changes meaning, and a PR without the badge still merges.
- [ ] The body file never contains a ticket id, a PR number other than the subject's `(#<n>)`, or the issue line, and is deleted after the merge call on success and failure.
- [ ] Every other statement of the PR title or the merge command line found by the grep agrees with the new rules.
- [ ] `commands.lint` passes.
- [ ] No INVARIANTS.md regressions

## Open questions

- owner: Issue #86 allows relaxing the no-ticket-ids rule for squash commits if ids help. Keep the commit body free of ticket ids (the default this ticket writes), or allow the ticket id in `Source:`?
