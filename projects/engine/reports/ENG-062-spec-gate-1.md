# ENG-062 spec-gate 1

Verdict: NEEDS_SPEC

Read at origin/main (after `git fetch origin`): commands/manage.md Load state (lines 17-77), Fallback list, init.md state-version line, scripts/state-version.sh, tests/acceptance grep. No scratch checkout made.

## Gaps

1. **Scope / Context, exit 2 handled as a denial** - The ticket lumps "exit 2 (no REPO.md)" with a denied call and gives both the `allow.sh` item and a `blocked` end. Exit 2 is not a permission problem: `allow.sh` does not fix a missing REPO.md. manage.md New project already says what a missing REPO.md means ("tell the user to run `/code-factory:init` and stop. Under `claude -p`, end with `blocked: new project needs an interactive session`"), but only when `$PROJECT_DIR` is missing. With exit 2 and an existing `$PROJECT_DIR` nothing is said. An implementer must guess which rule wins and what the item names. Fix: split the cases. Denied call: `allow.sh` item. Exit 2: point at `/code-factory:init` (reuse New project's wording, do not contradict it). Any other nonzero exit: the item quotes the script's printed message, like the Fallback's "plan error" bullet. State the precedence between this and New project.

2. **Scope, `blocked:` line unspecified** - "ends `blocked`" has no text. The Fallback uses `blocked: state upgrade required`, which is wrong for an unknown version (the `/code-factory:upgrade` advice does not apply to a denial), and the ticket says only to "check the wording agrees" with it. Fix: require a reason line that names the cause (for example the denial of the state-version call), distinct from `state upgrade required`, and state it in the ticket or say the implementer picks it and every other statement of the blocked reasons list (Final summary / Handoffs) is updated.

3. **Scope, `questionBoard` false under `claude -p`** - The ticket covers only `questionBoard` true (handoff) and interactive. The Fallback has the same silent gap, but this ticket is the one adding a new branch. Fix: say what happens then (end `blocked: <reason>` with the reason in the final output, no handoff item).

4. **Scope, "extend the Fallback bullet" vs the Fallback's own preconditions** - The Fallback is introduced as "migrations left ... for what `state-version.sh` last reported pending" and tells a lock-holding pass to release. A first-call denial reports nothing pending and holds no lock, so extending that bullet either needs the intro reworded or the item text lives in Load state. "Smallest edit" is left to the implementer, and the two choices give different Fallback semantics. Fix: decide: put the fail-closed rule in Load state and have it point at the existing allow.sh bullet; reword the bullet to "a denied `upgrade-plan.sh` or `state-version.sh` call (including Load state's first call)".

5. **Risk** - `standard` looks understated. The change adds a failure branch to the manager's Load state control flow, which orders the first call before the lock and decides whether any mode runs. PROJECT.md strongModelTriggers include "changes an existing core control loop or state machine" and "order of operations a result depends on"; the ticket also lists two adjacent invariants. ENG-051, which wrote this text, was `high`. Fix: set `high`, or state why this is prose-only text outside the loop.

6. **Acceptance criteria, test dependence** - Fine: no test greps manage.md for this text (the acceptance tests exercise state-version.sh and upgrade-plan.sh only). No change needed.

## Passed checks

Grounded scope (Load state, Fallback bullet, init.md exist; init.md line is in an interactive init). Criteria are scenario-based and quote no stale numbers. No open questions. Contracts: none introduced. On merge `none` is valid. Docs: the Handoffs/Final summary blocked-reason lists should be grepped by the implementer for the new reason (see gap 2). Validation, unverified assumptions (denial is a platform behavior, but the ticket's fix is prose and `none` is defensible) and dependency checks pass. No throwaway overlap with open tickets (ENG-050, ENG-060 touch other files).

## Notes

- The acceptance criterion "must not let a denied or empty result read as a current state version" is hard to observe for a prose change; reviewers will compare text. Acceptable, but name the required text elements (the stop, the item content, the blocked reason) rather than hoping the reviewer infers them.
- Criterion 4 asks the implementer's report to quote the base prose; that is a report requirement, not an acceptance outcome of the change. Consider dropping it from the criteria.
