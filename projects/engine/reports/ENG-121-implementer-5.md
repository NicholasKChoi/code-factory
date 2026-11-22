# ENG-121 implementer report 5

Branch eng-121-ticket-lint-invariants-must-list-every-match, tip 91ecab45de1185947008d9eb2b622529bb28326c
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-121-ticket-lint-invariants-must-list-every-match
Status: needs_review

## Files
- scripts/ticket-lint.py: Invariants check runs for any value; one `invariants` error per unnamed matching entry (case-insensitive substring), at the field's line; docstring updated.
- agents/ticket.md: Lint section sentence now states the new rule.
- tests/acceptance/test_ticket_lint_invariants.py: 4 new tests (non-none field + naming passes; all missing reported for `none` and an unrelated name; case-insensitive with the other entry still reported; listed non-matching entry passes).
- CHANGELOG.md: one Unreleased bullet.
- agents/spec-gate.md check 4 and templates/ticket.md read: no statement made untrue, no edit.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p "test_ticket_lint*.py"`: 27 pass (includes test_ticket_lint_spec.py unedited).
- `python3 -m unittest discover -s bot/tests`: 114 run, 37 skipped (no discord.py), pass; bot/tests/test_ticket_lint.py passes unedited.
- ENG-121 ticket linted with changed script against state INVARIANTS.md: exit 0. templates/ticket.md: exit 0.
- No pre-existing test edited.
- Full acceptance suite not run (acceptance-test's).

## Doc claims
- scripts/ticket-lint.py header: "the Invariants field (`none` included) must name, as a case-insensitive substring, every entry whose `Paths:` globs match a backticked path in Scope before `**Out of scope:**`; each unnamed entry is one `invariants` error." True per the `lint` Invariants block.
- agents/ticket.md: "the `Invariants` field against INVARIANTS.md (it must name every entry whose `Paths:` match a Scope path)". Same.
- CHANGELOG bullet: same rule, "Older tickets are not edited."

## Mutation checks (scripts/ticket-lint.py Invariants block, each undone)
- Run only for `none`: 3 new/updated tests fail (non-none, Everywhere subtest, case test).
- Case-sensitive compare: case test fails.
- `break` after first report: all-missing test fails for both `none` and `Everywhere` rows.
- Line number 1 instead of field line: non-none test and the `none` test fail (`:8: invariants`).
- Report listed entries too (drop name check): case, non-none, none tests fail.
- Report non-matching entries: glob/non-match tests and the case test fail.
- Flag a listed entry with no Scope match: test_listed_entry_without_matching_scope_passes fails.
- Note: a stray `git checkout` of the script after the last mutation reverted my edit once; I re-applied it and re-ran the full checks before committing. Final diff is the intended one.

## Build/lint
- build, codegen: unset. lint: `py_compile` on the changed files passed; shellcheck not relevant (no .sh changed). Full `commands.lint` not run as one command.

## Invariants
Upheld: lint stays read-only and calls no gh; no REPO.md field/state format change, so no migration; no bot code edited; no absolute plugin paths added.

## Unverified assumptions added
none

## Out-of-scope findings
none
