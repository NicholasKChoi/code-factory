# ENG-165 implementer report

- Branch eng-165-chore-type-mismatch, tip 86430194ded99c11c2dbc1f8e26c4a3ea2afe407, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-165-chore-type-mismatch (base origin/main e385c63).

## Files
- agents/ticket.md: Write, Type/Milestone bullet: Chore with owner-visible or pre-existing-assertion change is reported with Type (Bug/Feature), not written.
- agents/spec-gate.md: Check item 13: such a Chore is a gap naming the Type; stated as not `mechanical`. Report-back definition untouched.
- CHANGELOG.md: one Unreleased entry.

## Tests, mutation, bug regression
Prose only; no tests added or changed, no pre-existing test edited. Not a Bug ticket. No mutation checks (no test).

## Doc claims
- ticket.md: "do not write a Chore: report the mismatch with the Type it should be (Bug when a decision makes today's behavior wrong, else Feature), as for an oversized standalone ticket" matches the ticket Scope and the adjacent "report it instead of writing it" sentence.
- spec-gate.md: "A Chore whose Scope changes rendered output, a message, or a pre-existing assertion is a gap naming the Type it should be (Bug or Feature); it is not `mechanical`." Agrees with the unchanged mechanical definition (a retype is not an (a) to (c) fix).
- Both agree with agents/review.md Chore bullet (owner-visible change or edited pre-existing assertion); review.md untouched.

## Lint / build
Repo lint command (bash -n, py_compile, shellcheck) passed with no output. No build/codegen set. commands.unit not run (prose-only change, no code touched).

## Invariant check
Rules agree across agents: upheld. Others not affected (no scripts, state, or paths).

## Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
