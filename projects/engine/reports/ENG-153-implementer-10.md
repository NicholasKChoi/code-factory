# ENG-153 implementer (10): Rework 2 (review, text-only)

- Ticket: ENG-153 (Rework 2)
- Branch: `eng-153-run-pass-batch-gate`
- Tip: `b0f41ae6ccf35766283e62b8356f44d22e991b10` (was `56457bb`)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-153-run-pass-batch-gate`
- Base: local `eng-152-run-pass-fast-path` at `ceac652`

## Checkout and own-commit check

`checkout.sh task <PROJECT_DIR> eng-153-run-pass-batch-gate eng-152-run-pass-fast-path` printed `reused ... 56457bb`. The checkout held no `origin/eng-153-run-pass-batch-gate` ref before the call, so the own-commit check was skipped (common.md Checkouts, Skips). The tip did not move.

## Rebase

`git rebase --onto eng-152-run-pass-fast-path 8c13289 eng-153-run-pass-batch-gate`. The fork point `8c13289` is the old ENG-152 commit, which ENG-152's rework rewrote as `de9dd78`. New stack:

- `878dcf9` feat: run-pass.py runs the Batch gate for a one-task batch (subject reworded, `(ENG-153)` dropped; body unchanged)
- `96e4f8c` test: The Batch gate fast-path refusals assert the full reason, and a live dependency is refused
- `b0f41ae` test: Batch gate cases retire their rows on failure and assert each outcome before the exit code

Conflicts resolved in the first commit:
- `scripts/run-pass.py` `choose_model`: ENG-152's signature plus `table=None`, with the verbatim Rework 2 docstring.
- `scripts/run-pass.py` `bounce`: this branch's signature (`fixes`, `passed_none`, `bounced`), with the verbatim Rework 2 docstring. The fixes line is `open_fixes = v.fixes if fixes is None else fixes`. ENG-152's `ceac652` dropped the `list(...)` copy, and `bounce` never mutates `open_fixes`, so leaving the copy out changes no behavior.
- `tests/acceptance/test_run_pass.py` `ReviewStageTest.test_approve_then_pass`: ENG-152's order (status, then returncode), then this branch's handoff assertion (suite BLOCKER `return` line).
- `CHANGELOG.md` merged without a conflict, but the merge brought back the pre-dedupe ENG-151 and ENG-152 entries that `ceac652` had removed. I deleted those two lines, so this branch adds only its own Batch gate entry (`git diff ceac652 -- CHANGELOG.md`: 1 insertion).

The two later commits applied cleanly.

## Required fixes (all ticked in the ticket)

- [x] Rebased onto `ceac652`.
- [x] The four docstrings were applied verbatim: `scripts/run-pass.py:286-288` (`choose_model`), `:1081-1082` (`bounce`), `:1232-1233` (`record_pr`), and `tests/acceptance/test_run_pass.py:1015-1016` (`BatchGateTest`). `git diff ceac652` adds no line matching `Scope [0-9]` or `ENG-15x`, and `git log --format=%B ceac652..HEAD` contains no `ENG-`.
- [x] The commit subject is reworded (see above).

## Mutation record line numbers at the new tip

The implementer-8 record cites `56457bb` lines. No logic changed in this rework, so I ran no new mutations. Mapping from `56457bb` to `b0f41ae`, checked by printing the old and new lines and comparing them:
- `scripts/run-pass.py`:
  - old 310-1231: +1 (809→810, 790-813→791-814, 1139→1140, 1145→1146, 1202→1203, 1226/1227→1227/1228)
  - old 1232-1418: +2 (1291→1293, 1316→1318, 1320→1322)
  - old >1418: +3 (1447→1450)
- `tests/acceptance/test_run_pass.py` (BatchGateTest, old ~1016-1492): -2 (1034/1035→1032/1033, 1103/1104→1101/1102, 1131-1149→1129-1147, 1214-1217→1212-1215, 1238-1247→1236-1245, 1331/1332→1329/1330, 1420-1428→1418-1426).

## Files touched (vs ceac652)

- `scripts/run-pass.py`: stage 4 Batch gate (unchanged logic; three docstrings reworded)
- `tests/acceptance/test_run_pass.py`: Batch gate cases; `BatchGateTest` docstring reworded
- `CHANGELOG.md`: one Unreleased entry

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_run_pass.py`: 91 tests, OK (93 s). Implementer-8 recorded 92. ENG-152's rework removed one test (67 to 66 `def test_` at `8c13289` and `ceac652`), and this branch's count went from 90 to 89 to match.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113, OK (36 skipped, discord.py not installed; a known tooling gap).
- I did not run the whole `commands.acceptance` suite; that run belongs to acceptance-test.

## Codegen, build, lint

- codegen and build: not set.
- lint (`commands.lint`): exit 0, no output.

## Doc claims

- `run-pass.py` `choose_model` docstring: `table` overrides the tier pick (`if table: model = table`), and the tech-lead launch passes `batch-risk.sh`'s `tech-lead:` model. Returns `(model, overridden)`.
- `bounce` docstring: it writes the Rework and then sets `rework`. The suite path calls it with its group's fixes, `passed_none=True`, and `bounced=<suite sha>`.
- `record_pr` docstring: `gh pr view`, then `add_open_pr`, then `set_row`, then `checkout.sh task`, in that order in the function.
- `BatchGateTest` docstring: each subtest uses its own row id.

## Invariant check

There are no logic changes, so "Merging stays gated" and "Rules agree across agents" hold as review-9 found.

## Unverified assumptions added

None.

## Out-of-scope findings

None new. The review-9 non-blocking notes still stand.

## Status

`needs_review`
