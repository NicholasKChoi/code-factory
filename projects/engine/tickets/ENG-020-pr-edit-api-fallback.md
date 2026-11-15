# ENG-020: Edit PR bodies and bases through the REST API instead of `gh pr edit`

- **Type**: Bug
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: Rules agree across agents (Paths `agents/**`); Merging stays gated (Paths `agents/**`)
- **Unverified assumptions**: `PATCH repos/<repo>/pulls/<n>` accepts `body` and `base` fields and changes only the fields sent; `gh api -F body=@<file>` sends the file's contents as the string field `body`; `gh api --hostname <host>` targets the `REPO.md` host
- **LOC estimate**: ~10 (`agents/tech-lead.md` step that sets PR bodies, `agents/rebase.md` Bookkeeping steps 1 and 2; prompt text only), plus a CHANGELOG line
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item: `gh pr edit` fails on this gh version (classic Projects GraphQL deprecation); agents that edit PR bodies need a `gh api -X PATCH repos/<owner>/<repo>/pulls/<n>` fallback (tech-lead agent). Seen on #35 and #36. Engine issue: #43.

## Context

`gh pr edit` reads the PR through a GraphQL query that includes classic Projects, which GitHub has deprecated, so on the installed gh version it errors and the body or base is never updated. A tech-lead that cannot set the body leaves a draft PR with no summary, merge risk, or stack footer; a rebase agent that cannot run it leaves a stale base or footer after a cascade.

### Cause

Two agent prompts instruct `gh pr edit`: `agents/tech-lead.md` (the step "Set every body with `gh pr edit <n> --body-file <file>`") and `agents/rebase.md` Bookkeeping (`gh pr edit <n> --base <parent>` and `gh pr edit <n> --body-file`). A grep at `origin/main` of `pr edit`, `body-file`, and `pulls/` over `agents/`, `commands/`, `pipelines/`, `references/`, and `scripts/` finds no other PR-editing command; `scripts/pr-comments.sh` only reads through `gh api`. Nothing caught it because agent prompts have no tests; it shows only against a live PR. `gh pr create` and `gh pr view` are not reported as failing and stay as they are.

## Scope

- `agents/tech-lead.md`, the step that sets every PR body: replace `gh pr edit <n> --body-file <file>` with the REST call `gh api --hostname <host> -X PATCH repos/<repo>/pulls/<n> -F body=@<file>`, with host and repo from `REPO.md`. Keep the rest of the step (whole-body rewrite on an update, the stack footer).
- `agents/rebase.md`, Bookkeeping: do the same for the footer body update, and replace `gh pr edit <n> --base <parent>` with the same PATCH sending the `base` field as a raw string with `-f base=<parent>`, not `-F` (`-F` type-converts values such as `true` or a numeric branch name); the body keeps `-F body=@<file>`. A footer update still replaces only the block from the stack marker to the end of the body, so the agent reads the current body (`gh pr view <n> --json body`) before writing the temp file. That read is new text: `rebase.md` does not read the body today. The implementer notes this in the report.
- Docs: no README, command, pipeline, or reference restates these commands (grep found none); `agents/` is the only place to fix. Add a CHANGELOG line under `## Unreleased`.
- Keep the two agents agreeing: both name the same command form, per the Rules agree across agents invariant.

**Out of scope:** `gh pr create`, `gh pr view`, `gh pr ready`, and merge paths; a fallback chain that tries `gh pr edit` first; changing the gh version requirement; adding a test harness for agent prompts.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/tech-lead.md` sets a PR body with a `gh api` PATCH to the pull request endpoint, using the host and repo from `REPO.md`, and not with `gh pr edit`.
- [ ] `agents/rebase.md` changes a PR's base (sent with `-f base=<parent>`, not `-F`) and its stack footer with the same `gh api` PATCH form, and the footer update still replaces only the marker-to-end block of the existing body. (respec 1)
- [ ] No file under `agents/`, `commands/`, `pipelines/`, or `references/` instructs `gh pr edit` (a doc-wording search scoped to those paths; it matches `agents/tech-lead.md` and `agents/rebase.md` today).
- [ ] The body is passed as a file (not inline), so a body with quotes, backticks, or newlines is sent intact.
- [ ] `CHANGELOG.md` has an `## Unreleased` line for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: how `base` is sent, and that the body read in `rebase.md` is new text (spec gate 1 notes).
- Changed: Scope and the rebase criterion send `base` with `-f`, and Scope flags the `gh pr view <n> --json body` read as new.
- Standing: no branch work exists; the ticket is otherwise unchanged.

## Rework 1 - 2026-11-15 (review, text)

### Findings
- agents/rebase.md:52-53 (text): `gh pr view <n> --json body` prints a JSON envelope; the PR body would become that blob.
- agents/rebase.md:54 (text): line is ~130 columns; the file wraps at 100.

### Required fixes
- [ ] (text) Read the body with `gh pr view <n> --json body --jq .body`, replace the marker-to-end block, write to the temp file, then PATCH with -F body=@<file>. Update the CHANGELOG line to the same form.
- [ ] (text) Rewrap the long line at 100 columns.
