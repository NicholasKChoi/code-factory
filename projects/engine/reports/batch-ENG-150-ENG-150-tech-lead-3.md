# Tech-lead: batch ENG-150-ENG-150

Decision: OPENED. No blockers, no untested hotspots.

## Opened PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/230 - base `main` - new - head 5035c4b61b771a5fe647f2f71792e85c4f9f8eb0 (branch eng-150-gate-verdict-block, pushed new). The body was set with `pr.sh body`, which printed `body #230 rewritten`.

### Merge risk
**medium** - it changes the agent report contract (verdict words, block, sections) that the manager routes on, and it updates every in-repo reader in this diff. Reverting the prompt files restores the old format.

### Review focus
No hotspots: the diff is prompt text only. Every machine decision over the block (word sets, required keys, `text-only:` against `(text)` items, suite groups against `fail:` lines, `pr:` form, Spec gaps only on NEEDS_SPEC/SPEC_GAP) is made by `scripts/verdict.py`, and its cases in `tests/acceptance/test_verdict.py` pin those decisions.

## What I reviewed

- Range: e385c637 (merge-base with origin/main)...5035c4b, 2 commits (ca85b97, 5035c4b).
- 12 files, +209/-70 (reviewable +208/-70 excluding CHANGELOG.md): references/common.md, commands/manage.md, pipelines/standalone.md, and agents/{acceptance-test,docs,implementer,review,spec-gate,suite,tech-lead,ticket}.md.
- Checks:
  - The agents' words and keys match the WORDS and RULES in the `scripts/verdict.py` header.
  - No `REQUEST CHANGES`, `NEEDS HUMAN REVIEW`, or `Status for the manager` text is left in agents/, commands/, pipelines/, references/, docs/, README.md, or scripts/.
  - The gap tags are converted.
  - `next.sh gaps` prints only a path, so it is not affected.
  - The `allow.sh` rule `Bash(python3 $scripts/verdict.py *)` exists and upgrade.md looks it up.
  - `test_verdict.py` covers the cross-field cases.
  - origin/main has moved one commit (35350a6, which touches spec-gate.md and ticket.md), and it merges cleanly with the branch (`git merge-tree`).
- Invariants:
  - Merging stays gated: no new PR create, ready, or merge path.
  - Plugin paths stay portable: every new call is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py"`.
  - Rules agree across agents: holds for the sites I checked.
  - The other invariants are not touched.
- Open questions: none in PROJECT.md.

## Non-blocking notes

- A report written before the merge (old format) and read by the manager after it would fail `verdict.py` and cost one rerun. The same applies to an old spec-gate report that `next.sh gaps` points at: it has a "Gaps" list, not `## Spec gaps`. This costs a pass at most; nothing is lost.
- review.md: when a review has both spec gaps and blocking findings, its verdict is NEEDS_SPEC and it has no Required fixes. The blocking findings then live only in the report's Blocking findings list. manage.md's Re-spec route passes only the `## Spec gaps` lines as findings, so the re-spec agent may not see those blocking findings unless the manager adds them.
- manage.md Rules sends a denied manager `verdict.py` call to "Needs you". It does not point at the Plugin script calls "Denied call" procedure, which covers the same case.
- The `implementer`/`docs` "`tip:` whenever the branch has a commit" is loose wording. verdict.py requires `tip` only on needs_review, which always has a commit.
- The CHANGELOG on the base already lists the `verdict.py` entry twice (lines 10 and 11). This branch did not add the duplicate.

## Verdict
verdict: OPENED
pr: ENG-150 230 5035c4b61b771a5fe647f2f71792e85c4f9f8eb0 new
