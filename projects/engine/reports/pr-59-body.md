## Summary
Tech-lead and rebase now edit a PR's body and base through the REST endpoint (`gh api --hostname <host> -X PATCH repos/<repo>/pulls/<n>`) instead of `gh pr edit`, which fails on gh versions that query classic Projects and left PRs with no body or a stale base or footer. The body is sent from a file (`-F body=@<file>`) and the base as a raw string (`-f base=<parent>`). Rebase now reads the current body with `gh pr view <n> --json body --jq .body` before replacing only the stack-footer block. Non-goals: `gh pr create`, `gh pr view` elsewhere, `gh pr ready`, merge paths, and a `gh pr edit` first-then-fallback chain.

## Merge risk
**low** - agent prompt text and a changelog line only; no public surface or `criticalPaths` symbol, and a revert fully undoes it.

## Review focus
No hotspots: prompt-text change in two agent files that now name the same command form; nothing executable changes.

## Preview checks
- [ ] On a throwaway PR, run `gh api --hostname github.com -X PATCH repos/<repo>/pulls/<n> -F body=@<file>` with a file containing quotes, backticks, and newlines; the PR body shows them intact.
- [ ] On the same PR, run the PATCH with `-f base=<other branch>`; only the base changes and the body is untouched.
- [ ] Run `gh pr view <n> --json body --jq .body`; it prints the raw body text with no JSON envelope.

## Reviewer guide
Reviewable change: +11/-5 LoC (agent prompts and changelog; no generated or test files)
- [`agents/rebase.md`](https://github.com/NicholasKChoi/code-factory/pull/59/files#diff-5ec30cda98b2db1bfb8353abc143f65bdb57e852820375069c7274287408962c) - Bookkeeping steps 1 and 2: base fix and footer update use the PATCH form; the footer step reads the current body first. Verify `-f` for base and `-F` for body.
- [`agents/tech-lead.md`](https://github.com/NicholasKChoi/code-factory/pull/59/files#diff-f74435267dcf7b4f076f31a19aa7799ca60fc19347618c4ad0f33684e5453ddb) - the step that sets every PR body uses the same PATCH form. Verify the whole-body rewrite and stack footer rules are unchanged.

## Invariants and scope
Invariants touched: none. No path opens, readies, or merges a PR differently. No other agent, command, pipeline, or reference restates `gh pr edit`.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #59
