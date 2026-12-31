# ENG-326 ticket report

Ticket: `/home/user/code-factory/.claude/code-factory/projects/engine/tickets/ENG-326-guide-cloud-session-trial-lessons.md`

"Document the first cloud trial's lessons in the guide": Docs, component `commands`, risk low (owner direction), about 10 prose lines in `docs/guide.md`, no dependencies. Suggested branch `eng-326-guide-cloud-session-trial-lessons`. Criteria cover claims (a), (b), (c), and that only the guide changes. No diagrams. Open questions: none.

## Check of (a)-(c) against origin/main (f8758be)

All three are kept. The guide's cloud section states none of them.

- (a) Relayed approval: not in the guide. No code in the repo implements it; it rests on the owner's trial report, so it is listed under Unverified assumptions.
- (b) Denied merge: not in the guide. The prompts handle the denial (`references/manage/prs.md`; `commands/manage.md` "Denied call"), and `scripts/reconcile.py` `run` records a merge made on GitHub. The ticket adds two conditions for the merge to work: mark a draft PR ready first, and merge a stack bottom up (reconcile reports PRs to rebase only for a merge into the base branch).
- (c) Root: not in the guide. `references/common.md` "Tests" and `agents/acceptance-test.md` support it: the skip needs its condition stated under `REPO.md` `## Tooling gaps`.

## Self-check (spec-gate items)

1 ok; 2 ok (review-checked, text no test can run); 3 ok (none open); 4 changed (named the three entries the lint matched); 5 n/a; 6 ok; 7 ok; 8 ok; 9 ok (none); 10 ok (low, as directed); 11 ok (searched `docs/`, `README.md`, `commands/`, `agents/`, `pipelines/`, `references/`, `scripts/`, `templates/`, tests; no statement becomes untrue); 12 n/a; 13 ok; 14 ok (no sibling-overlap warning); 15 ok (four listed); 17 n/a (no exception added).

## Lint

`ticket-lint.py --graph --spec` exits 0. The two `review-only` warnings stand: both criteria are about doc text no test can run. The Invariants field names three entries only because the lint matches files that Scope reads; only `docs/guide.md` changes.

## Out of scope finding

`scripts/reconcile.py` header: with `REPO.md` `humanReviewSignal: approve`, its `gh pr view` call is GraphQL and fails in a cloud session. The guide's cloud section does not say so. It affects only repos using `approve` (this repo uses `undraft`); it is not in the ticket.

## Verdict
verdict: WRITTEN
ticket: /home/user/code-factory/.claude/code-factory/projects/engine/tickets/ENG-326-guide-cloud-session-trial-lessons.md
risk: low
questions: 0
