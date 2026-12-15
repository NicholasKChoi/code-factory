# ENG-239 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-239-babysit-step1-stop-route.md

Folded in the three mechanical gaps from spec-gate-2:
1. Removed the 5-byte, offset, and never-raise rule from Scope and the LOC line. Scope and criterion 4 now require `test_manage_md_is_within_its_limit` to pass with `MANAGE_LIMIT` not edited.
2. The stop line uses the existing class `#<PR> babysit: <the report's text>`. No handoff item and no `issue:`.
3. Scope now edits the drive-line retirement statement for kind `ci` (by statement, not line number) to name the step-1 stop. A new `(respec 1)` criterion covers it, checked by review since it is prose.

Pattern search: the verdict list has one launch site, and the retirement statement is the only other list of how babysit ends. Added `## Re-spec 1`. Depends on is unchanged (ENG-238 and the others were already listed).

Lint: no errors. Two `review-only` warnings stand. Both criteria are on prose no test can run, which the template allows. The sibling-overlap warnings are gone because the dependencies are set.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-239-babysit-step1-stop-route.md
risk: standard
questions: 0
