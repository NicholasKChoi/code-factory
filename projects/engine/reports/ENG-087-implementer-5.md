# ENG-087 implementer report 5

- Ticket: ENG-087, branch eng-087-implementer-runs-own-acceptance-specs, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-087-implementer-runs-own-acceptance-specs. Tip SHA: see the handback.
- Status: needs_review

## Files touched
- agents/implementer.md: Unit tests permits an acceptance spec a criterion names; single-file run rule; blocker when not runnable; Clean step 4 note; Report back lines cover specs.
- references/common.md: Processes restated "across the suite", second exception for implementer-run spec files; harness-change exception kept.
- agents/acceptance-test.md: Load item 4 (existing specs in the diff), Run includes them.
- commands/manage.md: never-skip reason reworded; rule unchanged.
- agents/review.md: test-authoring sentence and "Run no ... tests" line agree with the exception.
- CHANGELOG.md: one Unreleased entry.

## Tests, mutation, codegen, build, lint
Prose-only Chore: no code, no tests, no mutation checks. No script changed, so bash -n and shellcheck are unaffected; lint and unit were not run. No Bug regression applies.

## Doc claims
Each added sentence restates the ticket's Scope for the files above; none claims behavior of code.

## Invariant check
- Rules agree across agents: implementer, common.md, acceptance-test, manage, and review state the same exception.
- Merging stays gated: no gate step added or skipped.
- Plugin paths portable: only `${CLAUDE_PLUGIN_ROOT}` paths, and the added prose adds none.

## Unverified assumptions added
None.

## Out-of-scope findings
None.
