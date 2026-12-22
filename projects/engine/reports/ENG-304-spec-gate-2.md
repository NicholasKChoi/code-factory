# ENG-304 spec-gate report

Read at `origin/main` (fetched). `code-repo.sh` printed `/home/choin/git/code-factory`. `ticket-lint.py` exited 1: one error and about 90 `sibling-overlap` warnings. The error is the `scripts/allow.sh` path in Scope item 3, which does not exist at the base. I made no scratch checkout and judged from file reads.

## Notes

- The 90 `sibling-overlap` warnings are almost all one-line edits to `commands/manage.md` (a hub file), `commands/upgrade.md`, `README.md` and `test_allow_coverage.py`. Each is a distinct line, so the rebase agent resolves them and they need no ordering. The exception is ENG-283, which is gap 3 below.
- ENG-269 (`code-repo.py`) is still `needs_spec`, so `scripts/code-repo.py` is not at the base. The ticket depends on it, so this is fine, but it cannot start before ENG-269 integrates. `plugin.script_cmd` is at the base, so item 2's call is grounded.
- Grounded at the base:
  - `pull-main.sh` and its header match the ticket's description.
  - `commands/manage.md:669` and `commands/upgrade.md:68` are the only doc mentions of the script. `README.md`, `references/`, `agents/`, `pipelines/`, `templates/`, `hooks/` and `bot/` have none.
  - `tests/acceptance/test_pull_main.py` (`SCRIPT`) and `test_allow_coverage.py:157` are the only test mentions of the file name.
  - `modelcheck.BASE_NAMES` already lists `pull-main`.
  - `allow.py` emits the `.py` rule always and the `.sh` rule only while the file exists, so its `("pull-main", " *")` table entry needs no edit.
  - `fixture.run` runs a `.py` path under `sys.executable`, so the "no exec bit" criterion is satisfiable.
- `test_drive_loop.py:60` has a comment saying "pull-main". It does not name the `.sh` file, so it needs no edit.
- Risk `standard` is right: no `criticalPaths` entry or `strongModelTriggers` item applies. Items 12, 15 (assumptions are listed), 16 (not high risk) and 17 (no exception clauses) are clean.

## Spec gaps

- Scope item 3, "Other mentions" - names `scripts/allow.sh`'s table line, but that file does not exist at the base. `scripts/allow.py` replaced it, and its `("pull-main", " *")` table entry needs no edit. The lint flags the path as an error, and an implementer would look for a file that is not there. Fix: change `scripts/allow.sh` to `scripts/allow.py` in that bullet and drop the "ENG-267's table emits…" clause, or leave it as a statement that `allow.py` needs no edit. [mechanical]
- Acceptance criterion 1 and Scope item 1, "`origin.commit` the PR's base tip" - this pins a commit that moves on every rebase of the PR. It also does not say what the commit must contain. `HISTORY_REPO` replays the `sh` impl from `origin.commit` after the `.sh` is deleted, so the commit has to be one where `scripts/pull-main.sh` exists with the behavior the model records. An implementer would guess. The "passes on the live `.sh` before the `.py` is added" wording is also a process order, not an end-state outcome. Fix: state the rule that `origin.commit` is a commit reachable from the base at which `scripts/pull-main.sh` is a file with the recorded behavior. Make the end-state criterion that the model test passes for both impls, with the `sh` impl run from that commit once the `.sh` is gone. Keep the ordering in Scope only. [mechanical]
- Item 14 (throwaway work) - ENG-283 (port checkout.sh) lists `scripts/pull-main.sh` in its Scope as a comment edit (its line 35). ENG-283 does not depend on ENG-304, and this ticket deletes that file. If ENG-283 lands first, its edit is thrown away. If ENG-304 lands first, ENG-283 edits a deleted file. Fix: ENG-283 drops `scripts/pull-main.sh` from its comment list, or ENG-304 is declared to land before it, and the ticket says which. [mechanical]
- Acceptance criterion 48 and Scope item 1, "each of the six operation markers" - the count is a stale-able number. The six come from the script's own `for marker in …` loop, so the table can drift from the code. The criterion also says rows "come from the same table as the model's cases", but the model is JSON and the test file is Python, so the shared table is undefined. Fix: state the rule as "each marker the script checks (`MERGE_HEAD`, `CHERRY_PICK_HEAD`, `REVERT_HEAD`, `BISECT_LOG`, `rebase-merge`, `rebase-apply`)". Say that `test_pull_main.py` derives its skip rows from the loaded model's transitions (via `load_model`), or drop the "same table" sentence. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 4 owner=0 mechanical=4
