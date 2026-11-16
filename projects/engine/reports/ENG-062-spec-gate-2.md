# ENG-062 spec-gate 2

Verdict: READY

Read at origin/main a62eb1f (after `git fetch origin`; main moved from ba7f9db with #107, which did not change the quoted prose): commands/manage.md (Load state, Fallback, New project, Manager lock, Handoffs), commands/init.md, scripts/state-version.sh, scripts/locate.sh. No scratch checkout.

## Respec 1 gaps, all closed

1. Exit 2 vs denial: split into denied (allow.sh via the Fallback bullet), exit 2 (defers to New project's `/code-factory:init` rule, precedence required, one statement of the rule), other nonzero (script's message). Matches state-version.sh (exit 0/1/2, `no REPO.md in <dir>`).
2. `blocked:` reason: required to name the failed state-version check and differ from `state upgrade required`; wording left to the implementer, which is fine because no script, test, agent, or pipeline parses `blocked:` lines (git grep at base over scripts, tests, agents, pipelines, references, bot, templates finds none).
3. `claude -p` with `questionBoard` false: specified (no item, same reason line, item in the final output).
4. Fallback vs Load state: rule lives in Load state; Fallback bullet only reworded; intro and lock-release sentence untouched.
5. Risk is `high`.

## Checks passed

- Grounded: the quoted prose exists. The Fallback bullet "a denied `upgrade-plan.sh` or `state-version.sh` call" and the Handoffs phrase "at once before the pass stops (Load state)" match the base (the latter wraps a line). The first call sits before any lock and the text after it starts at "When `state-version.sh` exits 1".
- Criteria are scenario outcomes with no pinned counts or quoted names. No test reads manage.md prose, and the ticket's no-test-dependence claim holds.
- Invariants are listed and not contradicted. Contracts: none introduced. Open questions: none. On merge `none` is valid. init.md's state-version line (exit 1 only, interactive) stays consistent.
- No overlap with open tickets. Unverified assumptions `none` is defensible for prose.
- Docs: Handoffs and the three inline `blocked:` lines are all in Scope, with a re-grep required after the edit.

## Notes (non-blocking)

- Under `claude -p`, exit 2 on an existing `$PROJECT_DIR` would end with `blocked: new project needs an interactive session`, which reads oddly for an existing project. The ticket allows rewording New project's rule to cover both, so the implementer may choose a reason that fits both.
- `questionBoard` lives in PROJECT.md. A denied first call with `$PROJECT_DIR` missing (new slug) has no board to file to; treat it as the `questionBoard` false path (no item, reason line, item in the final output). Worth a clause, but an implementer reading "file nothing when there is no board" will get there.
- The criteria about the "no lock is held, nothing released" statement and the "denied or empty result never reads as current" statement can only be checked by reading the text. The ticket's Context already tells review how to treat the prose-only record.
