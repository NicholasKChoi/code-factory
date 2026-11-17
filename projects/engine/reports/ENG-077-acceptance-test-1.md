# ENG-077 acceptance-test 1

PASS. Tip baacdb3. No tests added, no commit: the implementer's two tests already cover the criteria.

Tests (tests/acceptance/test_next.py, NextTest), all passing:
- test_report_rejects_an_agent_the_counter_never_counts: exit 2, empty stdout, stderr names the agent, for Review, review2, -review, 2fa, re_view, "re view". Criterion 1.
- test_report_accepts_a_hyphenated_agent_and_numbers_it_as_before: spec-gate gives ENG-1-spec-gate-2.md. Criterion 2.
- Existing next.sh tests unchanged and passing (23 in test_next.py). Full `commands.acceptance` run: 339 tests OK. Criterion 3.
- Header comment (criterion 4) read in the diff: it states the counted form.

Mutation checks (each undone with `git checkout -- scripts/next.sh`; `git diff --exit-code` clean):
- scripts/next.sh:42, regex changed to disallow `-`: the hyphenated-agent test failed with `2 != 0` and the stderr rejection message. The shared-counter test also failed.
- scripts/next.sh:42, check replaced with `true ||`: the rejection test failed with `0 != 2` for all 6 agents.

Callers (grep of agents/commands/references/pipelines): the only agent names passed are `research` and `simplify`, plus `<agent>` placeholders. All are in the counted form.

Not expressible: none.
