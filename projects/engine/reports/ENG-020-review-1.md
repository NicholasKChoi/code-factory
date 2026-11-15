# ENG-020 review 1

Verdict: REQUEST CHANGES
Branch eng-020-pr-edit-api-fallback, tip e8653302a194aa0bf6a17c6e58baf844223919ab, base origin/main.

## Blocking findings

1. agents/rebase.md:52-53 - correctness (text) - Step 2 says to read the body with `gh pr view <n> --json body` and "write the result to a temp file". That command prints the JSON envelope `{"body":"..."}`, not the body text. The footer update would send that JSON, escaped and wrapped, as the whole PR body through `-F body=@<file>`, destroying the PR description on every cascade. The marker-to-end replacement also cannot be done on the envelope. Direction: replace the text with: "read the current body with `gh pr view <n> --json body --jq .body`, replace the block from the marker to the end, write the result to a temp file, apply with ...". Facts to keep: read-before-write of the current body, only the marker-to-end block replaced, temp file, the same PATCH `-F body=@<file>` form, append when the marker is missing, bare `#<n>` entries only.

2. agents/rebase.md:54 - convention (text) - The line is about 130 columns; the surrounding file wraps at 100. Wrap it as part of the fix above.

## Acceptance criteria
- tech-lead uses the `gh api` PATCH with host and repo from `REPO.md`, no `gh pr edit`: pass (agents/tech-lead.md:89).
- rebase changes base with `-f base=<parent>` and the footer with the same PATCH, replacing only the marker-to-end block: FAIL, because the body read as written yields JSON (finding 1). The base half passes.
- No `pr edit` under agents/, commands/, pipelines/, references/: pass (grep finds none; `--body-file` remains only in pipelines/retro.md for `gh issue create`, which is not a PR edit).
- Body passed as a file: pass (`-F body=@<file>` in both agents).
- CHANGELOG Unreleased line: pass. It repeats the `gh pr view <n> --json body` form, so update it if the form changes.
- No INVARIANTS regressions: pass.

## Invariants
- Rules agree across agents: holds. Both agents name the same PATCH form. No other file restates it.
- Merging stays gated: holds. No `gh pr create`, `ready`, or `merge` was added.

## Bot reconciliation
`REPO.md` has no `reviewBot` block, so the bot section was skipped.

## Linter
`commands.lint` covers scripts, migrations, and bot Python only. The diff touches none of them, so I did not run it.

## Notes
- The ticket's unverified assumptions (PATCH accepts `body` and `base`; `-F body=@file` sends the file contents; `--hostname`) match gh and REST behavior as I know them. I did not run them against a live PR.
- The implementer's Doc claims list covers the `-f` rationale. The `-f` rationale matches the ticket.
- Spec-checklist items for scope, naming, and plugin paths hold. No UI in the diff.

## Coverage
Reviewed the full diff (CHANGELOG.md, agents/rebase.md, agents/tech-lead.md) and grepped agents/, commands/, pipelines/, references/, and scripts/ for other PR-editing commands. Ran no tests.
