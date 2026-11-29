# ENG-177 spec gate (report 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-177-cut-ci-time.md

ticket-lint (with `--spec`, `origin/main`) exits 0 with no errors or warnings. Read `origin/main:.github/workflows/ci.yml`, `tests/acceptance/`, `fixture.py`, `REPO.md` and `INVARIANTS.md`.

## Checks that pass

- Grounded scope: `ci.yml` exists with a single `check` job. The new files are marked new. `py_compile scripts/*.py tests/acceptance/*.py` in lint already covers the two new files.
- Dependencies and size: no dependencies, about 50 LOC, within bounds.
- Risk: `standard` is right. No `criticalPaths` symbol is touched, so item 16 does not apply.
- Invariants: "Merging stays gated" is listed (linter match on `scripts/**`), and no criterion contradicts it.
- Open questions, decisions, on-merge, contracts, input validation, throwaway work: nothing found.
- Bot dependencies: the matrix job needs no `discord.py`. The only acceptance file that touches the bot, `test_question_bot_stale.py`, uses a fake venv python.
- Item 17: the ticket adds no exception clause against a rule stated elsewhere.

## Notes

- Context says "45 acceptance files". `origin/main` has 44 `test_*.py` files, and the new test makes 45. Say "about 45" or drop the number. The 532 s figure is the same kind of stale number, and Context does not pin it as a criterion.
- Branch protection is out of scope. The job name `check` is unchanged, but the new matrix checks (`<job> (0)`, ...) only gate merges if required. REPO.md has `autoMerge.requireChecks: true`, so the factory's own merges wait on them anyway.

## Spec gaps

- Acceptance criterion 5 and Scope (workflow parsing) - the criterion asks a test to parse `ci.yml` and compare the matrix values with the count passed to the script. Nothing in the repo uses a YAML library: `rg yaml tests scripts` finds none, and `schemaLibrary` is empty. The ticket says `ci-shard.py` is stdlib only, and `setup-python` does not ship PyYAML. An implementer must either add a dependency or hand-parse YAML with a regex, which is a guess. Proposed fix: design out the duplicated count. For example, the workflow defines the shard count once (one `env`/matrix source, with the script call reading the same value), or the matrix is derived from one place. Then state the criterion as a text-level property on `ci.yml`, such as "the count passed to `ci-shard.py` and the number of matrix indexes come from one definition". The criterion must say which parse approach is allowed (stdlib regex over the file).
- Acceptance criterion 6 (cancel behavior) - it is confirmed only by watching real runs, and the ticket correctly lists the Actions behavior as an unverified assumption. The config half is testable and not stated as a criterion: the concurrency group and the `cancel-in-progress` condition. A push to `main` must not cancel, and a PR push must. Proposed fix: add a criterion that a test over `ci.yml` text finds a workflow-level `concurrency` whose `cancel-in-progress` is conditioned on the event being a pull request, and whose group differs per PR ref. Keep the live-run check as the unverified-assumption confirmation.
- Acceptance criterion 7 - "well below the serial 532 s" is vague, and the figure is a hand-recorded value that goes stale. Proposed fix: replace it with a rule. All shards pass, and the slowest shard's duration is lower than the serial acceptance step's duration on the base run (the implementer records both, linking the runs). This is a measured comparison, not a pinned number.
- Docs (item 11) - REPO.md `## CI behavior` says CI runs "lint ..., unit, and acceptance (about 1 minute)". It describes the exact steps this ticket splits, and the ticket's claim "Search found no other doc describing the CI steps" is wrong. Proposed fix: add the REPO.md CI behavior paragraph to Scope and update it to say acceptance runs as parallel shards in a separate job. Drop the stale timing claim. Say whether this is done under `On merge`, since REPO.md lives on the state branch. If the implementer cannot edit it, list it under `On merge`. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 4 owner=0 mechanical=1
