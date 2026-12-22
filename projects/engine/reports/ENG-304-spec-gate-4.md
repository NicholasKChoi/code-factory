# ENG-304 spec-gate report (re-spec 1)

Read at `origin/main` after `git fetch`. `code-repo.sh` printed `/home/choin/git/code-factory`. `ticket-lint.py` reported no errors, only `sibling-overlap` warnings. Each warning is a one-line edit to a hub file (`commands/manage.md`, `commands/upgrade.md`) or a distinct line in `test_allow_coverage.py`, so the rebase agent resolves them. I made no scratch checkout and judged from file reads.

## Notes

- All four gaps from spec-gate-2 are closed: the `allow.py` path, the `origin.commit` rule, the marker list with rows derived from the loaded model, and the ENG-283 ordering. ENG-283's ticket no longer names `pull-main.sh`.
- Grounded at the base:
  - `scripts/pull-main.sh` matches the ticket's description.
  - `plugin.script_cmd` exists.
  - `load_model` and `ModelCase` exist in `tests/acceptance/modelcheck.py`.
  - `modelcheck.BASE_NAMES` lists `pull-main`.
  - `allow.py` has the `("pull-main", " *")` entry.
  - The only mentions of the name outside the script are `commands/manage.md:669`, `commands/upgrade.md:68`, `test_allow_coverage.py:157`, and `test_pull_main.py` (`SCRIPT`). `test_drive_loop.py:60` has a comment that does not name the `.sh` file.
- ENG-269 (`code-repo.py`) is not integrated, but the ticket depends on it and the graph lists it.
- Risk `standard` is right: no `criticalPaths` entry or `strongModelTriggers` item applies. Items 12, 15, 16 and 17 are clean.
- Plugin docs outside the ticket's list also mention `code-repo.sh` and will go stale when ENG-269 lands. That ticket owns them.

## Spec gaps

- Scope item 2 and the criterion on the docstring - Scope says the docstring is "the old header with `pull-main.sh` changed to `pull-main.py`", but the old header also says "anything code-repo.sh accepts". The criterion says the docstring names `pull-main.py` "and no `.sh`". Followed literally, Scope leaves `code-repo.sh` in the docstring and fails the criterion. An implementer would guess between the two, and the `code-repo.sh` name is stale after ENG-269 anyway. Fix: the docstring's reference to the code-repo script names `code-repo` or `code-repo.py` instead of `code-repo.sh`, and the criterion reads "no `pull-main.sh` and no `code-repo.sh`" (or "no `.sh` name"). Scope states that this is the one change besides the script's own name. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
