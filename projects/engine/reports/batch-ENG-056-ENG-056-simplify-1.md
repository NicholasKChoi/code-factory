# ENG-056 simplify pass 1

Verdict: no trim. Tip unchanged at 1fb16d6 (branch eng-056-auto-merge-match-head-commit).

Loaded common.md, REPO.md styleSources (CLAUDE.md, references/common.md, commands/upgrade.md). Reviewed the diff
over a19f696 (CHANGELOG.md, commands/manage.md).

The overlapping statements are each load-bearing, so I left them alone:
- "never from another call or a later read" in the open-PR pass, and the Head pin closing line. One sits at the
  call site and the other is the general rule.
- The `--admin` pin note.
- The Failed merge and merge-failed class text.

No code changed, so no unit tests ran (prose-only). Nothing committed or pushed.
