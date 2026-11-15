# ENG-022 review 1

Verdict: APPROVE

Branch eng-022-common-project-dir-exception, tip de3743a. Reviewed read-only in the task checkout (no scratch created; docs-only diff). Files: references/common.md, CHANGELOG.md.

## Blocking findings
None.

## Acceptance criteria
- common.md states discovery may run without PROJECT_DIR (init's first run), and that a missing FACTORY_DIR or a missing PROJECT_DIR for any other agent still stops: pass (common.md lines 12-16).
- common.md states discovery without PROJECT_DIR skips the PROJECT.md and design loads: pass (names both rows).
- common.md and agents/discovery.md agree: pass. discovery.md:11 says optional, first init run passes none; discovery.md:75 makes no checkout.sh call without it. The common.md claim that it skips the two loads is consistent: discovery.md reads `projects/*/PROJECT.md` by glob (line 84), never `$PROJECT_DIR/...`.
- No doc states every agent requires PROJECT_DIR without the exception: pass. Grep of agents/, commands/, pipelines/, docs/, README.md, references/ finds only common.md; commands/manage.md:34 is a different case (a nonexistent PROJECT_DIR).
- CHANGELOG entry under `## Unreleased` saying common.md now agrees with discovery's optional PROJECT_DIR: pass.
- No code or script change: pass (`git diff --name-only`: CHANGELOG.md, references/common.md).
- No INVARIANTS regressions: pass. "Rules agree across agents" is now satisfied for this rule.

## Doc claims checked
All three claims in the implementer's list hold against agents/discovery.md (lines 11, 75, 84). The "design" row is never loaded by discovery anyway; the mention is harmless.

## Invariants touched
Rules agree across agents (references/**): holds.

## Linter / bot
commands.lint covers only scripts and python; none changed, not run. No reviewBot block in REPO.md I relied on; none applicable to docs.

## Non-blocking notes
- common.md line 3 still says "The manager passes two absolute paths in every launch prompt"; the exception follows below, so it reads fine, but "in every launch prompt" is now slightly loose.
- CHANGELOG.md: the new entry is followed by a blank line, while the surrounding Unreleased entries are contiguous. Cosmetic.

## Coverage
Full diff read; discovery.md grepped for PROJECT_DIR use. UI inspection not applicable.
