# ENG-245 implementer report

- Ticket: ENG-245, branch `eng-245-review-bar-traced-prose`, tip `32f07bd76cf57ce43a3ac0471fbd24cb3dd0a864`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-245-review-bar-traced-prose` (new checkout; no own-commit check needed)

## Files touched

- `agents/review.md`: Bar paragraph gains the traced-prose rule (about 4 lines).

## Tests run

- `test_load_budget.py`: 4 tests OK.
- `test_allow_coverage.py`: 19 tests OK.
- No tests added or edited. Full lint and unit suites not run; prose-only change, and the two CLAUDE.md-required tests pass.
- Pre-existing tests edited: none.

## Doc claims

- "For a line of agent, command, pipeline, or reference prose the diff adds or changes, nothing runs, so a trace is the reproduction: quote the line, name the concrete input scenario a reader would hit, and say what the prose then makes the reader do wrong." (`agents/review.md` Bar)
- "A defect traced that way counts as reproduced, with the same `criterion: new:` fix direction and the same production-reachable-input condition." (`agents/review.md` Bar). The sentence before it in the paragraph sets both, and the new sentence sits in the same paragraph.
- The "suspicion you could not reproduce" note stays, and "or for prose you cannot trace to a concrete scenario" is added.

## Pinned outputs

None.

## Mutation checks

`mutation-items.sh` printed `at 32f07bd76cf57ce43a3ac0471fbd24cb3dd0a864 e3b0c44298fc1c14` and listed no items: the diff adds or changes no test, row, or assertion. There are no rows and no `mutate-` scratch. `tree-record.sh` was not run, since no break was made.

## Build, lint, codegen

No codegen or build is set. The two lint-included tests pass. I did not run the rest of `commands.lint`, because the change touches no script.

## Invariant check

- Rules agree across agents: only `agents/review.md` states the reproduce rule (ticket's searched sites), so no other site needs the change.
- Merging stays gated and Plugin paths stay portable: untouched.

## Unverified assumptions added

None.

## Defects fixed, out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 32f07bd76cf57ce43a3ac0471fbd24cb3dd0a864
