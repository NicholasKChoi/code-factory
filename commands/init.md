---
description: Set up code-factory for the current repo - create the state worktree and draft REPO.md from the repo's own build, CI, lint, and style files.
argument-hint: "[state-dir]"
---

# code-factory: init

Set up the factory for the git repo you are in. Run from the repo's main checkout or any worktree.

## 1. Locate and create state

```bash
FACTORY_DIR=${ARGUMENTS:-$(bash "${CLAUDE_PLUGIN_ROOT}/scripts/locate.sh")}
bash "${CLAUDE_PLUGIN_ROOT}/scripts/init-state.sh" "$FACTORY_DIR"
```

Arguments: `$ARGUMENTS`. If a state dir was given and it is not the default, tell the user that other
sessions find it only through `CODE_FACTORY_DIR` or `.claude/code-factory.json`
(`{"stateDir": "<path>"}`, relative to the repo root), and offer to write that file.

If `$FACTORY_DIR/REPO.md` already exists, show its frontmatter and ask whether to re-derive it. Stop if
not.

## 2. Draft REPO.md

Start from `${CLAUDE_PLUGIN_ROOT}/templates/REPO.md`. Fill each field from evidence in the repo, not
guesses. Delegate the exploration to an Explore agent and have it return only the values and the file
each came from:

- `host`, `repo`, `baseBranch`: `gh repo view --json nameWithOwner,defaultBranchRef,url`.
- `commands`: Makefile, package.json scripts, justfile, Taskfile, and what CI workflows actually run for
  build, lint, unit tests, codegen, and any integration or acceptance suite. Prefer the command CI runs.
- `acceptanceHarness`: where integration-style tests live and what they boot (API server, database,
  HTTP server).
- `reviewBot`: the config or rule file the PR bot reads, whether a local review CLI is installed
  (`command -v`, then its `--help`), and the bot's comment login from a few recent merged PRs.
- `styleSources`: AGENTS.md, CLAUDE.md, CONTRIBUTING.md, REVIEW.md, `.cursor/rules/`, linter configs,
  docs those files link to.
- `criticalPaths`: anything the repo's own docs call production-critical.
- CI behavior: required checks, typical CI duration, and flake notes if the repo documents any.
- `babysit`: ask the user whether the factory should watch CI on the PRs it opens. Default true when
  CI runs GitHub Actions, false when there are no Actions workflows.
- `stacking`: `gh-stack` if `gh extension list` shows `github/gh-stack` and the user confirms stacked
  PRs are enabled for the repo; otherwise `footer`. Offer `gh extension install github/gh-stack`.
- Stack: languages and frameworks (from go.mod, package.json, pyproject.toml, Cargo.toml, pom.xml, and
  the like) and the runtime model of the main code (HTTP service, CLI, library, background workers,
  event consumers, reconcilers or control loops, UI, data pipelines), each with the paths it covers.
- Recurring review findings: correctness and lifecycle issues human reviewers or the PR bot raised on
  recent merged PRs (`gh pr list --state merged --limit 20`, then their review comments).

From the stack and recurring findings, draft the `## Review checklist` section of REPO.md: five to
fifteen bullets, each naming a concrete failure for this stack and the paths it applies to (for
example, for a Go service: "goroutine started in a handler with no cancellation path"; for a React
app: "effect that subscribes without a cleanup return"). Prefer failures the repo has actually shipped
or been flagged for. Do not repeat the generic checks in `agents/review.md` section 5 or rules
the linter already enforces.

Write `$FACTORY_DIR/REPO.md` and `$FACTORY_DIR/LESSONS.md` (heading only: `# Repo lessons`). Show the
user the frontmatter with the source of each value, the review checklist with the evidence behind each
item, and every field left empty. Ask them to
confirm or correct before continuing.

## 3. Verify

Run `commands.lint` and `commands.unit` once from the main checkout if the user agrees (they can be
slow). If `reviewBot.cli` is set, run it once with `--help` or on an empty range to confirm it is
authenticated. Report what ran.

## 4. Commit

```bash
git -C "$FACTORY_DIR" add -A && git -C "$FACTORY_DIR" commit -m "code-factory: init repo profile"
```

Push the state branch if `pushState` is true. Then point the user at `/code-factory:new-project`.
