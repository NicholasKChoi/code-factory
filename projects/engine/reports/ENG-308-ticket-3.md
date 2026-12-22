# ENG-308 ticket report 3

Re-spec 1 of `tickets/ENG-308-ci-lint-python.md`. Both spec-gate gaps were `[mechanical]`, so I applied each stated fix without re-exploring.

- Replaced the hand-counted "19 frozen `.sh` migrations" with the rule "every `.sh` file under `migrations/`, at least one exists". I changed both places that carried the count: Unverified assumptions and Scope 1.
- Scope 1 no longer lets `migration-check.py` fold into the lint step. It stays in the "Migration numbers" step, which keeps its name, and runs once.
- Scope 5 now names `test_migration_check.py` as a reader of `ci.yml` that must stay green with its assertions unchanged.
- Appended `## Re-spec 1`.

Lint exited 0 with one warning. It is the review-only warning on criterion 4, which covers CLAUDE.md prose that no test can run, so it stands. There are no open questions and no diagrams. Risk is `standard`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-308-ci-lint-python.md
risk: standard
questions: 0
