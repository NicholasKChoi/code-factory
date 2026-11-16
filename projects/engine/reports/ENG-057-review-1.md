# ENG-057 review 1

Verdict: APPROVE
Branch eng-057-upgrade-permissions-check-checks-evidence, tip 756b803f48a73ae69e58be5e834ce232dc2cc1f8, base main (f774eaf).

## Blocking findings
none

## Acceptance criteria
- Prose-only scenario (merge rule present, no checks-evidence rule): pass. commands/upgrade.md:24-27 looks up each rule independently across both files and prints when either is missing in both. The base prose gated on the merge rule alone and stayed silent. The implementer's report quotes base (file, SHA f774eaf) and changed prose.
- Both rules present, even split across files: pass (each rule is looked up across both files, so no print). maxMergeRisk empty: pass (the lookup is inside the "is set" condition).
- manage.md denied checks-evidence.sh: pass. manage.md:1070 adds it to the denial trigger, with the same stop, `issue:` and Needs-you handling.
- (respec 1) `${CLAUDE_PLUGIN_ROOT}` kept: pass. upgrade.md still prints `--with-prs --with-merge`; manage.md still prints `--with-merge`.
- (respec 1) Agreement across the two files: pass. Both name checks-evidence.sh, gh pr ready, gh pr merge.
- (respec 1) Independent of requireChecks: pass. upgrade.md:29-30 says so explicitly.
- CHANGELOG Unreleased: pass.
- No INVARIANTS regressions: pass. Merging stays gated (no merge path added, only denial wording). Plugin paths stay portable. Rules agree across agents.

## Doc claims checked
- scripts/allow.sh:40 has the checks-evidence rule in the always-allowed `rules` array, so `--with-merge` and `--with-prs --with-merge` both add it. True.
- "allow.sh is idempotent": allow.sh python merge section was not re-run; the ticket Context states it. Accepted.

## Linter
Only prose changed; no scripts touched. I did not run commands.lint (it covers scripts only).

## Bot
REPO.md has no reviewBot block (no bot step).

## Bug type
Prose-only record is present and the base prose quoted does not give the right behavior. Meets the bar.

## Non-blocking notes
- commands/manage.md:1070-1071: the two edited lines now run well past the ~100-column wrap of the surrounding paragraph. Cosmetic; reflow if touched again.
- manage.md's parenthetical "(`--with-merge` adds the `checks-evidence.sh` rule too)" is true but the rule is in every allow.sh run, not only with `--with-merge`. Not misleading enough to block.
- upgrade.md:26 "When either is listed in neither file" is slightly awkward but unambiguous with the preceding clause.

## Coverage
Reviewed full diff (CHANGELOG.md, commands/upgrade.md, commands/manage.md), allow.sh rules list, the ticket, and the implementer report. No UI. Scratch checkout removal follows this report.
