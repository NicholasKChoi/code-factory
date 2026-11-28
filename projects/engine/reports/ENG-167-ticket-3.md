# ENG-167 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-167-rebased-pr-restarts-babysitting.md

## Summary

**ENG-167, "Restart babysitting on each PR a Rebases push moves"**
- Type and placement: Bug, component commands, Milestone none, Priority high, Risk high.
- Size: LOC about 150, tests excluded.
  - A new `scripts/babysit-start.sh` (about 90 lines) holds the restart decision.
  - `scripts/allow.sh` gets one new base rule.
  - Prose changes in `commands/manage.md`: Rebases, Batch gate step 4, Mode `babysit`, Mode `drive`.
  - The allow lists in `commands/init.md` and `commands/upgrade.md` gain the new script.
  - Also `docs/guide.md` (PR row) and `CHANGELOG.md`.
- Depends on: ENG-166, because both tickets change the `docs/guide.md` PR row.

How the fix works:
- The script takes a Rebases caller (`update-push`, `fixed`, `merge`, `direct`), optional `--in-flight` PRs, and the rebased children bottom-up as `<child>=<sha>`.
- It prints `start #<PR> <child> <sha>` (the lowest child, only when its recorded `openPRs.<PR>.headSha` equals the tip) or `skip: <reason>`.
- Exit codes: 1 read failure, 2 usage error, 3 head mismatch.
- Rebases calls it for every caller except base-behind, after the step's last tip record. That covers both the script path and the rebase-agent path.
- On `start`, the manager runs Mode `babysit`'s normal wait (in the foreground in a drive pass). GREEN merges only through Auto-merge with the Head pin.
- Batch gate step 4 and the FIXED restart now run Rebases before the walk starts.

Criteria: 12.
- Six script acceptance-test criteria (`tests/acceptance/test_babysit_start.py`): lowest child once per stack, `babysit` false, the three covered callers plus the in-flight case, the Head pin mismatch, usage and read errors, and `test_allow_coverage.py`.
- Two prose scenarios: the owner-directed rebase, and the Batch gate order.
- Plus the restart wiring in Rebases, docs and statements agreeing, CHANGELOG, and the invariants check.

## Gaps folded in (spec-gate-2)

1. **Untested hotspots:** the decision (lowest child once per stack, no second walk, Head pin check) is now in `scripts/babysit-start.sh` with acceptance tests. The foreground wait and the merge reuse Mode `babysit`'s existing call and Auto-merge.
2. **Per-caller table:** added to Scope, and the criteria are built from it. I re-traced the cause against the base:
   - The Auto-merge, FIXED, and babysit GREEN callers are already covered.
   - The real holes:
     - A Rebases run that no walk follows. This is the evidence case: `reports/run-20261125-2238.md`, where the rebase agent ran on owner answer Q159 and started nothing.
     - Batch gate step 4 starts the walk before it rebases the PRs above the batch. In a drive pass the foreground walk reaches those children before they are rebased.
3. **Missing prose sites:** added Mode `drive` intro, Batch gate step 4 (both paths), the Auto-merge exit 0 bullet, open-PR pass step 2, the Mode `babysit` intro and ESCALATE bullet, the Rebases exit 0 sentence and the "record ... before any launch" sentence, and the `docs/guide.md` PR row. I confirmed the `scripts/pass-context.sh` header and the matching `commands/manage.md` sentence stay true; edit them only if the new Rebases text breaks them.
4. **Chore budget bullet:** dropped from Scope and moved to Out of scope with the reason.
5. **CHANGELOG:** an `## Unreleased` entry is in Scope.
6. **Criteria:** end states only. The base-prose statement and the "report quotes base prose" criterion are gone.

## Diagrams

A Mermaid flowchart grouped into read, record, and act. A one-line note follows it with the new Batch gate step 4 order.

## Lint

`ticket-lint.py --spec` gives 0 errors and 1 warning (open-question). The warning stands: the owner question is about an edge follow-up (PRs that are never rebased, or whose walk ended at exit 124), not main-path behavior. Spec-gate judged it the same way in spec-gate-2.

High risk, so no self-check list. I ran the item 2, 11, and 17 searches over `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and the tests, and put every site in Scope.

## Open questions

- owner: should reconcile reconsider `in_review` milestone PRs with green checks (a design change to the open-PR pass's `milestone=none` rule), for PRs that are never rebased or whose walk ended at exit 124?

## Overlap

- ENG-166 (spec_ready) may reword the `docs/guide.md` PR row. Depends on is set to ENG-166, and Scope says to read the row at ENG-166's end state. ENG-166 also owns `agents/rebase.md`, which is out of scope here.

## Out-of-scope finding

- A milestone PR that falls behind or conflicts with the base has no automatic rebase. `commands/manage.md` `run` step 0.5 Behind PRs and the `scripts/rebase.sh` fork form take only `milestone=none` `in_review` rows. That is why #211 went `DIRTY` with no checks and needed owner question Q159 (`reports/run-20261125-1906.md`, `reports/run-20261125-2100.md`). It is a candidate BACKLOG item.

## Checkouts

None made.
