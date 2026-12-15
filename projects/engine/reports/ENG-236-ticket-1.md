# ENG-236 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-236-refresh-checks-failed-prs-after-base-moves.md

Summary: Bug, scripts, standalone, risk high (changes the `declines.fires` decision and reconcile order; adjacent to Merging stays gated), about 90 lines of business logic, Depends on ENG-234.

Root cause. `scripts/declines.py` `fires` and `prints` treat `checks-failed` as head-blind and never firing. Nothing changes a PR's head when only the base moved: `manage.md` step 0.5 (Behind PRs) selects only `DIRTY` or `BEHIND` PRs, and a PR with a red check does not read `BEHIND`. A rerun of the old run would reuse its old merge commit, so only a new head helps. The tests pin the defect: the `checks-failed` row in `test_next.py` `MergePickTest` and `test_merge.py` `MergeDeclineHeadTest`.

Fix:
- `checks-failed` becomes head-sensitive like `risk`, `gate`, and `stale-body`. A new head earns one retry, then one new decline line, then it stops firing.
- A new `merge.sh refresh` subcommand does the whole decision: latest decline is `checks-failed`, PR open, `behind_by` above 0, then update-branch pinned to the read head, then wait for the new head.
- manage.md step 0.5 calls it for `milestone=none` rows and records the new head as `openPRs.<PR>.headSha`.
- The docs and script headers that say `checks-failed` never retries are fixed.

Diagram: read/act/record flowchart included.

Criteria: regression pick, head-compare cases, decline repeat rule, once-per-head convergence, `refresh` case table with fake `gh`, `refresh` never merges or readies, manage.md prose, load budget.

Open questions: none. The design choice of update-branch (a merge commit pushed by GitHub) over a rebase was made by the author. Rebase would need `rebase.sh`'s `DIRTY`/`BEHIND` guard relaxed and a prefilter for "behind" that the batched read cannot give.

Unverified assumptions (listed in the ticket): update-branch API behavior (202, `expected_head_sha`, 422 on conflict), compare `behind_by`, and that the update-branch push triggers `pull_request` workflows.

Overlaps:
- ENG-234: same `test_next.py` `MergePickTest` tables, so `Depends on: ENG-234`.
- ENG-235: none (agents/babysitter.md only).
- Lint `sibling-overlap` warnings with ENG-224, 225, 226, 227, 228, 233 stand: `commands/manage.md` and `docs/guide.md` are `hubFiles`; `README.md`, `scripts/next.sh`, `scripts/drive-loop.sh` are named only as search sites for stale wording; `tests/acceptance/test_load_budget.py` with ENG-233 is the shared budget constant (lower only, rebase resolves it).
- The `review-only` lint warning on the manage.md prose criterion stands: it is text no test can run, and the decision itself lives in tested `merge.sh refresh`.
- manage.md has only about 600 bytes of budget headroom, and ENG-234 also edits it. Scope says to replace sentences, not append.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-236-refresh-checks-failed-prs-after-base-moves.md
risk: high
questions: 0
