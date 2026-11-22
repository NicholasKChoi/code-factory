# ENG-142 implementer-7 (Re-spec 1 pass)

Status: needs_review
Branch: eng-142-allow-coverage-every-call-on-a-line, tip 6f104fdc443d63ab1e3f0b487da6006f7410e9ac (was b6b790f)
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-142-allow-coverage-every-call-on-a-line
No origin/<branch> ref existed, so no own-commit check applied.

## Files touched
- tests/acceptance/test_allow_coverage.py: added `import json` and `AllowCoverageTest.test_code_repo_rule_is_in_the_base_group_and_written_to_settings` (runs allow.sh with no flags; asserts the rule is printed and in settings.local.json).
- commands/upgrade.md: `code-repo.sh` added to the "Always look up" list, the no-flag list, and a "what each missing rule costs" clause (nested call in the `ticket-lint.py --spec` lint of spec-gate, the ticket agent, and manage.md's low-risk spec check is denied in a drive pass).
- commands/init.md: `code-repo.sh` added to the base group list.
- CHANGELOG.md: entry now says owners re-run `allow.sh` to get the rule.
- docs/guide.md: searched, lists no base-rule set; unchanged. Search of agents/, pipelines/, references/ found no other base-rule list.

## Tests
- `python3 -m unittest test_allow_coverage test_pass_context test_checkout` in tests/acceptance: 201 OK. `bot/tests` unit: 114 OK (37 skipped, discord.py absent).
- Invariant encoded: allow.sh with no flag grants `Bash(bash <scripts>/code-repo.sh *)`, both printed and written.
- Existing tests unchanged; no assertions edited.
- No new acceptance spec file; only an addition to an existing one, run via the single-file module above.

## Doc claims
- upgrade.md: "without the `code-repo.sh` rule the nested call in the `ticket-lint.py --spec` lint of spec-gate, the ticket agent, and manage.md's low-risk spec check is denied in a drive pass" - true per the three prompt lines and the Unverified assumption.
- CHANGELOG: "owners re-run `allow.sh` to get it (`/code-factory:upgrade` reports the missing rule)" - upgrade.md Permissions check now looks up `code-repo.sh` and prints the allow.sh command.

## Bug regression
The rule is absent at base (b6b790f's parent main has no code-repo rule), reproduced by mutation 1 below (rule line deleted from allow.sh equals base behavior). I did not make a separate regress scratch.

## Mutation checks (in scratch mutate-ENG-142, removed after)
Before/after in the task checkout: status listing equal, tracked-diff hash 41da89e504cbed1acf134ec8c64799ee8a426eeb both times. Provisioning: none needed (stdlib python only); test file copied in and committed in scratch.
1. Delete the `code-repo.sh` line in scripts/allow.sh (base behavior): fails at `assertIn("  " + rule + "\n", out)`.
2. Move the rule into the `--with-prs` group (rejected alternative, `rules+=` line 74): fails at the same printed-output assertion.
3. Replace `allow.extend(added)` with `pass` in allow.sh's writer: fails at `assertIn(rule, allow)` (the written-settings assertion).
Each reset with `git checkout -- scripts/allow.sh` then `git diff --exit-code`.

## Lint/build
Lint command (bash -n, py_compile, shellcheck): exit 0. No codegen or build configured.

## Invariants
Rules agree across agents: upgrade.md, init.md, allow.sh header and rules all name code-repo.sh. Merging gated: rule is read-only. Plugin paths portable: unchanged.

## Unverified assumptions added
None beyond the ticket's.

## Out-of-scope findings
None.
