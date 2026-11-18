# ENG-080 implementer report 9

- Branch eng-080-backlog-intake-dedupe, tip 55f7ce0fc65de125488111b3d89562bfed4594c5, base origin/main.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-080-backlog-intake-dedupe

## Files
- commands/manage.md: Backlog intake match rule (candidates, compared text, 8 cases, outcome on match); "no ticket covers" reworded to "no ticket has taken up".
- pipelines/discovery.md: step 2 points at the Backlog intake match rule; low-confidence skip kept.
- agents/discovery.md: opening paragraph reads ticket title, Scope, Source, and QUESTIONS.md under the same rule (pointer to manage.md); Issues bullet skips an issue only by the identifier case; watermark sentence reads "reported, matched under that rule, or not work".
- CHANGELOG.md: one Unreleased entry.

## Tests
Prose only. `python3 -m unittest discover -s tests/acceptance`: 361 tests OK. No unit tests written, so no mutation checks. No scripts touched, so bash -n and shellcheck were not run. Codegen, build, and unit commands are empty or unaffected.

## Doc claims
The sentences added are the rule text in commands/manage.md Backlog intake. The rest of the prose points at it.

## Grep
`git grep -n -i -w -E 'cover|covers|covered|covering'` over agents, commands, pipelines, references: the remaining backlog or discovery hits are pure pointers or unrelated uses (the Issues bullet's "not itself a cover", pipelines/discovery.md steps 4 and 61, milestone coverage). The CI and Dependencies bullets state no cover test of their own.

## Invariant check
Rules agree across agents: manage.md, pipelines/discovery.md, and agents/discovery.md now state one rule.

## Out-of-scope findings
None. Unverified assumptions added: none.

Status: needs_review
