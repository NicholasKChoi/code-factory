## Summary
Issues that become tickets stayed open after their fix merged: no PR body carried a closing reference, and the issue number did not reliably reach the ticket. Now a ticket's `Source` carries the issue as `GitHub issue #<n>` (ticket agent guidance and a comment under `Source` in the ticket template), and tech-lead writes the issue line as the last line of a PR's `## Summary`. Across every ticket naming the same issue, the one no other depends on (directly or through a chain, highest id on a tie) gets `Fixes #<n>`; the rest get `Refs #<n>`, which links without closing. Only the exact form `GitHub issue #<n>` counts; `PR #30` or `GitHub #46` in `Source` does not. The line never goes in a commit message. Non-goals: closing issues by script after merge, issues in other repos, rewriting bodies of already-merged PRs, changes to `ticket-lint.py`.
Fixes #46

## Merge risk
**low** - prompt and template-comment text only; no public surface, no `criticalPaths` entry, and a revert fully undoes it.

## Review focus
No hotspots: prompt text with no script reader; a wrong issue line closes or leaves open a GitHub issue, which a human reopens or closes by hand.

## Preview checks
- [ ] Merge a PR targeting `main` whose body has `Fixes #<n>` for an issue in this repo; the issue closes on merge.
- [ ] Merge a stacked PR opened against its dependency branch and retargeted to `main` after the base PR merged, its body carrying `Fixes #<n>`; the issue closes when it merges.
- [ ] Open a PR whose body has `Refs #<n>`; the issue shows the PR link and stays open after merge.

## Reviewer guide
Reviewable change: +19/-0 LoC (CHANGELOG +4 excluded; no tests, prompt text only)
- [`agents/tech-lead.md`](https://github.com/NicholasKChoi/code-factory/pull/65/files#diff-f74435267dcf7b4f076f31a19aa7799ca60fc19347618c4ad0f33684e5453ddb) - the issue-line rule and its slot in the PR body template. Verify the matching form, the dependency rule (chains through tickets that name no issue), the highest-id tiebreak, and that update bodies regenerate the line.
- [`agents/ticket.md`](https://github.com/NicholasKChoi/code-factory/pull/65/files#diff-853558b34c15d3ff0d25acc4dfc72dec873034e1e02b284a0954278884de782e) - the ticket agent writes `GitHub issue #<n>` into `Source`, also when `Source` holds an RCA path.
- [`templates/ticket.md`](https://github.com/NicholasKChoi/code-factory/pull/65/files#diff-9238571cf5e04c74afd9a1905dd9847b0e80c2f619afcede589664f77c0dc898) - a guidance comment under `Source`; `ticket-lint.py` blanks comments, so the template and existing tickets still lint clean.

Greps run for other statements of the PR body or `Source` (none contradicts the rule): `grep -rn -i "pr body\|--body\|Source\*\*\|Fixes #\|Closes #"` and `grep -rn "Source"` over `agents/`, `commands/`, `pipelines/`, `references/`, `templates/`, `scripts/`. The rebase agent rewrites only the stack footer, and the auto-merge step reads only the merge-risk line, so neither touches the issue line.

## Invariants and scope
Invariants touched: none. No ticket header field is added or renamed, so no state migration; no script reads the new text.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #65
