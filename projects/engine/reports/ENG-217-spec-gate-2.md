# ENG-217 spec gate (report 2)

ticket-lint at origin/main: no errors, no warnings.

Checks against origin/main:
- Grounded scope: `agents/review.md` Bar (line 185, "Unsure means a non-blocking note" at 187), `agents/implementer.md` Implement bullet (line 55) and Report back bullet "Out-of-scope findings." (line 174) all exist with the quoted wording.
- Criteria: all three prose criteria target agent prompt text no test can run, so reviewer confirmation is allowed. The last two are about no test or script changes. No wording is pinned from current code.
- Rule statements: grep of `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` finds `common.md:329`, `manage.md:407` and `manage.md:778`, `agents/docs.md:70`, `discovery.md` and `designer.md` mentions. None contradicts the new boundary; the ticket's list matches. `tech-lead.md` has no out-of-scope rule on code the diff adds. No other review.md statement conflicts, since review.md has a "Always blocking as a `correctness` finding" precedent for the same pattern.
- Dependencies: ENG-213 (needs_review, edits the same sections) and ENG-214 are declared. The edits are prose, so a rebase-level conflict with ENG-213 is the only risk.
- Risk standard, no `criticalPaths` symbol, no Review-focus hotspots needed. No exception clause added. No unverified assumptions.

## Notes
- Type Chore: the change alters which review findings block, which is agent behavior, not owner-rendered output, and the ticket says so in Context. Acceptable; if the owner reads it as new behavior, Feature standalone would need planning into a milestone.
- ENG-213 is not yet integrated. The implementer should read its branch tip for the Bar and Report back text before editing.

## Verdict
verdict: READY
