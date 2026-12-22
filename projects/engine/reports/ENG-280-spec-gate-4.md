# ENG-280 spec-gate report (4)

Ticket `tickets/ENG-280-port-merge.md` with Re-spec 1, read against `origin/main` after a fetch. No scratch checkout and no test run.

Lint: `ticket-lint.py --graph --spec` reports no errors. It reports `sibling-overlap` warnings only (see Notes).

## Checks
- **Previous gap closed**: report 2 had one gap, that item 6's catch-all rename would rewrite `test_python_allow_rules_migration.py`. Item 6 and Out of scope now exclude that file and its `merge.sh` rows, with the reason (frozen migration 020 input).
- **Grounded scope**: `git grep merge.sh` at `origin/main`, outside `migrations/`, finds only the files the ticket lists. These are the prompts in item 5, the script docstrings in item 3, and the tests in item 6. The one extra file is the excluded migration test. `scripts/merge.sh` still exists, as expected.
- **ENG-277 dependency**: ENG-277 is not integrated (`needs_spec` in the graph). Its ticket edits `merge.sh` so its two call lines and its fallback texts name `merge-message.py`. The ticket's `.py` texts, the Unverified assumptions entry, and the model's origin at this PR's base all assume that.
- **Criteria**: each is observable by a test (a logging `gh` stub, stdout and stderr, exit codes, the model check). The doc-wording search criterion covers prompt text only, which is allowed.
- **Risk is high**: it matches the template. The hotspots are the order of ready, merge and clean, the base check, the pin and `--admin`, argv quoting, and the head-moved diagnostic. Each has a failing-test criterion (2 to 6).
- **Invariants, contracts, On merge (`none`), Unverified assumptions, diagrams, size (220 LOC)**: fine. No exception clause is added against an existing rule.

## Notes
- The base `merge.sh` reads the PR base with `gh pr view ... --json baseRefName -q .baseRefName`. Scope says only `--json baseRefName`. The model pins whichever form is used, so this is not a gap.
- The `sibling-overlap` warnings are against ENG-297, 299 to 306 and 307, mainly on hub files (`commands/manage.md`, `commands/upgrade.md`, `references/manage/prs.md`, `scripts/gate.py`). They are edits to different lines. The ticket already says to edit what is left after rebasing, so parallel work is acceptable.

## Verdict
verdict: READY
