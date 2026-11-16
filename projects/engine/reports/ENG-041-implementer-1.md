# ENG-041 implementer report

- Branch eng-041-stale-body-retry-failed-log-once, tip d28c18bd1af6e6f57c56f0f1ba1f8f424dc9ed5a, base 4e8a59deb972c492108f31f4b6f0dd76b5ff083b.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-041-stale-body-retry-failed-log-once

## Files
- commands/manage.md: Stale PR body. Equal bullet keeps file and logs retry-failed line under a new "Once-per-file rule" paragraph; head-moved bullet points at the same rule instead of restating it; rule paragraph added after the Open rule.
- CHANGELOG.md: Unreleased entry.

## Prose-only bug record
Base prose (commands/manage.md at 4e8a59d, Equal bullet): "A failed retry logs `needs-you: PR #<n> body retry failed for <file>: <that command>`; the file stays." (unconditioned).
Changed prose: "A failed retry keeps the file, so the next check point retries it, and logs `needs-you: ...` under the once-per-file rule below (it logs nothing when that rule says a line is already open)." plus new paragraph: "Once-per-file rule: log a retry-failed or head-moved line for a PR and file only when no run log of the project holds an open line of that kind for that PR and file; otherwise log nothing ... A `resolved:` line closes only the line it follows: a failure after it (a new file, or a new failure of a file after a closure) logs a new line."
Scenario: retry fails at check point 1 (logs), fails at check point 2 (base logs again; now nothing); retry succeeds (resolved), later new file fails (new line).

## Checks
- Open rule unchanged, still names both kinds; file-stays and Auto-merge blocking unchanged.
- Grep for `retry failed|body retry|head moved` in agents, commands, pipelines, references, docs: only manage.md Stale PR body states it; other manage.md refs (lines ~231, ~965) cite the open rule only. No change needed.
- Codegen/build: not set. Lint/unit: not run (prose-only change, no scripts or code touched). No tests written, so no mutation checks. No pre-existing tests edited.
- Invariants: rules agree (single statement of the condition), merging stays gated (open line still blocks Auto-merge).
- Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
