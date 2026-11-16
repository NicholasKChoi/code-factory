# ENG-043 review 1

Verdict: APPROVE

Branch eng-043-stackmarker-source, tip 375ad21. Diff against origin/main touches three files: CHANGELOG.md, agents/rebase.md (Bookkeeping step 2), agents/tech-lead.md (step 6). The scratch checkout review-eng-043-stackmarker-source was used for the review.

## Blocking findings
None.

## Acceptance criteria
- tech-lead names the marker as PROJECT.md `stackMarker`: pass (agents/tech-lead.md:125-126).
- rebase names PROJECT.md `stackMarker`, reads it from `$PROJECT_DIR/PROJECT.md`, and no text calls it a REPO.md value: pass (agents/rebase.md:51-53). A grep of agents/ and commands/ finds REPO.md only in the negative statements ("REPO.md has no such field").
- common.md and rebase do not contradict: pass. The common.md table row (line 31) skips PROJECT.md as a profile load for rebase. Rebase reads one named field for one step and says explicitly that common.md skips the rest. commands/manage.md line 466 and the launch text carry no PROJECT.md claim for rebase. Rebase's checkout.sh call already uses `$PROJECT_DIR`, so it is launched with it.
- Wording only: pass. No scripts, templates, or REPO.md/PROJECT.md fields changed. The template default `cf-stack` is unchanged (templates/PROJECT.md:11).
- No INVARIANTS.md regressions: pass. "Rules agree across agents" holds. tech-lead and rebase now say the same thing, and common.md is consistent.

## Chore check
No owner-visible behavior change. No pre-existing test assertions changed, and no tests are in the diff.

## Invariants touched
Rules agree across agents (agents/**): holds.

## Linter
`commands.lint` covers scripts, migrations, bot, and tests only. The diff touches none of them. I did not run it.

## Bot
REPO.md has no `reviewBot` block, so this section is skipped.

## Conventions
CHANGELOG entry is under `## Unreleased`, as CLAUDE.md requires. The wording carries no ticket ids or process history.

## Non-blocking notes
- agents/rebase.md:53 is 113 characters, longer than the wrapped lines around it (nearby lines run to about 100). Cosmetic only; the repo already has lines of 110 to 125 characters in these files.
- The rebase wording "common.md skips the rest of PROJECT.md for rebase" is accurate today. It would go stale if the common.md table row changes.

## Coverage
Reviewed the full diff, the common.md profile table, the commands/manage.md rebase references, and a grep of agents/, commands/, references/, and templates/ for stackMarker. No UI; no tests run.
