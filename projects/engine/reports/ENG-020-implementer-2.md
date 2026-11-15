# ENG-020 implementer-2 (rework 1)

- Branch eng-020-pr-edit-api-fallback, tip 01d0d2184a18a3a26e05bf526addb7471f8182db
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-020-pr-edit-api-fallback

## Files
- agents/rebase.md: Bookkeeping step 2 now reads the body with `gh pr view <n> --json body --jq .body`, replaces the marker-to-end block (appends if the marker is missing), writes the temp file, PATCHes with `-F body=@<file>`; rewrapped at 100 columns.
- CHANGELOG.md: Unreleased line uses `--json body --jq .body`.

## Required fixes
Both ticked in substance (ticket file not edited): jq read form, rewrap.

## Checks
Prompt-text only; no code, no tests, no codegen/build/lint. Lines over 100 columns left in rebase.md are pre-existing (frontmatter, gh pr list, checkout.sh).
Doc claims: rebase.md step 2 text above (matches the command form in tech-lead.md).
Invariants: both agents name the same PATCH form.
Out-of-scope: none.

Status: needs_review
