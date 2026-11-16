# Simplify pass, batch ENG-048 (one task)

Verdict: no trim. Tip unchanged: 266fcd8114a7820215a5ced03f9ff96d6a5d39be

Loaded: common.md, styleSources (CLAUDE.md, references/common.md, commands/upgrade.md), LESSONS.md (one entry, scripts/** and migrations/** only; not touched by this diff).

Diff reviewed (commands/manage.md, CHANGELOG.md): prose only. Each fact is stated once: the sweep rule lives in Stale PR body, and the Final summary and the `resolved:` clause point to it. No duplicated wording, dead text, or comment-bar issues found. CHANGELOG entry is under Unreleased. No REPO.md field or state format change, so no migration needed. No unit tests apply (no scripts changed); none run. Nothing pushed.
