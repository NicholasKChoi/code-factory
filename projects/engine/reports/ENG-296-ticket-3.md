# ENG-296 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-296-port-migrate-state.md

Folded owner answer Q224 (option B):
- Model: `exits` lists 3; the mount state is `impossible` with the reason "needs a real mount". No real mount is built.
- Scope item 2: new test-only env-var seam for the mount table in the `.py` only (the implementer names it and documents it in the docstring). The `.sh` is unchanged.
- Scope item 3: `.py`-only tests in `tests/acceptance/test_migrate_state.py` cover exit 3 with the seam and with an unremovable `<dir>/.git`. The old script's exit 3 is not checked.
- Out-of-scope line now allows only that one variable.
- Unverified assumptions line updated. A new criterion and the exit-3 output criterion are tagged (respec 1).
- Designer Open question deleted (`Open questions: none`). Re-spec 1 section appended.

Lint: no errors. Warnings left standing:
- Four `sibling-overlap` warnings with ENG-295 on `init-state` and `migrate-state` files. These were there before this re-spec. Scope item 3 already covers either landing order of the two ports.
- Two `code-search` warnings on the pre-existing doc-wording criteria, which are marked review-checked.

Type is unchanged (Feature). No diagrams. No Proposed docs item (not a Bug).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-296-port-migrate-state.md
risk: high
questions: 0
