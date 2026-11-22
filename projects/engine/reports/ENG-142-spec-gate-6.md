# ENG-142 spec gate (report 6)

Verdict: READY

ticket-lint: no errors or warnings. Read at origin/main.

Checks:
- Grounded: `CALL`, `collect_calls`, `problems`, `covers`, `AllowRuleTest.test_base_group_allows_pass_context_and_drive_cost`, the `allow.sh` header and base `rules` array exist. `code-repo.sh` appears only on the three `ticket-lint.py --spec "$(bash ...code-repo.sh ...)"` lines (agents/spec-gate.md:38, agents/ticket.md:238, commands/manage.md:645) and has no rule.
- Cause is right: `CALL`'s `rest` group consumes to end of line, so `finditer` skips the second mention. The first call's subcommand regex does not match the text before the second mention (`--graph`), and the nested call's prefix check (`$(` before `bash`) is not a PREFIX_BREAKER, so the new collector flags only the missing rule.
- Statements of the base rule set missing `code-repo.sh`, all in Scope: `scripts/allow.sh` header (line 9), `commands/upgrade.md` lines 31, 40, 55-56 (lookup list, no-flag list, cost sentences), `commands/init.md` line 170. `docs/guide.md` lists no rules (only component script columns; line 147 already names `code-repo.sh`). No agent, pipeline, or reference lists the rule set.
- Existing tests: header tests in `test_checkout.py`, `test_checks_evidence.py`, `test_merge_message.py` only assert that a name appears; none pins the full printed rule list, so the Scope rule for existing tests holds. The no-flag test criterion names its flag-group property and is modelled on an existing test.
- Criteria are behavioral; no pinned counts or code searches. The doc-statement criterion is a doc-wording check, which is allowed.
- Risk standard is right (read-only rule, no criticalPaths). Unverified assumption listed. Invariants exist. No open questions, On merge `none` is valid, no rule exceptions added, no input validation, no overlap with other tickets.

Notes (non-blocking):
- The CHANGELOG entry could tell owners to re-run `allow.sh` (or `/code-factory:upgrade`) to pick up the rule.
