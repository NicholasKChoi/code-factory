# ENG-111 implementer report 12 (Re-spec 3 pass)

- Ticket: ENG-111 (Key the board lock in the per-user state dir, not TMPDIR)
- Branch: eng-111-board-lock-state-dir
- Tip: b6f84b0841300208ce8119559393cc125d0dfb89 (previous tip 1eb1e5d)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-111-board-lock-state-dir
- Base: origin/main

## Checkout

`checkout.sh task ... eng-111-board-lock-state-dir origin/main` exited 0 (`reused`, tip unchanged at 1eb1e5d).
The own-commit check was skipped because the checkout had no `origin/eng-111-board-lock-state-dir` ref before the call (common.md Checkouts, Skips).

## Work done

Re-spec 3 left one item: delete the Unreleased CHANGELOG entry. All other branch work stands as is.

- `CHANGELOG.md`: deleted this Unreleased entry verbatim, without rewording it:
  "`control.py file` with `driveOnAnswer: true` now exits 1 naming the step (`create state dir for drive request`) when the per-user state dir cannot be created, instead of printing a traceback."
  The blank line between the `control.py` exit-4 entry and the `scripts/checks-evidence.sh` entry is kept. `grep -n "create state dir for drive request" CHANGELOG.md` now returns nothing.
- Ticket: ticked the (respec 3) CHANGELOG criterion.

## Files touched this pass

- CHANGELOG.md: removed the 2-line Unreleased entry about `create state dir for drive request`.

## Tests

- Lint (`commands.lint`, shellcheck present at /usr/bin/shellcheck): exit 0, no findings.
- Unit (`python3 -m unittest discover -s bot/tests`): 111 tests run, OK, 37 skipped (discord.py is not installed locally; REPO.md Tooling gaps).
- Acceptance (`python3 -m unittest discover -s tests/acceptance`), run at the caller's request: 518 tests run, OK.
- Codegen and build are unset in REPO.md.
- No tests were added or edited in this pass, so no mutation checks were needed. Earlier passes recorded the mutation checks and the regression-at-base run (reports implementer-6 and implementer-9).

## Pre-existing tests edited this pass

None.

## Doc claims

This pass added no doc sentences. It only deleted one, and the reason for deleting it is in the ticket's Re-spec 3: `control.py file` now stops at `append to BACKLOG.md`, and `control.py drive` stops at `lock.sh status`.

## Invariant check

- No owner answer is lost: this pass changes no code, so the invariant holds as it did at 1eb1e5d.

## Unverified assumptions added

None.

## Out-of-scope findings

None.

## Status

needs_review
