# ENG-108 spec-gate report 6

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-108-checks-evidence-always-waits.md (after Re-spec 2)
Base: origin/main 5a7c99b (fetched). Judged from file reads at origin/main; no scratch checkout.
ticket-lint (--graph, --spec origin/main): exit 0, no errors, no warnings.

## Verdict

READY

## What changed since gate 4, checked

- The gate-4 gap is closed. The new criterion requires `merge.sh decline <project-dir> <pr> no-green` to exit 2 with `unknown class` on stderr and nothing on stdout. This can fail at the base:
  - `no-green` is in `CLASSES` (scripts/merge.sh line 35).
  - At the base, `decline` with that class and an existing project dir exits 0.
  - The message comes from `usage "unknown class: $class"`, which writes to stderr and exits 2.
  - tests/acceptance/test_merge.py already has `test_unknown_class_is_a_usage_error` (with `flaky`), so a row for `no-green` fits the existing pattern.
- AC4's exact old shapes hold against the new usage of 4 positional arguments plus an optional bound:
  - Five arguments whose fifth is `true` or `false` fail the bound regex `^[1-9][0-9]*$` and exit 2 before any gh call.
  - Six arguments fail the argument-count check.
  - Today's script validates arguments before `gh pr view`, so "no gh call" can be tested.
- Scope now names the manage.md line 1450 clause "PRs stay `in_review` until a human acts", which exists at the base.

## Carried from gate 4 (re-confirmed at origin/main)

- Every quoted line and path in Scope is at origin/main:
  - manage.md lines 1053-1064 and 1419 (`no-green`, exit 3) and line 1450;
  - merge.sh header line 27 and `CLASSES` line 35;
  - templates/REPO.md line 61;
  - checks-evidence.sh header and its exit-3 branch.
- A grep for `no-green`, `checks-evidence`, `never watches CI`, `entirely to humans`, and `until a human acts` finds only the sites Scope names, plus unaffected allow/upgrade references.
- Hotspots (item 16) each have a criterion that names a failing test:
  - the wait when there is no GREEN (AC1, which fails at the base with exit 3);
  - the GREEN head-match rule (AC2);
  - the pin line (AC3);
  - a stale caller failing closed (AC4);
  - the bound and leftover processes (AC7, test_7);
  - the class removal (the new merge.sh row).
- Invariants are named. Decision Q115 is reflected. Open questions: none. Unverified assumptions `none` is correct, since gh is faked and ci-wait.sh is unchanged. On merge is well formed. No migration is needed. There is no overlap with open tickets.

## Notes (non-blocking)

- An old run log may still hold a `not auto-merged: no-green` line. merge.sh's repeat rule reads the class as `\S*` without checking it against `CLASSES`, so the next decline of another class is still logged. Nothing to do.
- The new usage row could join `test_unknown_class_is_a_usage_error` as a table over `("flaky", "no-green")`, per the house table-test rule. That test must also assert empty stdout and `unknown class` on stderr, which it does not do today.
