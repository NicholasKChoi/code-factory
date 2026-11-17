# ENG-073 spec gate 1

**Verdict: READY**

Checked against origin/main (after `git fetch origin`).

- Grounded scope: `scripts/allow.sh`, `tests/acceptance/test_allow_coverage.py` and the five EXEMPT `gap:` entries exist as described. The call sites cited in the ticket match: `manage.md` lines 135, 415, 422, 721, 734; `pipelines/discovery.md` line 20; push.sh callers in `agents/{tech-lead,rebase,babysitter,debugger}.md` and `pipelines/debug.md`. The init.md `--with-prs` bullet (line 170) and the manage.md denial paragraph (line 1261) say only `gh pr create`, so the doc fixes are real.
- Script claims match the headers. next.sh is read-only with exit 0 or 2. fold-knowledge.sh stages and commits nothing and exits 1 when `projects/` is missing. question-bot.sh has the `start` subcommand and the owner-only others. push.sh passes arbitrary args (`--delete`, `--force-with-lease`), so putting it under `--with-prs` and not the base is supported.
- Tests that pin allow.sh output are listed and stay valid. `test_checkout.py` checks idempotence and `gh pr` absent without flags. The header tests in `test_checkout.py`, `test_checks_evidence.py` and `test_upgrade_plan.py` split on `Always allowed:` and `--with-run`, so the header edit must keep the new names before the first `--with-run` mention inside that section. The ticket already says to update the header list in place.
- The coverage test's `RULE` regex (`[a-z]+` sub, optional ` *`) parses `question-bot.sh start *`, and `covers` handles the sub-scoped rule. The existing prefix-breaker scan runs before the exempt check, so un-exempting adds no new prefix failures.
- No open questions, no invariants touched, no contract changes, no throwaway overlap. The ticket restricts upgrade.md and migrations to out of scope with reasons.

## Notes (non-blocking)

- The `--with-prs` bullet will now cover rebase, babysitter and debug pushes, not only the tech-lead's draft PR. The manage.md denial paragraph keys on the tech-lead reporting `gh pr create` denied. The ticket already says a denied `push.sh` should lead to the same flag; the implementer should word that sentence so it covers any agent's push denial.
- Existing owners who already ran `allow.sh` get the new rules only by rerunning it. `upgrade.md`'s permission check does not detect the new rules; the ticket puts this out of scope on purpose, so consider a BACKLOG item.
- The "no doc claims `--with-prs` allows only `gh pr create`" criterion is a wording check over docs. That is acceptable under the search-for-docs rule.
