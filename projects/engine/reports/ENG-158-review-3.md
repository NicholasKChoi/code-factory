# ENG-158 review 3

Verdict: APPROVE. Branch eng-158-guide-gates-tree-record, tip 511c39b4a6afe0b04d32b6aafc5fdfd53a898778. Docs ticket, full review.

## Blocking findings
None.

## Acceptance criteria
1. PASS. The GATES row in docs/guide.md:148 now reads "`tree-record.sh` (implementer and acceptance-test: prints the work tree's uncommitted status and a content hash, taken before and after a mutation check so the two compare)". This matches the header of scripts/tree-record.sh: the `git status --porcelain` listing plus a final `hash` line over the tracked diff and untracked contents, taken before and after a mutation check so the two compare. agents/implementer.md:152 and agents/acceptance-test.md:97 call it; agents/review.md does not, so the attribution is correct.
2. PASS. Every script in the row (checkout.sh, ticket-lint.py, code-repo.sh, tree-record.sh, run.sh, serve.sh) exists under scripts/. Scripts the four gate agents name (checkout, code-repo, run, serve, ticket-lint) are all in the row. Grep found no other `scripts/*.sh` or `scripts/*.py` name in those four files.
3. PASS. `git diff --stat` shows only docs/guide.md, 1 line changed.
4. PASS. The diff touches no invariant paths and the guard files are unedited.

## Doc claims
All parts of the added sentence are true against scripts/tree-record.sh and the two caller lines. The paragraph below the table makes no closed-list claim for the row.

## Other checks
- Chore, bug, and test checks do not apply (Docs ticket). Lint does not cover docs. No review bot step was run for a docs change.
- No UI changes, so no inspection.

## Non-blocking notes
- CHANGELOG.md `## Unreleased` has no entry for this change. CLAUDE.md asks for one per change. The ticket scoped the work to one doc, so the manager may add it.

## Coverage
Reviewed docs/guide.md (diff and surrounding table), scripts/tree-record.sh, and agents/{spec-gate,implementer,review,acceptance-test}.md script references. Nothing was left unreviewed.
