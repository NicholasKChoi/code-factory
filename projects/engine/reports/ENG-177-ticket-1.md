# ENG-177 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-177-cut-ci-time.md

Summary: "Shard the CI acceptance suite and cancel superseded runs". Chore, component scripts, standard risk, about 50 LOC, no dependencies, no open questions. Scope is a new `scripts/ci-shard.py` (prints shard i of n of the sorted `tests/acceptance/test_*.py` modules, so new files are picked up automatically), a `.github/workflows/ci.yml` change (concurrency group with cancel-in-progress for PRs only, and an acceptance matrix job over the shards, with lint and bot unit tests staying in the existing job), and `tests/acceptance/test_ci_shard.py`. Criteria cover shard completeness and disjointness, new-file pickup, bad arguments, the workflow invocation form, matrix-count consistency, cancel behavior, and a recorded CI run.

Diagrams: none (single-component change).

Overlap with sibling tickets: none (ENG-174, 175, 176, 178, 179 touch bot/, discovery.sh, drive-loop.sh, agents/ticket.md). Lint with `--spec` passes. The ticket lists Invariant "Merging stays gated" because the linter matched `scripts/**`.

Note: the existing job is named `check`. If branch protection requires `check` only, the new matrix job's checks will not gate merges until added as required. I could not see the branch-protection settings; this is stated as an Unverified assumption area, not a question.

## Proposed follow-up backlog items (not written as tickets)

1. (chore) Profile the acceptance suite: record per-file and per-test durations (`unittest -v` timings) and report the slowest files; known heavy spots to inspect are the question-bot tests (bot restarts), `test_drive_loop.py`, `test_run_pass.py`, `test_lock.py` (sleeps, polling waits), and repeated fixture repo setup in `tests/acceptance/fixture.py` (ScratchCase).
2. (chore) Speed up the slowest tests found by item 1: replace sleeps and polling with events or shorter bounded waits, share fixture repo setup per class (`setUpClass`) where tests do not mutate it.
3. (chore) Balance the CI shards by measured duration instead of round-robin, after item 1.
4. (chore) Drop CI steps that check nothing the others miss, and cache pip for `bot/requirements.txt`; target under 3 min total with every test still run.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-177-cut-ci-time.md
risk: standard
questions: 0
