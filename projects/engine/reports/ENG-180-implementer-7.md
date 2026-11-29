# ENG-180 implementer 7 (Rework 1)

- Ticket ENG-180, branch eng-180-board-followup-same-thread, tip 5ab67c096125cfa4c20f0b2ccc862d59c0d80422 (base ff6a96d, previous tip), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-180-board-followup-same-thread.
- checkout.sh task reused the checkout; no origin/<branch> ref existed, so the own-commit check was skipped.

## Files touched
- bot/tests/test_sync.py: added `settled()` and `reused()` helpers beside `answered`; replaced the three four-line settled setups (two top-level, one inside the `settled` subTest) with `qa = await self.settled()` and the four three-line follow-up setups with `qa, qb = await self.reused()`. No assertion changed (the diff holds no added or removed assert lines).
- Ticket file: ticked both Rework 1 boxes.

## Tests
- `python3 -m unittest discover -s bot/tests`: 127 run, OK (38 skipped, discord not installed). test_sync.py alone: 34 run, OK.
- Lint (`py_compile` part of commands.lint): ok; shellcheck/bash -n parts untouched by this change. No codegen or build configured.
- Mutation checks: not re-run. The pass is a pure setup dedupe with no assertion added or changed; the helpers' bodies are the exact removed lines.
- Doc claims: two helper docstrings, "An item posted in thread 1001 and answered outside Discord." (`settled`: add, reconcile, set_answer terminal, reconcile) and "An answered item and its follow-up, reconciled into the same thread." (`reused`).
- Invariant check: no production code touched.
- Unverified assumptions added: none. Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: 5ab67c096125cfa4c20f0b2ccc862d59c0d80422
