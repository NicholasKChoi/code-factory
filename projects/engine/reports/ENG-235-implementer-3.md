# ENG-235 implementer report

- Branch: eng-235-babysitter-draft-pr-not-misread, tip bb702e7f97cdb51b8a25eee4b48ded3e78377a56
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-235-babysitter-draft-pr-not-misread
- Base: origin/main at 1da05795ef35a90a356678ee4543e69c98e4f237

## Files touched
- agents/babysitter.md: Tick step 1 reworded.

## Prose-only Bug
Scenario A (state OPEN, isDraft true, SHA equal, failed required check).

Base step 1 (agents/babysitter.md at 1da05795):
> 1. `gh pr checks <n>` and `gh pr view <n> --json state,isDraft,headRefOid`. Not open, not a draft, or a head SHA different from the expected one: report it and stop.

It names only `isDraft` among the fields, so a draft reads as a stop condition.

Changed step 1:
> 1. `gh pr checks <n>` and `gh pr view <n> --json state,isDraft,headRefOid`. A draft PR is the PR this agent watches: `state` is `OPEN`, `isDraft` is `true`, and `headRefOid` equals the expected SHA is the normal case, so go on to step 2. Stop and report only on one of these, each with its own text:
>   - `state` is not `OPEN`: "PR is <state>, not babysitting".
>   - `isDraft` is `false`: "PR is no longer a draft, not babysitting".
>   - `headRefOid` differs from the expected SHA: "head SHA changed to <sha>, expected <sha>".

Scenario A continues to step 2, then step 3, then step 4 (failed log, classify). Scenario B (isDraft false) stops with "no longer a draft". Closed/merged and SHA mismatch each stop with their own text. Every stop condition is a field value.

Other "draft" statements (frontmatter description "one open draft PR", "Never un-drafts") agree; no edit.

## Checks
No unit tests (prose only; CLAUDE.md bars wording tests). Mutation checks: none, no tests added. lint's allow-coverage unittest: 19 pass. Codegen and build: not set. No docs changed.

## Unverified assumptions
Already in the ticket (haiku babysitter's reading); no additions.

## Out-of-scope findings
none

## Verdict
verdict: needs_review
tip: bb702e7f97cdb51b8a25eee4b48ded3e78377a56
