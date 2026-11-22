# Simplify pass: ENG-128, ENG-129

Loaded common.md, the styleSources (CLAUDE.md, references/common.md, commands/upgrade.md) as listed in REPO.md, and LESSONS.md. Invoked /simplify with the Skill tool in each task checkout. Diff read in full for each. No unit tests run; no code changed.

## eng-128-question-bot-start-unreachable-and-manual (tip f374c61)

Reviewed b393358..HEAD (question-bot.sh, migration 010, manage.md, guide.md, templates, CHANGELOG, tests). Nothing worth trimming: the systemctl probe, `manual_project` awk, and migration are each single-use and sized to their bodies; docs/manage/CHANGELOG sentences are rules or pointers and stay. Skipped: folding the new inline reachability probe into `service()` (would change which branch a disabled unit takes).

simplify-proof: eng-128-question-bot-start-unreachable-and-manual no-change /simplify ran on this branch's diff and changed nothing.

## eng-129-mutation-record-keyed-by-break (tip 871cd97)

Reviewed HEAD~3..HEAD (agents/implementer.md, acceptance-test.md, review.md, CHANGELOG). The implementer and acceptance-test restatements of the checked unit are each reader's only statement of the rule, so they stay. Left a few ragged line wraps; cosmetic only.

simplify-proof: eng-129-mutation-record-keyed-by-break no-change /simplify ran on this branch's diff and changed nothing.
