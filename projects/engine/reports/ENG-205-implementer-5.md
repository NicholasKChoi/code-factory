# ENG-205 implementer report 5

Branch eng-205-review-only-data-is-runnable, tip 119cd2d0841df708970bd06c724b4c87b3fce7b2, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-205-review-only-data-is-runnable. Base 77971430499da012012ac60a370c769bdc17d584 (origin/main when checked out).

## Files touched
- scripts/ticket-lint.py: review-only docstring paragraph and message gain the data-in-source rule.
- agents/ticket.md: Write carve-out bullet gains the same statement.
- agents/spec-gate.md: item 2 gains the same statement (an unfixed "covers every X" set is a gap).
- tests/acceptance/test_ticket_lint_spec.py: new test_review_only_message_says_data_in_a_source_file_is_runnable.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_ticket_lint_spec.py`: 21 tests OK (before the final assertion trim; the new test was re-run under the mutation checks below).
- `commands.unit` (bot/tests): 118 OK, 41 skipped (discord.py absent).
- Existing tests' assertions unchanged; none edited.

## Doc claims
- ticket-lint.py docstring/message: "Data held in a source file (a list, a table, a set) is runnable ... a criterion that claims such a set is complete ("covers every X") has Scope fix the set's size and boundary cases so a test can assert them." True as a statement of the rule; the lint trigger is unchanged.
- agents/ticket.md Write: "Data held in a source file (a list, a table, a set) is runnable, so a test that loads it proves it; a criterion claiming such a set is complete ("covers every X") has Scope fix the set's size and boundary cases so a test can assert them."
- agents/spec-gate.md item 2: "Data held in a source file (a list, a table, a set) is runnable: a test that loads it proves it, and a criterion claiming such a set is complete ("covers every X") without Scope fixing the set's size and boundary cases is a gap."

## Bug record
- Regression test: test_review_only_message_says_data_in_a_source_file_is_runnable. At base 77971430 (ticket-lint.py restored to base in the mutate scratch) it fails at tests/acceptance/test_ticket_lint_spec.py:157 (the "data held in a source file ... is runnable and needs a test" assertion).
- Prose sites, base sentences:
  - agents/ticket.md at 77971430: "A criterion on text no test can run (an agent, command, or pipeline prompt, a doc, a template, a prose-only Bug's prose) keeps its review-checked form: a prose-only ..." with nothing on data in a source file, so a review-checked "list covers the whole set" criterion over TypeScript data is allowed.
  - agents/spec-gate.md at 77971430: "A criterion on text no test can run (a prompt, a doc, a template, a prose-only Bug's prose) may be reviewer-confirmed. Flag vague ones ..." with nothing on data in source.
  - Changed sentences are quoted under Doc claims; all three sites (plus the message) say the same: data in a source file is runnable, a test that loads it proves it, and a completeness claim has Scope fix the size and boundary cases.

## Mutation checks
`mutation-items.sh` at 119cd2d0841df708970bd06c724b4c87b3fce7b2 e9c840d17ea9e404. Ran in scratch `mutate-205` (removed afterward). tree-record.sh on the task checkout before and after: hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times, clean tree. No provisioning needed (stdlib only). The first run listed two extra assertions (exit code, warning count) that no message break could fail; I deleted them.

| Item | Break | Failing line |
|------|-------|--------------|
| test_ticket_lint_spec.py:155 test | message rule dropped (base ticket-lint.py restored) | test_ticket_lint_spec.py:157 |
| :157 assertion | script.py message "is runnable and needs a test that loads it" changed to "is runnable; load it with" | test_ticket_lint_spec.py:157 |
| :158 assertion | message "has Scope fix the set's size" changed to "has Scope pin the set's size" | test_ticket_lint_spec.py:158 |

## Codegen/build/lint
- codegen, build: not set.
- lint: only `python3 -m py_compile scripts/*.py tests/acceptance/*.py` was run (ok). I did not run the `bash -n` and shellcheck parts, because I touched no shell scripts.

## Invariant check
No change to which criteria trigger review-only. The writer rule (ticket.md) and the gate rule (spec-gate.md) agree. No state format changed, so no migration. No absolute paths added.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 119cd2d0841df708970bd06c724b4c87b3fce7b2
