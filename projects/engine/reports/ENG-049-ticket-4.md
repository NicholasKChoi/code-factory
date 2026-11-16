# ENG-049 ticket re-spec 4 (Re-spec 3 in the ticket)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-049-retro-pick-reconciles-open-prs.md

Verdict: re-spec written, ticket-lint clean. Ready for `needs_rework` on the existing branch
eng-049-retro-pick-reconciles-open-prs (tip a006e40) with Rework 3 (tech-lead).

## Summary

ENG-049 "Reconcile and auto-merge open standalone and docs PRs before a terminal retro pick" (Bug,
commands, Risk high, Milestone none, Depends on none). The tech-lead's untested hotspot is folded in. The
open-PR pass's checks-evidence decision moves out of prose into a new small `scripts/checks-evidence.sh`.
Its arguments are `<host/owner/repo> <pr> <recorded-head> <project-dir> <babysit true|false> [bound-seconds]`.
It reads `headRefOid` from `gh pr view`. A logged `#<pr> babysit: GREEN at <sha>` counts only at the
current head, only when that head equals the recorded head, and only with whole-token PR and SHA
matches. Otherwise it runs `ci-wait.sh` under an internal bound (default 5 min), and only when babysit
is true.

Exit codes:
- 0: qualified
- 3: not qualified, no CI watched
- 124: the bound expired
- 2: usage error
- any other non-zero: passed through from `gh` / `ci-wait.sh`

A failed or empty `gh pr view` fails closed. The script prints a one-line reason and never writes.

The tests go in `tests/acceptance/test_checks_evidence.py`. They cover the tech-lead's 5 cases plus 3
more: the wait qualifies, the wait hits the bound, and `gh pr view` fails.

The bound sits inside the script because the branch's `timeout 300 bash .../ci-wait.sh` does not match
the `scripts/allow.sh` rule `Bash(bash $scripts/ci-wait.sh *)`, so a headless pass would stop for
permission. `allow.sh` now always allows the new script, with an acceptance case.

Other updates: manage.md calls the script, the CHANGELOG entry is updated, the sweep now includes
script lists, and Invariants adds "Plugin paths stay portable". The checks criteria are restated as
(respec 3). The LOC estimate is now 110. The Rework 2 text fix is marked done (1d9efc9).

All other branch work at a006e40 stands.

## Diagrams

The existing read/act/record flowchart is kept. Its checks node now shows the `checks-evidence.sh` exit 0.

## Open questions

none (the tech-lead's waiver option, accepting a prose-only merge path, is not taken: the manager
directed the script approach).

## Overlap

None with open tickets found. Out of scope and noted as backlog: `--match-head-commit` on the
Auto-merge merge (tech-lead note 1), and gating step 3 on `maxMergeRisk` being set (note 2).
