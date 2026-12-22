# ENG-293 ticket report (1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-293-port-discovery.md`

## Summary

"Port discovery.sh to discovery.py": Feature, component scripts, M7, risk standard (no `criticalPaths` file or symbol touched; no `strongModelTriggers` item: the `drive-loop.sh` edit is a call line, a log-line name, and a list entry, not a change to control flow), LOC about 140 (heredoc about 120 moved, about 20 new). Depends on ENG-264, ENG-266, ENG-268, ENG-269 as given. Follows the port recipe: model and model test on the live `.sh` first, then `scripts/discovery.py`, then callers, then delete.

Scope and criteria cover:
- Model cases for `due` (interval forms, `docs` base-moved rule, `standalone` early-due via `gh`), `record`, `base`, `uncovered`, and the argument errors.
- A quirk read from the base by running it: a state dir with no readable `REPO.md` makes every subcommand exit 2, from the `sed` under `set -euo pipefail`. `drive-loop.sh` logs this as `due exited 2` and `test_drive_loop.py` pins it. The model's `exits` therefore holds 0, 1, 2, and a criterion fails a port that exits 1.
- Callers: `drive-loop.sh` call line, the C literal-path list entry, the `discovery.sh due exited` log line changed to `.py` (Q1 owner rule), and its header comments. `next.py` docstring. Prompts (`pipelines/discovery.md`, `agents/discovery.md`, `commands/manage.md`, `commands/upgrade.md` check list). `test_discovery.py` and `test_drive_loop.py`.
- Parsers of the changed line: a grep of `scripts/`, `bot/`, `hooks/`, `tests/` found none (`drive-end.py` reads no `issue:` lines). Scope has the implementer repeat the grep and widen any reader found to accept both forms.
- `discovery.py` calls `code-repo` as a subprocess through `script_cmd`. Tests that copy it into a fake plugin dir must also copy `plugin.py` and `code-repo.py`.

Diagrams: none (single-component, outside the core loop; the one-line sentence).

Open questions: none.

## Type check

Launch Type Feature, written Type Feature; no change.

## Lint

`ticket-lint.py --graph --spec` shows no errors after I added the two adjacent invariants (`State upgrades are never skipped` for `templates/`, `No owner answer is lost` for `bot/`; each says the search found no change there). Warnings that stand:
- `path` warnings for `discovery.py`, `plugin.py`, `code-repo.py`: new files, or end-state files other tickets add (ENG-265 adds `plugin.py`, ENG-269 adds `code-repo.py`).
- `sibling-overlap` against about 25 sibling tickets (ENG-270, 271, 272, 273 and onward, up to 289 and 307). Every port edits `commands/manage.md`, `commands/upgrade.md`, `tests/acceptance/test_allow_coverage.py`, and often `drive-loop.sh` and `test_drive_loop.py`. The plan's hub-conflicts rule says these are mechanical and the rebase agent resolves them, so I added no edge beyond the four given. The one non-hub overlap is ENG-270: both it and this ticket edit `scripts/next.py` (ENG-270 the module docstring and message prefixes, this ticket two docstring sentences naming `discovery.sh due`) and `drive-loop.sh` (different lines). The edits touch different sentences and lines, so I left it parallel. The manager may add `ENG-270` to Depends on to serialize them.

## Overlap with deleting tickets

None found: no sibling deletes or replaces code this ticket changes, except that ENG-294..ENG-306 were not read (being written in parallel).

## Follow-ups

No BACKLOG items yet. The implementer reports any `.sh` defect the model exposes as `[follow-up ENG-293]`.

## Cleanup

No scratch checkout was made; only a scratch extract under the scratchpad directory.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-293-port-discovery.md
risk: standard
questions: 0
