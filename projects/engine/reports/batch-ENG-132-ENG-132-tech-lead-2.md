# Tech-lead: batch ENG-132-ENG-132

**Decision: PRs opened (no blockers, no untested hotspots)**

## Opened PRs (bottom to top)

- ENG-132: https://github.com/NicholasKChoi/code-factory/pull/193, base `main`, **new**, branch `eng-132-tech-lead-sonnet-simplify-high-only`, pushed head `debb34920a13eb70378717622b0c05fcba098d61`. Draft. Title set by `pr.sh create`; body set by `pr.sh body` ("body #193 rewritten").

  ## Merge risk
  **medium** - changes a public surface (the `allow.sh` base rule set and the manager's Batch gate behavior); no `criticalPaths` symbol, backward-compatible, and a revert undoes it

  ## Review focus
  No hotspots: the whole decision lives in `scripts/batch-risk.sh`, and `test_batch_risk.py` pins it row by row (high at the bottom, middle, and top, standard and low mixes, unknown words, malformed calls). The manage.md prose only passes the script's lines through, and `test_allow_coverage.py` fails if the new call has no allow rule.

## What I reviewed

- Range: `b393358..debb349` (merge-base with origin/main = origin/main tip b393358), one commit.
- Files (10): CHANGELOG.md, README.md, commands/init.md, commands/manage.md, commands/upgrade.md, docs/guide.md, scripts/allow.sh, scripts/batch-risk.sh (new), scripts/simplify-proof.sh (header only), tests/acceptance/test_batch_risk.py (new).
- LoC: +169/-16 total; reviewable +94/-16 (the 75-line acceptance test excluded).
- Single-member stack on `main`; the stack check passes. No existing PR for the branch.
- Ran `test_batch_risk.py` (3 tests OK) and `test_allow_coverage.py` (15 tests OK) in the scratch.

## Flag review

- Invariants: Rules agree across agents. I grepped agents/commands/pipelines/references/docs/README for tech-lead's model and simplify's risk skip, and every statement agrees with the new rules (pipelines/docs.md's "simplify skip (docs only)" is a separate docs-pipeline rule and still holds). Merging stays gated: the script only prints decisions. Plugin paths stay portable: the prompts call the script only as `${CLAUDE_PLUGIN_ROOT}/scripts/batch-risk.sh`.
- Irreversibility: none. There is no REPO.md field or state format change, so no migration is needed.
- Security: one narrow allow rule for a script that reads no file and calls nothing.
- No concurrency, no contract break for an existing consumer, no open question answered (PROJECT.md has none). No criticalPaths touched.
- Fail-closed behavior: an unknown or empty risk word counts as `high`. An odd count, which an omitted empty risk would cause, exits 2, and the manager then falls back to all `high`.

## Non-blocking notes

- The planned downgrade of tech-lead from opus to sonnet for `standard` batches, and of simplify for `standard` members, is the design's intent (design/M3.md C6), not a defect. The PR body carries the ticket's unverified assumption as a Preview check: the per-launch `sonnet` must override tech-lead's frontmatter `opus`.

## Manager actions

- Record ENG-132: pr #193, headSha `debb34920a13eb70378717622b0c05fcba098d61`, status `in_review`; start babysitting at #193 if `babysit` is true.
