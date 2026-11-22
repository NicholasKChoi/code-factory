# ENG-142 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-142-allow-coverage-checks-every-call-on-a-line.md

Confirmed `tests/acceptance/test_allow_coverage.py` exists on origin/main (last touched by b393358), so the ticket was written.

Summary: Chore, component scripts, Risk standard, about 25 LOC, no dependencies, no diagram. The collector must yield every plugin-script mention on a line, reading each call's subcommand and bare-form only from its own text. Verified at the base that the nested `code-repo.sh` calls (`agents/spec-gate.md:38`, `agents/ticket.md:238`, `commands/manage.md:645`; the item said 615, the line is 645 on origin/main) have no rule in `scripts/allow.sh` and no EXEMPT entry. Once collected they would fail `test_every_prompt_call_is_allowed_or_exempt`. So Scope also adds a read-only base `code-repo.sh` rule to `allow.sh` (a small permission change; `code-repo.sh` only prints a path). It also covers allow.sh docs listing base rules, pinned-rule-set tests, and CHANGELOG. Criteria: two-call line collected, nested-shape test, allow.sh prints the rule, prompts pass.

Lint: ticket-lint passed with --spec. Spec-gate items 1 to 15 and 17 were not run (the ticket is standard risk, so spec-gate runs on it).

Open questions: none. Overlap: none with ENG-141 (manage.md prose only). ENG-130's PR may still change the test file, so the implementer rebases onto it.

Unverified: the assumption that the permission checker evaluates `$(...)` as its own subcommand is listed in the ticket.

No scratch checkout created.
