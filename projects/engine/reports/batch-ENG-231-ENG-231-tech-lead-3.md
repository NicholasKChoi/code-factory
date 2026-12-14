# Tech-lead: batch ENG-231-ENG-231

Decision: no blockers and no untested hotspots, so the draft PR was opened.

## PRs

- https://github.com/NicholasKChoi/code-factory/pull/312 (#312), base `main`, **new**, head f6fc3155ac3f4eb4844f981cd1f8261a3b6ebc82

### Merge risk
**medium** - it changes when the `next.sh` CLI prints `wait`/`milestone`, which `drive-loop.sh` acts on, and it adds a step to the CI workflow config; output format and every existing pick stay the same, and a revert undoes it.

### Review focus
- [`scripts/next.py:345-370`](https://github.com/NicholasKChoi/code-factory/pull/312/files#diff-2c97e87c4b8dba92f694b5f152af8aa0fbbd8371c2348544ee9c1f4ec0c7beff) - if the blocked check fires on the wrong handoff (a longer id like `M50`, a later `blocks` token, an answered item), a drive loop ends on `wait` while the milestone could still move, and the project stalls with no session started - check the first-token split and the state filter - pinned by [`tests/acceptance/test_next_chat.py`: test_milestone_pick_stands_when_any_condition_fails](https://github.com/NicholasKChoi/code-factory/pull/312/files#diff-ea46b4ca351144ecb794635dd6229883e9c8cf98344a3b84a29baa9ed52211ae) and test_handoff_blocks_forms_that_name_the_milestone
- [`scripts/next.py:421-472`](https://github.com/NicholasKChoi/code-factory/pull/312/files#diff-2c97e87c4b8dba92f694b5f152af8aa0fbbd8371c2348544ee9c1f4ec0c7beff) - if two rows of the table are swapped, or `then:` is computed from the wrong slice, a drive pass skips forced work or merges in the wrong order - check the row order against the old script's sequence (milestone, RCA, debug item, discover, tagged, graph error, re-specced, merge, gate row, lean, blocked, wait, continue) - pinned by the unchanged [`tests/acceptance/test_next.py`](https://github.com/NicholasKChoi/code-factory/pull/312/files) parity suite (e.g. test_then_is_the_pick_with_the_rule_off, test_milestone_waiting_on_open_items_waits) and [`tests/acceptance/test_next_chat.py`: test_open_handoff_lets_a_tagged_item_run](https://github.com/NicholasKChoi/code-factory/pull/312/files#diff-ea46b4ca351144ecb794635dd6229883e9c8cf98344a3b84a29baa9ed52211ae)

## What I reviewed

- Commit range `2828c80..f6fc315` (5 commits), compared against `origin/main` at 2828c80.
- 10 files, +949/-364. Reviewable (non-test) change is +553/-364: `scripts/next.py` (new, 529), `scripts/next.sh` (reduced to an `exec` wrapper), `scripts/declines.py` docstring, `commands/manage.md` (-2 bytes, so the size ratchet holds), `docs/guide.md`, `.github/workflows/ci.yml`, and `tests/acceptance/requirements.txt`. Tests read for the hotspot pins: `test_next_chat.py`, the `requirements` checks in `test_ci_shard.py`, and `test_next.py` (no diff against the base).
- I compared the port against the old embedded Python line by line:
  - argument checks and exit codes (1 or 2);
  - how the factory dir is derived, via `bash_dirname`;
  - the order of rules and failure exits (the graph error comes after the tagged-item rule, and the maxMergeRisk error after the re-specced-row rule);
  - the merge `then:`, computed from the rows after it;
  - lean notes;
  - `rows_live`, `movers`, and the stale-record note.
- I confirmed that `board.py list` prints `id, kind, state, blocks, question`, so `Board.blocks` reads the right column.
- Invariants checked:
  - Rules agree: manage.md rule 1, the design terminal, guide.md, and the declines.py docstring are all updated.
  - Merging stays gated: no new gh pr calls.
  - Plugin paths stay portable: no new absolute paths in commands or agents.
  - State upgrades: no change to a REPO.md field, a state format, or the layout.

## Non-blocking notes

- Small parity difference: the old bash kept whatever stdout a failed `board.py list`/`free` printed (`|| true`). `board_out` drops stdout on a non-zero exit. On failure board.py prints only to stderr, so I found no input that behaves differently in practice.
- The retro handoff is also `kind=handoff` with `blocks=<m>` (manage.md Handoffs). It is filed at milestone close, when the record is no longer at a design stage, so I found no state where it could falsely block a design stage.
- If a design handoff is filed without `blocks`, for example by an older prompt, the new rule does not fire. The pick then falls back to the old `milestone <id>` behavior (fail-safe).
- CI installs Hypothesis from PyPI with an exact `==` pin and no hash pinning. This is a test-only dependency in the acceptance job.
- The ticket's On merge step (a REPO.md Tooling gaps entry for Hypothesis) is the manager's to apply.
- No preview deploy exists for this repo. So the PR's Preview checks restate the ticket's Unverified assumptions as checks on the PR's CI log.

## Verdict
verdict: OPENED
pr: ENG-231 312 f6fc3155ac3f4eb4844f981cd1f8261a3b6ebc82 new
