# ENG-132 spec gate (report 4)

Verdict: READY

ticket-lint printed no errors or warnings. Spot-checked at origin/main: the quoted manage.md sentences (line 830 Lean clause, line 1212 "Skip `low` risk tasks"), the `simplify-proof.sh` entries in init.md line 169 and upgrade.md lines 31, 39, 50, the allow.sh header "Always allowed" list, and test_allow_coverage.py (its CALL regex and rule parser handle `bash .../batch-risk.sh *` with no subcommand token, so the test fails until the rule exists).

Report 2's gap is closed. The fail-closed decision (unknown risk word counts as `high`, exit 0, stderr warning) now lives in the script and has table rows in the criteria. Exit 2 is limited to no arguments or an odd count, and has its own criterion. The manager's own fallback is limited to a non-zero exit or a denial. The denial case is covered by the allow-coverage criterion. The Overlap paragraph now says ENG-123 is integrated.

Items 1-17 pass. Specific notes:
- Item 16: the decisions that were prose-only are now script output pinned by tests. What remains by-reading is that the manager passes the script's lines through unchanged, which is a thin pass-through and not a decision.
- Item 17: no new exception clause is added. Every statement of the changed skip-on-`low` and tech-lead-model rule is listed in Scope and the search criterion.
- Item 15: the one unverified assumption (the Agent tool's per-launch model override) is listed.

## Notes

- The stderr warning format is specified only as "names the branch and the word", which is fine for a test that checks both appear.
- Tests must pass the empty-string risk as a real empty argv element. The criterion already names that case.
