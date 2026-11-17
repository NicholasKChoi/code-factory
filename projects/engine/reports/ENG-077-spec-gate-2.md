# ENG-077 spec gate

Verdict: READY

Checked at origin/main. The validation loop, the header exit-code paragraph (line 25), and the `numbered` regex `([a-z][a-z-]*)` in scripts/next.sh match the ticket's quotes. The only `next.sh report` callers are in commands/manage.md (lines 158-163, 380, 1079). Their agent names (`<agent>`, `research`, `simplify`) are all lowercase and fit the counted form. agents/, references/, and pipelines/ have none. The existing tests in tests/acceptance/test_next.py use only `ticket`, `review`, `research`, and `spec-gate`, so none breaks. The usage-errors table (`test_usage_errors_exit_2_with_empty_stdout`) is where a rejection row fits, and `test_shared_counter_sequence_routes_pick_and_gaps_together` already covers a hyphenated name.

Gaps: none.

Notes (non-blocking):
- The counted form `[a-z][a-z-]*` also accepts a trailing `-`. The ticket says to use the counted form, so the check should mirror the regex exactly rather than tighten it.
- A criterion could say the check applies only to `report`, so that `gaps <id>` with any id is unchanged. Scope already says this.
- The ticket writes the check as `$3:2` arguments (id and agent) share one loop. The implementer must apply the form only to the agent (`$4`), not the id.
