# ENG-234 ticket report (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-234-merge-retry-milestone-prs.md

Summary: "Retry Auto-merge for milestone PRs the Batch gate never judged". Bug, component scripts, Milestone none, risk high. Size is about 45 business-logic lines, plus prose and test rows. Depends on: none. Read at origin/main 1da0579. The four spec-gate-2 gaps are folded in.

- **Stack hotspot (gap 1)**: the stack decision now lives in tested code, in two places.
  - `scripts/next.py` `read_graph` no longer names a candidate when any of its `dependsOn` rows is in the graph and not `integrated`. A `dependsOn` id with no graph row does not hold it back. So no two named candidates stack, and a child never gets a repeating `stack` decline.
  - `scripts/merge.sh run` now refuses a PR whose GitHub base is not REPO.md `baseBranch`. It also refuses when the base read fails or `baseBranch` is missing. In each case it prints the existing `merge-failed` exit 3 line and makes no `gh pr ready` or `gh pr merge` call. This covers every Auto-merge caller, including a Rebases retarget step that failed.
  - New criteria name the tests in `MergePickTest` and `MergeRunTest`, and the mutations those tests must catch.
- **Rebases in the open-PR pass and Mode `merge` (gap 2)**: Scope now covers the following.
  - The open-PR pass considers candidates bottom-up and reads `stack` from `dependsOn`.
  - The Auto-merge Rebases caller runs after a merge. The rebase-agent launches it names are allowed in that pass and in Mode `merge`.
  - A child the rebase agent aborts follows Rebases' existing rule, and a `(rebase)` rework waits for a gate pass.
  - A child merged in the same pass is judged and pinned by its own step 3 `checks-evidence.sh` call at its rebased head. Auto-merge's exit 0 "wait on the next PR's checks" applies to the Batch gate only.
- **Dependencies (gap 3)**: stated in Scope. `commands/manage.md` and `docs/guide.md` are REPO.md `hubFiles`, so no `Depends on` is set. No open M5 ticket edits `next.py`, `merge.sh`, `pipelines/retro.md`, the `test_next*`/`test_merge` tests, or `MANAGE_LIMIT`. The ticket must not grow `manage.md`, so the 628-byte headroom the M5 tickets count on is untouched. It lowers `MANAGE_LIMIT` only if the file shrinks.
- **Docs criterion (gap 4)**: Scope now names each doc site: the guide's two Fresh-session loop sentences, `pipelines/retro.md` Intake, and the `next.py` header. The criterion covers every searched location, and Context records that the search found nothing in README, agents, references, or the script comments.
- **Criteria**: the existing ones cover unconsidered, retryable and final declines, lean, a bad pr cell, the property model, docs, and the budget. New: the `dependsOn` hold-back and the `merge.sh` base guard.

Diagram: one read/act/record flowchart. It now shows the `dependsOn` hold-back and the `merge.sh` base check.

Open questions: none.

Overlap: none that throws work away. ENG-236 and ENG-237 depend on this ticket. ENG-236 and ENG-237 are being re-specced in parallel and may need to account for the `merge.sh` base guard and the `next.py` hold-back.

Lint: `ticket-lint.py --graph --spec` exited 0 with no errors. Warnings left standing:
- `sibling-overlap` on `commands/manage.md` and `docs/guide.md` with ENG-224, 225, 226, 227, 228, and 233. Both files are REPO.md `hubFiles`, whose conflicts the rebase agent resolves, so no `Depends on` is set. A dependency the other way would also stall ENG-225 and ENG-228, which are the milestone PRs this bug strands.
- `sibling-overlap` on `tests/acceptance/test_load_budget.py` with ENG-233. ENG-233 only names the file: its criterion says its diff touches `docs/guide.md` only and keeps `MANAGE_LIMIT` as it is. So the two tickets are disjoint on that file.
- `review-only` on the doc criterion (criterion 8). It is about prompt and doc text, which no test can run.

Earlier warnings on `README.md`, `scripts/next.sh`, `scripts/run-pass.py`, `scripts/drive-loop.sh`, and `tests/acceptance/test_drive_loop.py` were cleared: those files were only searched, so they now appear in Context, not Scope.

Self-check items: skipped; the ticket is high risk, so spec-gate runs them.

Scratch: no checkout was made. I read base files with `git show` into `/tmp/ticket-ENG-234`. I started no processes.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-234-merge-retry-milestone-prs.md
risk: high
questions: 0
