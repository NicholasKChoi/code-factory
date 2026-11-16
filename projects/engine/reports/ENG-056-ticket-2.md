# ENG-056 ticket report 2 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-056-auto-merge-match-head-commit.md
Base read: origin/main f774eafb4949727b376ff1990f361b0b3dd87bbb (commands/manage.md Auto-merge, Batch gate step 5, Recorded PR head, Rebases, babysit, Open-PR pass; scripts/checks-evidence.sh output lines).
Lint: `ticket-lint.py` exit 0, no errors.

## Summary

ENG-056 "Pin Auto-merge's `gh pr merge` to the head its checks evidence judged", component commands, Bug, Risk high, ~35 prose lines in commands/manage.md plus CHANGELOG, no dependencies. The five spec-gate-1 gaps are resolved per the proposed fixes:

1. `requireChecks` false: the pin is the recorded `openPRs.<PR>.headSha` (filled per Recorded PR head when absent, read before the conditions are judged); the open-PR pass still pins it.
2. Open-PR pass with `requireChecks` true: the pin is the SHA after `qualified at` on the one output line of the qualifying `checks-evidence.sh` call, from that same call's output (checked against the script: `#$pr: qualified at $head (...)`, head validated `^[0-9a-f]{7,64}$`).
3. Any non-permission `gh pr merge` failure: not auto-merged this call, no retry, no `--admin`; reason carries the stderr first line and, from a diagnostic-only `gh pr view --json headRefOid`, "head moved from <pin> to <new>" when it differs. The diagnostic head is never a pin and never recorded as `headSha`.
4. PR state: `gh pr ready` runs first, so a failed-merge PR stays ready for review and open, not re-drafted; "stays draft" is reworded to cover only PRs that failed a condition before `gh pr ready`, and open-PR step 5's "(a draft stays draft)" must agree. Every caller, babysit GREEN and Batch gate step 5 included, logs `needs-you: #<n> not auto-merged: <reason>`.
5. Batch gate step 5 and babysit GREEN: the recorded head is the pin even when ci-wait passed on a newer head; the merge then fails closed. Added as its own scenario criterion.

Criteria 2, 3, 5, 6 are tagged `(respec 1)`; `## Re-spec 1 - 2026-11-16` appended.

## Diagrams

None (single component, no diagram required).

## Open questions

none

## Notes

- Out of scope previously listed "`not auto-merged:` log form for all callers" as a separate backlog item; gap 4 needed the babysit logging answered, so this ticket now covers that log line for every caller and the item was dropped from Out of scope. BACKLOG.md holds no Auto-merge items today, so no overlap remains; the Source notes the original entry is gone.
- Grep of `gh pr merge` over commands, agents, pipelines, references, README, scripts at base hits manage.md (Auto-merge), init.md and allow.sh (permission rules, no change needed), and upgrade.md (a permission-rule check, no change needed).
- No overlap with other tickets found; no scratch checkout used.
