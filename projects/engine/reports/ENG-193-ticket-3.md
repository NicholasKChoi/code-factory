# ENG-193 ticket report 3

Re-spec 1 of `tickets/ENG-193-no-env-skip-in-acceptance-specs.md` (Chore, standard, no deps, 0 open questions).

Folded in both mechanical gaps:
- Verdicts: a setup-caused skip is a BLOCKER in suite and acceptance-test (no `fail:` line, since environmental is a FAIL class). A permitted, stated skip is PASS with the skip listed in suite. In acceptance-test it is listed and does not block. In implementer it is reported as skipped with its condition, not `blocked`. `commands/manage.md` routing is unchanged.
- Setup and tests run in one `run.sh` command, setup first, in suite, acceptance-test and implementer. Criteria updated and tagged (respec 1).
- The discord.py skip case is stated: in scope only when `shellSetup` can install it, with no REPO.md change.

Lint: 0 errors, 4 review-only warnings (prose criteria, which stand). No diagrams. No overlap with other tickets.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-193-no-env-skip-in-acceptance-specs.md
risk: standard
questions: 0
