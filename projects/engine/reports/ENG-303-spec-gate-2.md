# ENG-303 spec-gate report 2

Checked at `origin/main` after `git fetch`. `code-repo.sh` and `ticket-lint.py` ran. Lint exited 0 with only `sibling-overlap` warnings.

## Findings

- **Grounded scope.** Every named file exists at the base:
  - `scripts/mutation-items.sh`;
  - the three `tests/acceptance/test_mutation_items*.py` files, each with a `SCRIPT` constant;
  - `tests/acceptance/models/` and `modelcheck.py`, which already lists `mutation-items`;
  - the `.sh` message strings the ticket quotes (lines 59, 106, 167-171, 215, 340, 369, 385).
- **Callers.** `git grep` over `agents/`, `commands/`, `scripts/`, and `tests/` finds the same callers the ticket lists:
  - `agents/implementer.md` lines 76, 160, 164;
  - `agents/review.md` line 105;
  - `commands/manage.md` line 428;
  - the `scripts/allow.py` row, which the ticket leaves to the allow port.

  The three test files name the script only through `SCRIPT`, so no text assertion needs editing.
- **Lint warnings.** All the `sibling-overlap` warnings are on `commands/manage.md` and `commands/upgrade.md`.
  - `commands/manage.md` is a `hubFiles` entry, so the rebase agent resolves those conflicts.
  - The `commands/upgrade.md` edit is conditional and a no-op today.
  - No `Depends on` is needed.
- **Risk.** `standard` is right. The script is not a `criticalPaths` entry and no `strongModelTriggers` item applies.
- **Other items.**
  - No open questions.
  - No exception clauses.
  - On merge is `none`.
  - Size is about 390 lines.
  - The ordering matches the design's "port of `<name>`" row.
  - The message-name rule matches the design's "Name in messages".

## Notes (non-blocking)

- The criterion that `check` starts no second copy is checked by exit code, empty stdout, and stderr naming `.py`. A subprocess re-run would pass that too. The Scope text already dictates the function call, and review can confirm it. Reword the criterion to say so if you want it tested.
- The isolation criterion for a stdlib-named file in the cwd cannot fail under `python3 <path>`, because the cwd is not on `sys.path`. A shadowing file in the script's own directory is the realistic case, and that is what the "import nothing shadowable" rule guards. The case in the work tree is likewise only a regression guard.
- ENG-271 and ENG-288 are not integrated. The ticket's rule, which converts every remaining `mutation-items.sh` mention at the base, covers whatever they leave.

## Verdict

verdict: READY
