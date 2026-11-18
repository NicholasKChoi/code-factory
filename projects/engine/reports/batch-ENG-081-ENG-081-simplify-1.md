# Simplify report: ENG-081

Verdict: no change. Tip stays 633d561c50908c0487e48609a4471ea2f332de1f.

Reviewed the diff vs origin/main (agents/implementer.md, agents/acceptance-test.md, references/common.md,
CHANGELOG.md) against the styleSources (CLAUDE.md, references/common.md, commands/upgrade.md), LESSONS.md,
and the common.md comment bar.

- The mutation-check wording is stated once per agent (procedure) and once in common.md Tests (the rule);
  the report-line edits are the only place each agent's output format changes. No duplicate worth cutting
  without weakening the rule.
- CHANGELOG entry is in Unreleased, free of ticket ids and factory pointers.
- No code, so no unit tests applied; nothing run. No commit made, nothing pushed.
