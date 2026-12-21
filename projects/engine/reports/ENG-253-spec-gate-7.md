# ENG-253 spec-gate 7

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-253-backlog-py-match-tag-tally.md` (re-spec 2). Base `origin/main` (87bebda). Depends on ENG-246, which is integrated.

## Checks

- ticket-lint `--graph`: exit 0, no errors. It printed 17 `sibling-overlap` warnings, the same ones ticket 6 judged. They come from paths the ticket only names, or from other functions of `run-pass.py`. The branch already exists, so a dependency would only stall it. Accepted.
- Grounding: `scripts/state.py` has `graph` and `StateError`. `bot/board.py` has the `list` and `get` commands. `scripts/ticket-lint.py` `scope_paths` cuts at `**Out of scope:**` as the ticket says. `templates/ticket.md` has that paragraph. `scripts/allow.sh` has the `backlog.py` rule. `TAG` exists at `scripts/next.py:107` and `scripts/run-pass.py:151`, each with one use, as stated. `agents/discovery.md` line 15 has the "title, Scope, and `Source`" list the ticket edits.
- Criteria: each match, tag, and tally criterion is a subprocess test with an observable printed line or exit code. The prompt-text criteria are reviewer-confirmed, which is allowed for text no test can run. The tests that depend on the tag scan (`test_next.py`, `test_run_pass.py`) are covered by the "keep their assertions" rule.
- The ticket narrows the design's "title and `## Scope`" by cutting at Out of scope, says so, and gives the reason (design Default: a missed match only files a duplicate). No contradiction with the design Contracts.
- Open questions: none. Risk standard fits: no criticalPaths symbol, and the change adds no PR-opening or merge path.
- The exception clause ("with no `PROJECT_DIR`, compare by hand") does not add an exception to a rule stated elsewhere. It states discovery step 2's own two callers, and `agents/discovery.md` already works that way.
- On merge `none`. Unverified assumptions list the permission classifier case. Size is about 235 lines of logic.

## Notes

- `design/M6.md` still says "title and `## Scope`". The ticket flags the narrowing, so a designer may add the Out of scope cut there later. This is not blocking.

## Verdict
verdict: READY
