# ENG-192 spec-gate (round 4)

ticket-lint exited 0 with no output. The round-2 gaps are closed: review's handling of acceptance-test commits, the heading and column order, and the no-table, `none.` and `gap: reason` cases. Scope files exist at origin/main. Risk `standard` holds. I searched `agents/`, `commands/`, `references/`, `docs/` and `scripts/` for `mutation-items` and `Mutation checks`. The only statements that need editing are the ones Scope names (`agents/implementer.md:72` and `:147`, `agents/review.md:101`, `docs/guide.md:149`). `scripts/allow.sh` only lists the script.

## Notes

- Review compares against the newest implementer report, while the row check reads every implementer report. This is consistent only because each report's hash covers the whole range. It is worth one sentence in review.md.

## Spec gaps

- Scope (`scripts/mutation-items.sh` hash) and criterion 2 - The hash is defined as the content of the diff against the merge-base plus the path and content of untracked test files. The implementer runs the script before committing, when a new test file is still untracked. Review runs it later on the committed range, where the same file is diff text. A hash built from raw diff text plus untracked content therefore differs for identical test-file state, and the same applies to staged versus committed changes and to `index` header lines. Review would raise "stale record" on honest records, and an implementer would have to guess a normalization. Proposed fix: define the hash over the final state, not the diff text. Hash the sorted (path, work-tree content) of every test file that differs from the merge-base, with deletions included. Add a criterion that the hash is equal before and after committing the same test-file state (uncommitted, untracked file versus committed), and keep the existing differs and equal cases. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
