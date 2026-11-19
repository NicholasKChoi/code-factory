# ENG-105 acceptance-test report

Verdict: PASS. Commit 7c3f88714f33aced03fab698bfaf82f05aea33b0 on eng-105-next-sh-unbulleted-items (base tip 774588a).

## Tests written
- test_each_tagged_bullet_counts_once_and_skips_unknown_parentheses (tests/acceptance/test_next.py): "count each tagged bullet once" (rule 5 why text says "4 tagged"), only known tags count, a non-leading (docs) tag counts, an unknown "(maybe)" before a real tag does not shadow it, and a bullet with only an unknown tag is not tagged.

Existing specs from the diff (leading-marker `run`, non-leading `debug item`, continuation-line and no-bullet rows, lean non-leading) already cover the other criteria and were not duplicated.

## Run
Harness ran: `python3 -m unittest discover -s tests/acceptance -p test_next.py` gives 32 tests, OK, on a clean tree. `py_compile`, `bash -n` and shellcheck on next.sh clean. `commands.acceptanceSetup` is empty. Full-suite acceptance was not run.

## Mutation checks (each undone with git checkout, git diff --exit-code clean)
- next.sh item filter `if l.startswith("- ")` removed: all 4 rows of test_tag_off_the_first_line_or_bullet_is_not_an_item failed (continuation and no-bullet, both tags).
- next.sh `TAG.search(l)` replaced by `TAG.match(l[2:])` (leading only): test_tag_after_other_text (both rows), test_lean_reads_a_non_leading_tag and my test failed.
- TAG widened to any `\(([^)]*)\)` (first group wins): my test failed at "3 tagged" vs "2 tagged" (found a dead first draft; test rewritten so this break fails it).
- `findall` counting every tag on a line: my test failed ("4" vs "3" tagged).
- `docs` removed from TAG: my test failed ("3 tagged" vs "4 tagged").
- Not checked individually: the lean `debug` defer assertion in the implementer's test was not separately mutated.

## Failures
None. No criteria were inexpressible.
