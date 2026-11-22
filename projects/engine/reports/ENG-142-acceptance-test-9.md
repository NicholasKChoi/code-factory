# ENG-142 acceptance-test 9

Verdict: PASS, no new tests written.

Tip: 6f104fdc443d63ab1e3f0b487da6006f7410e9ac (no commit by me).

The diff already adds the specs below in `tests/acceptance/test_allow_coverage.py`, and together they cover every criterion observable through a boundary. Duplicating them would add nothing.

- `test_collects_every_mention_on_a_line_with_its_own_fields`: two mentions on one line, each with its own interpreter, sub and noargs.
- `test_each_call_reads_only_its_own_text`: the first call's sub and noargs are not read from the second call's text.
- `test_a_nested_script_is_checked_against_the_rules`: the ticket-lint `"$(bash ...code-repo.sh)"` shape gives 2 calls, one problem when uncovered, none with allow.sh's printed rules.
- `test_code_repo_rule_is_in_the_base_group_and_written_to_settings`: runs `allow.sh` with no flags and checks the rule is printed and written to settings.local.json. A move into a flagged group would fail it.

Criteria not expressible as tests:
- The edits to `commands/upgrade.md` and `commands/init.md` are prompt wording. CLAUDE.md forbids tests on that.
- The unverified assumption that Claude Code evaluates a nested command substitution against the allow rules is not testable in this harness.

Run: `python3 -m unittest discover -s tests/acceptance` in the task checkout, 620 tests, OK (286 s). `commands.acceptanceSetup` is empty. The task checkout was clean afterwards.

Mutation checks: none, because I wrote no tests. I did not rerun the implementer's mutation record. I read the four specs and judged that each assertion can fail against the production code it names. I created no scratch checkout.

Failures: none.
