# ENG-006 review 4 (delta d326a76..7282c01, text-only rework)

Verdict: APPROVE

- Diff touches only CHANGELOG.md (one commit, 7282c01).
- Rework 3 Required fix 1: the ENG-006 entry now ends with the replacement text verbatim (line breaks only re-wrapped as in surrounding entries). Every fact of the prior text survives (agents/manage/debug/common/guide use checkout.sh only, implementer/docs `task`, gate scratch checkouts, `clean` at run/drive/babysit, `Checkouts` rename, tech-lead scratch checkout, plain `git push`, never force-push). Added: optional `PROJECT_DIR` passed by manager, lint-drift checkout under it, init's first discovery passes none so the `standalone` run skips lint drift and says so.
- Required fix 2 is a no-code remark; nothing to check.
- Nothing else changed; no tests touched. No blocking findings, no notes.
- Not run: lint/tests (text-only delta).
