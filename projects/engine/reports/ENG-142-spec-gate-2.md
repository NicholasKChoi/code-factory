# ENG-142 spec gate (report 2)

Verdict: READY

ticket-lint: no errors or warnings.

Checks (read at origin/main):
- Scope is grounded. `CALL`, `collect_calls`, `problems`, and `covers` exist in `tests/acceptance/test_allow_coverage.py`. `scripts/allow.sh` has a `pass-context.sh` sibling rule to place the new one beside. `scripts/code-repo.sh` exists and only reads git config and prints a path.
- The gap is real. `code-repo.sh` appears nested in `$(...)` on exactly three lines (`agents/spec-gate.md:38`, `agents/ticket.md:238`, `commands/manage.md:645`) and has no rule in `allow.sh`. `grep` for other lines with two script mentions found only those three, so the "other uncovered script" clause is a safety net, not a hidden task.
- Criteria are behavioral. None pins a count or a code search. The existing `assertEqual(len(calls), 7)` and the 7-call list are test inputs, not stale pins.
- Tests that depend on the rule set: no existing test compares the full printed rule list. `test_rules_parse_for_every_bash_and_python_rule` and the migration tests use their own rules or spot-check, so the Scope rule for existing tests holds.
- `docs/guide.md:147` already names `code-repo.sh`, and the guide does not list the allow rules. The allow.sh header does list the base scripts and omits `code-repo.sh`, which Scope already covers.
- Invariants: all three named entries exist in INVARIANTS.md.
- Risk standard is right: the new rule is read-only and `criticalPaths` is empty.
- Unverified assumption is listed (permission checker splits `$(...)` into its own subcommand).
- No open questions, no diagrams needed, `On merge: none` is valid, no rule exceptions added.

Notes (non-blocking):
- Existing users need to re-run `allow.sh` to get the new rule. The CHANGELOG entry could say so.
- The header comment in `scripts/allow.sh` is the only prose that lists the base rules, so add `code-repo` there.
