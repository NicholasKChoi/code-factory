# ENG-022 spec gate 1

**Verdict: READY**

Checked at origin/main.

## Checks
- Grounded scope: `references/common.md` lines 3 and 12 hold the "two absolute paths" and "If either is missing ... stop and report" text. `agents/discovery.md` lines 11-12 hold the "PROJECT_DIR (optional ...)" paragraph. Both exist as the ticket describes.
- The ticket's claim that the search finds only common.md holds. A grep for "two absolute paths", "both paths", "either is missing", and "stop and report" in agents, commands, pipelines, docs, and README.md hits only common.md for this rule. `commands/init.md` section 5 and `pipelines/discovery.md` line 60 already state that init's first discovery passes no PROJECT_DIR.
- Criteria are observable by reading the docs. None is a code search. "No code or script file changes" is checkable from the diff.
- The Invariants field names "Rules agree across agents". Its Paths cover `references/**`, and the ticket's criteria agree with it.
- Risk low is correct: docs only, no strongModelTrigger or criticalPath.
- On merge none, Unverified assumptions none, and Depends on none are all correct. Milestone none is fine because no design decision is needed.
- No overlap with other tickets was checked beyond the ticket's own claim; this is a one-sentence doc change, so the risk of throwaway work is negligible.

## Notes (non-blocking)
1. The common.md profile table loads `$PROJECT_DIR/PROJECT.md` for everyone except suite, babysitter, and rebase. A discovery agent with no PROJECT_DIR cannot load it. The exception sentence should also say discovery skips the PROJECT.md and design loads when it has no PROJECT_DIR. Otherwise the same contradiction reappears one table lower. `agents/discovery.md` line 84 reads `projects/*/PROJECT.md` by glob, so the exception stays consistent with it.
2. Init's first pass runs only the `docs` and `standalone` scanners. The `milestone` scanner waits for a project. The exception can name "init's first discovery run" without saying which scanners, because discovery.md already covers that.
3. CHANGELOG.md line 54 already records the optional PROJECT_DIR for discovery. The new Unreleased entry should say that common.md now agrees with it.
