# ENG-284 spec-gate report 4

I read `scripts/rebase.sh` and `git grep` results at `origin/main` after `git fetch`. ENG-273, 281 and 283 are not integrated and have no branch, so I did not read their callee ports. I made no scratch checkout.

`ticket-lint` exits with no errors. Its warnings:
- The LOC estimate 420 is above 400. The estimate states why it is one unit (one replay-and-push state machine whose cleanup and `action:` line span every path), which item 6 accepts.
- The `sibling-overlap` warnings name ENG-270, ENG-271 and ENG-272 on shared hub files (`manage.md`, `upgrade.md`, `prs.md`, `README.md`, `test_allow_coverage.py`). The design's port-conflict rule treats these as mechanical conflicts that get no `dependsOn`. This is the same answer as in report 2.

The four gaps from report 2 are closed:
- The model has rows for a git status other than 0 or 1 and for the exception path.
- Callee-name model rows match both the `.sh` and `.py` forms.
- The doc criterion is limited to the Scope item 3 sites.
- SIGINT and SIGTERM are both in the signal criterion.

The new-file mentions now say "new file of item 2".

## Checks

1. Grounded scope: the files that exist at `origin/main` are `agents/rebase.md`, `agents/tech-lead.md`, `commands/{init,manage,upgrade}.md`, `docs/guide.md`, `references/manage/{prs,rework}.md`, `scripts/rebases.py`, and `test_rebase.py`, `test_rebases.py` and `test_allow_coverage.py` under `tests/acceptance/`. A `git grep rebase\.sh` outside `migrations/` finds exactly those files plus `scripts/rebase.sh` itself, so Scope item 3 and the search clause cover every site. `bot/` and `hooks/` name none. `graph.py`, `push.py` and `checkout.py` are not yet at origin, and the ticket says to read them at the PR base.
2. Testable criteria: each is an observable test or model row. None pins a stale count or list, and none searches code.
3. Open questions: none.
4. Invariants: the five named entries match the paths touched.
5. Contracts: names follow the design's "Ported script" contract and the Depends-on tickets.
6. Size and dependencies: stated, see the lint note above.
7. Diagrams: present.
8. Decisions: consistent.
9. On merge: `none`.
10. Risk: `high` is right, because `rebase` force-pushes.
11. Docs: every doc naming `rebase.sh` is in Scope (list above).
12. Input validation: no new trust-boundary schema. CLI arguments are 5 fields or fewer and stay as validated at the base.
13. Correct as written: the base `rebase.sh` has the `ancestor` helper (`rc <= 1` else `stop failed 1 ... "git merge-base --is-ancestor exited $rc"`), the `git rev-list failed` stop, the `rev` helper using `rev-parse -q --verify`, `trap 'exit 1' INT TERM`, and the `cleanup: checkout.sh remove ... failed` line. These match what the ticket quotes. The verify heredoc treats any non-zero `merge-base` status as a failure, which fits the port-keeps-quirks rule.
14. Throwaway work: no open ticket removes or rewrites `rebase.sh` or `rebases.py`.
15. Unverified assumptions: the git, `gh` and lease behaviors are listed.
16. Hotspots: each has a failing test.
    - Push before the full stack check.
    - Bare `--force`, or a lease without the expected value.
    - A conflicted child pushed.
    - Scratch removal skipped on any exit.
    - Signal path.
    - Unexpected git status read as "no".
    - Exception path.
    - Verify matched by author, date and message.
    - `headSha` record after the `pushed` line.
17. Rule exceptions: the ticket adds none.

## Notes

- The implementer must wait for ENG-273, 281 and 283, since the base `rebase.sh` must already call the `.py` callees.

## Verdict

verdict: READY
