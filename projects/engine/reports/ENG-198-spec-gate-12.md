# ENG-198 spec-gate 12

Base `origin/main` (fetched). ENG-184 is integrated. `ticket-lint.py` exits 0 with only sibling-overlap warnings (ENG-187, ENG-195, ENG-202).

## Notes

- Re-spec 4 closes spec-gate-10's gap. The `behind:` line now has stated fields: `behind: #<n> <call> <result> at <base tip>`. `<call>` is `exit <code>` or `merge`. `<result>` is `pushed`, `aborted`, `deferred`, or `failed`. Only a `failed` result at the current base tip blocks a call. Base-format lines keep their meaning. The Lean `opus` deferral writes a `deferred` line, so it no longer contradicts the dedupe rule. The Scenario F dedupe criterion covers the deferred case and the failed case.
- Base prose checked at `origin/main` `commands/manage.md`. `run` step 0.5 (lines ~1210-1219) has the logging sentence `behind: #<n> exit <code> at <base tip>` and the non-zero-exit dedupe, which match what the ticket quotes and rewrites. Mode `merge` step 1 (line 1267) mentions "the `behind:` dedupe at the current base tip", which stays true under the new rule.
- Aborted and exit-1/4/other outcomes map cleanly onto `aborted` and `failed`. The merge case's "stop, push nothing, report it" (tip mismatch or PR not open) is a failed outcome under the ticket's "agent failed or reported no outcome" rule.
- The criteria are prose-only and review-checked. That is allowed, since the text cannot be run by a test. The merge-commit decision lives in prose; a small `rev-list --merges` script would be stronger, but the ticket is `standard` risk and scopes no script, so item 16 does not apply.
- Risk `standard` still holds: no `criticalPaths` symbol or `strongModelTriggers` item applies.
- Sibling overlap with ENG-187, ENG-195, and ENG-202 is prose edits in different sections of the same files. They can run in parallel, with textual rebase conflicts expected.

## Verdict

verdict: READY
