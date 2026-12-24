# ENG-322: next.py names answered board items and forces the pick so a pass routes them

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (commands/manage.md, references/manage/questions.md, references/manage/lean.md state the pick and answer-routing rules this changes); Plugin paths stay portable (commands/manage.md, references/**); Merging stays gated (scripts/**; the change adds no ready, merge, or PR-open call)
- **Unverified assumptions**: none
- **LOC estimate**: 20 (`scripts/next.py` `decide`/`notes` about 15; docstring and prose edits excluded)
- **Depends on**: ENG-281, ENG-283, ENG-284, ENG-309
- **On merge**: none
- **Source**: BACKLOG.md `(standalone bug)` item; reports/drive-20261223-154423.md and reports/run-20261223-154435.md (Q246 answered "Run the rework for eng-295 and retry 387s ci"; neither happened)

## Context

The driver exits to a session on any answered board item (`scripts/run-pass.py` `prescan`: `needs-manager (answered board item Q246)`), but that session only routes the answer if it follows the prose rule in `references/manage/questions.md` ("At the start of every mode ... `$B list`"). Nothing in the pick tells it: `scripts/next.py` `RULES` gives `run` (row "gate-status row", `forced: no`) with a `why:` that never mentions the answered item (`movers`/`answered` feed only the lean-pass, blocked-milestone, and `wait` rows), and `commands/manage.md` Mode `next` step 2 and Mode `run` never mention routing. The pass acted on the pick, found no eligible row, ended drained, and `drive-loop.sh` did not rerun it because the pick was unforced. The existing gates did not catch it: the answer routing is prose only, and no test pins that a pick carries the answered items.

Docs: `references/manage/questions.md` Question board; `commands/manage.md` Mode: `next`; `references/manage/lean.md` Picks

## Scope

- `scripts/next.py`: when the board holds an `answered` item (the existing `answered(s)` set), every pick other than the unreadable-file exits (`exit 1`) names the answered ids on `why:` through `notes()` (same sorted order `movers` uses), and prints `forced: yes`, because a pass that routes the answer always changes state (it deletes the item). A pick with no answered item keeps its rule's `forced` value and its `why:` unchanged. `decide` is where the forced value is chosen; the `then:` pick of a `merge` is unaffected.
- Docs made untrue, each to be corrected against the code the implementer builds:
  - `scripts/next.py` module docstring: the `forced: yes|no` definition (it lists no answered-item case), the `why:` description, the sentence saying `merge` is `forced: no`, and the lean paragraph's `pick: run`, `forced: no` pass-for sentence (both become `forced: yes` when an answered item holds).
  - `commands/manage.md` Mode `next` step 2: add that a `why:` naming answered board items is routed (Question board, Owner answers) right after the lock is taken and before the picked mode's own work, even when that mode then finds nothing eligible.
  - `references/manage/questions.md` "At the start of every mode": states the same trigger for a drive pass.
  - `references/manage/lean.md` Picks: the lean `run` pick for an answered item names it on `why:`; confirm it still reads true.
  - the drive loop's header comment (after ENG-309, the ported drive loop) at the `forced: yes` rerun description, only if it lists the cases that force a pick.
- Existing tests: a test of the changed behavior (a pick with an answered board item) gets the new `forced`/`why:` expectation; any other test keeps its expectation and, where an answered item in its setup now forces the pick (examples: the `ANSWERED` board in `tests/acceptance/test_drive_loop.py` and `tests/acceptance/test_drive_loop_model.py`, `test_next.py`'s answered-item cases), pins the old behavior in setup or accepts the new `forced`. Sites found by search (examples; the rule decides): `tests/acceptance/test_next_chat.py` row "answered handoff"; `tests/acceptance/test_next_property.py` `oracle()`, whose forced term must include "an answered board item exists"; `tests/acceptance/test_next.py` rows "answered board item" and "lean with an answered item" (also assert the ids on `why:` and `forced: yes`); `tests/acceptance/models/drive-loop.json` state `idle`. The lean pass-for `why:` already names answered ids through `movers`; `notes()` does not repeat ids the `why:` already names. The implementer lists every test it edits.

**Out of scope:** changing what `run-pass.py` prescan does; routing the answer inside a script; making `next.py` pick a mode for the answer; rework of `drive-loop.sh` rerun logic.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With an `answered` board item and a standalone row in a gate status (`spec_ready`), `next.py` prints `pick: run`, `forced: yes`, and a `why:` naming the answered id; at the base the same state prints `forced: no` and no id. Regression test in `tests/acceptance/test_next.py`; it fails at the base.
- [ ] The same holds for a state that otherwise prints `continue`, and for `next.py lean` in a state it picks `run` for (so lean's pass-for-answered pick also names the ids). Several answered ids are all named; a test fails if only the first is.
- [ ] With only `open` or `queued` board items, no answered item, `forced` and `why:` are unchanged from the rule's own values (a test fails if forcing keys off any board item instead of `answered`).
- [ ] The `merge` pick with an answered item still prints `then:` unchanged, and an unreadable-file exit still exits 1 with empty stdout.
- [ ] (respec 1) The `next.py` docstring (including its `merge` and lean pass-for `forced` statements) and the prose files named in Scope state the answered-item rule (review-checked against the code).
- [ ] (respec 1) `test_next_property.py` agrees with `next.py` on `forced` for a drawn state holding an answered item; a test fails if the oracle ignores the answered item.
- [ ] Every test of other behavior keeps passing; the implementer lists each test edited for the new `forced` value.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-23

- Underspecified: two more docstring statements (`merge` and lean pass-for `forced: no`) and four test sites that pin the old forced value.
- Changed: Scope's docstring item and existing-tests list, a property-oracle criterion, and a no-duplicate-ids rule for the lean `why:`.
- No branch work exists yet.

## Rework 1 - 2026-12-23 (review)
Source: reports/ENG-322-review-5.md; passed tips: none; bounced tip: c899a64a534afad525067622d4cdb5d222ebcc70

### Required fixes
- [ ] tests/acceptance/drive_loop_stubs.py:176 - Move the `# A checkpoint that gives a lean pass work ...` comment and `OPEN_PR = '{"openPRs": {"12": {}}}'` (lines 178-180) above line 176, so that `# Stands in for run-pass.py: records its call, ...` sits directly above `DRIVER_STUB`.
- [ ] tests/acceptance/test_next_property.py:142 - After line 142 add `self.assertEqual(pick({**m, "items": []})["forced"], "no")`, so the "otherwise unforced" claim is checked against next.py. Breaking `scripts/next.py:467` (gate-status row forced `False` -> `True`) turns it from `forced: no` to `forced: yes` and fails it. Record that break as the claim row.
- [ ] tests/acceptance/test_drive_loop.py:252 - In the implementer report's Mutation checks, add claim rows for the name claims of `tests/acceptance/test_drive_loop.py:252` (open pr; runs a pass), `tests/acceptance/test_drive_loop.py:260` (reruns an unchanged pass; answered item forces the pick), and `tests/acceptance/test_next_property.py:136` (answered item forces; gate status run; otherwise unforced). Each row names a break and the failing assertion that checks that claim.

## Rework 2 - 2026-12-23 (review)
Source: reports/ENG-322-review-7.md; passed tips: none; bounced tip: 8ac0a2b358d64f903da0f6036dfe4885af6068ef

### Required fixes
- [ ] tests/acceptance/test_next_property.py:136 - In the implementer report's Mutation checks, replace the claim row `claim test_next_property.py:136 "gate status run"`. Its current failing line (144) checks the oracle, not the pick. Run this break: `scripts/next.py:465` gate-status row pick `"run"` -> `"continue"`. Before the break `m` gives `pick: run` (one `spec_ready` row, plain mode, no earlier rule); after it, `pick: continue`. Record the failing line as `test_next_property.py:142`.
