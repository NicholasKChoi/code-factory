# ENG-012 review 1

Verdict: APPROVE. Branch eng-012-babysitter-no-git-add-all, tip 15d5db89533202f547f3e0ffa515d6033a681bb4. Diff reviewed against origin/main.

## Blocking findings
None.

## Acceptance criteria
- Mechanical fix stages tracked changes with `git add -u` and names new files by explicit path: pass. `agents/babysitter.md:42-45` runs `git status --short`, then `git add -u` with a comment naming `git add <path>` for generated files. The paragraph after the block says "Never stage the whole tree at once."
- No `git add -A`, `git add .`, or `git add --all` under agents/, commands/, pipelines/, references/: pass. My grep for `git add|commit -a` across agents, commands, pipelines, references, scripts, templates, hooks and bot finds only `agents/babysitter.md:44`, which is `git add -u`.
- The stop-and-escalate rule is kept and reachable before the commit: pass. `git status --short` runs before `git add`, and the prose says "if it shows anything you did not intend, stop and escalate without staging."
- CHANGELOG `## Unreleased` line: pass.
- No INVARIANTS regressions: pass. "Rules agree across agents": no other file restates the stage command, and the `REPO.md` Scripts rule ("`git add -u` or explicit paths, never `-A`") now matches the babysitter.

## Contract and checklist
- Ticket type is Bug. The ticket says agent prompts cannot be tested, and the implementer's report says the same. I accept the missing failing-at-base regression test on that basis.
- Doc claims: "Read `git status` before staging" holds by the block order, status then add.
- Scope: only `agents/babysitter.md` and `CHANGELOG.md` changed. Verdicts, tally and escalation rules are untouched.
- `${CLAUDE_PLUGIN_ROOT}` usage is unchanged.
- No ticket ids or factory pointers appear in the shipped text.

## Linter
Not run. Only .md files changed, and `commands.lint` covers only .sh and .py files.

## Review bot
`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes
- The block runs `git add -u` unconditionally. A newly generated file relies on the babysitter reading the comment and adding `git add <path>`. This matches the ticket's scope.

## Coverage
Reviewed `agents/babysitter.md` and `CHANGELOG.md` in full. I ran no UI inspection because there is no browser UI, and no tests.
