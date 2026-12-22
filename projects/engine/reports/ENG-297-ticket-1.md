# ENG-297 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-297-port-migration-check.md`

Summary: "Port migration-check.sh to migration-check.py and fail new `.sh` migrations". Component scripts, Feature, M7 (M7.1, M7.2, M7.5, M7.6), risk standard (no criticalPaths entry, no strongModelTriggers hit; the new rule adds enforcement of the migrations invariant and breaks nothing it guards), about 60 lines. Depends on ENG-264, ENG-266, ENG-268, and ENG-272. Criteria cover the model on both impls, the base behavior kept, the new `.sh` above 019 rule with its boundary (019 passes, 020 `.sh` fails, `.py` and `.md` pass, 100 fails, reported alongside other rules), the ci.yml step, the `upgrade.md` text, and the edited existing tests. On merge: REPO.md `commands.lint` `bash scripts/migration-check.sh` to `python3 scripts/migration-check.py`. No diagram (single component). Open questions: none.

Decisions worth a look:
- Added ENG-272 to Depends on (the plan lists only base): ENG-272 edits the header comment of `migration-check.sh`, and this port replaces the whole file, so a modify/delete conflict would not be mechanical. No cycle (ENG-272 depends on 264, 266, 268).
- The >019 rule cannot hold on the old `.sh`, so the ticket requires model states to keep every `.sh` migration at or below 019 and pins the rule in plain tests in `test_migration_check.py`.
- Q1 owner answer: no script or prompt names `migration-check.sh` in a message or caller (searched), so there is nothing to change or parse beyond `ci.yml`, `upgrade.md`, the tests, and lint.
- Docs searched: only `commands/upgrade.md` ("Writing a migration" last sentence) and `ci.yml` name it. It is not in the `allow` table, since CI and lint run it.
- Lint note for the implementer: `commands.lint` still runs the `.sh` until the On merge edit lands, so the criteria tell the implementer to run the `.py` form by hand.

Overlap: none that throws work away. ticket-lint prints many `sibling-overlap` warnings against the other ports. They come from `commands/upgrade.md` (the allow-rule check list that every port edits, a hub under the plan's hub-conflicts rule, resolved by the rebase agent) and from files my Scope lists only as searched-and-unchanged (README.md, CLAUDE.md, templates, `test_allow_coverage.py`). The one real shared file is ENG-268's "Writing a migration" paragraph, handled by the dependency. One lint warning left: the docs criterion is review-checked, which is allowed for prompt text.

Self-check for a standard ticket: skipped (spec-gate runs it).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-297-port-migration-check.md
risk: standard
questions: 0
