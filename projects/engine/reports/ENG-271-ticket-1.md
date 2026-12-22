# ENG-271 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-271-port-small-three.md

## Summary

"Port agent-foreground-guard, tree-record, and pr-comments to Python." Feature, M7, component scripts, about 70 LOC of business logic, Risk standard. No REPO.md criticalPaths file is touched and no strongModelTriggers item applies. Depends on ENG-264, ENG-266, ENG-268 as the manager gave them.

- Scope follows the port recipe: models first (passing on the live `.sh`), then the three `.py`, then callers, then deleting the `.sh`.
- Callers switched: the prompt lines in `references/common.md`, `agents/implementer.md`, `agents/acceptance-test.md`, and `agents/retro.md`. Two header comments change (`drive-loop.sh`, `retro-gather.sh`). Four tests change: the guard test, the tree-record test, `test_retro_gather.py`'s file copy, and `test_drive_loop.py`'s `session_hooks`.
- No shell caller needs a call-line edit, because the loop and `retro-gather` go through the resolver.
- Criteria cover:
  - each model passing on both impls;
  - byte-equal guard deny output, and `tree-record` hash equal to the archived `.sh` on listed trees;
  - `tree-record` fail-closed exits (1, and 2 for an empty argument);
  - `pr-comments` gh argv and order, and its exit-code pass-through.
- No diagram. Open questions: none.

## Notes

- Q1 (script names in messages): I searched scripts, bot, hook, docs, README, templates, and tests. No output line or parser names these three scripts with an extension, so there is nothing to change or parse. The only mentions are two header comments.
- `commands/upgrade.md`'s allow-rule check list has no line for these scripts at the base. Scope states a rule covering whatever ENG-268 adds.
- The guard's old header names `agent-cap-guard.sh`. It stays `.sh` in the new docstring, and that script's own port (AB) edits it.
- `pr-comments` has no direct acceptance test at the base, only `test_retro_gather.py` through a fake `gh`. The model is the first direct coverage.
- ENG-266's hook-building change was read as its end state, so `session_hooks` changes: the foreground guard becomes the resolver's `.py` form and the other two guards stay `bash .sh`.
- ticket-lint passes with no errors. Remaining warnings are `sibling-overlap` with ENG-267 (`agents/retro.md`, `commands/upgrade.md`, `references/common.md`, `scripts/drive-loop.sh`, `test_drive_loop.py`, `test_retro_gather.py`). ENG-268 depends on ENG-267 and this ticket depends on ENG-268, so the order is already fixed. The ENG-282 README overlap was removed by rewording.
- No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-271-port-small-three.md
risk: standard
questions: 0
