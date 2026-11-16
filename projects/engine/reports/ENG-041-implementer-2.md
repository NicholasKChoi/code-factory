# ENG-041 implementer-2 (rework 1)

Branch eng-041-stale-body-retry-failed-log-once, tip 204c6cc5a6354c2bd29374ef91169db4bcd94417
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-041-stale-body-retry-failed-log-once

## Changes
- commands/manage.md, Once-per-file rule: replaced "A `resolved:` line closes only the line it follows..." with the exact text from the Required fixes: "A `resolved:` line closes every earlier line for its PR and file (open rule above), never a later one: a failure after it (a new file, or a new failure of a file after a closure) logs a new line." (Line-wrapped.)
- Required fix 2 (reword Equal bullet): already present in the d28c18b text ("...the next check point retries it, and logs `needs-you: ...` under the once-per-file rule below (it logs nothing when that rule says a line is already open)."). No edit needed; it satisfies the requested wording.

## Checks
Prompt-only change; no code, tests, codegen, build, or lint apply. Diff vs main touches only CHANGELOG.md and commands/manage.md. The new sentence is true per the Open rule (manage.md, "Open rule" paragraph: a resolved line for the same PR and file in any run log closes earlier lines; "Later means further down...").

No pre-existing tests edited. No unverified assumptions added. No out-of-scope findings.

Status: needs_review
