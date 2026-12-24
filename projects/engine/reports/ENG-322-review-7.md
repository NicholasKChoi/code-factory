# ENG-322 review 7

- Branch `eng-322-next-py-answered-items`, tip `8ac0a2b358d64f903da0f6036dfe4885af6068ef`, base `origin/main`. Two commits: c899a64a (the fix, reviewed in full in review 5) and 8ac0a2b3 (rework 1).
- Review 5 (this gate) bounced c899a64a with a rework that was not text-only, so this is a full review. I re-read the whole diff (`git diff origin/main...HEAD`) and looked hardest at the rework delta (`c899a64a..HEAD`) and the rework's Mutation checks record.
- Scratch: `worktrees/review-eng-322-next-py-answered-items`, removed after this report.

## Rework 1 required fixes

1. `drive_loop_stubs.py:176`: landed. The `OPEN_PR` comment and constant (176-178) now sit above `# Stands in for run-pass.py ...` (180-181), which is directly above `DRIVER_STUB` (182). There is one blank line between `release_queues_rerun` and the block, the same as at the base.
2. `test_next_property.py:142`: landed at line 145 as `self.assertEqual(pick({**m, "items": []})["forced"], "no")`. It sits after line 144 rather than directly after 142, which is fine. Breaking `next.py:467` (gate-status `forced` `False` -> `True`) gives `forced: yes` there and fails it. The claim row records that break.
3. Claim rows: added for `test_drive_loop.py:252` and `:260` and for `test_next_property.py:136`. One of them is wrong (blocking finding 1).

## Blocking findings

1. `ENG-322-implementer-6.md` Mutation checks, row `claim test_next_property.py:136 "gate status run"` - test - this row's break is the oracle's answered flag forced True (test file line 99), and its failing line is `test_next_property.py:144`. That assertion is `oracle({**m, "items": []})[4] == False`: it checks the test's own oracle for an item-free state. It does not check that next.py picks `run` for a gate-status row. The claim says the pick is a gate-status `run`, and the assertion that checks it is line 142 (`{"pick": "run", "forced": "yes"}`). A claim row whose failing assertion does not check its claim counts as a missing claim row. Direction: rerun a break of the gate-status pick and record it as this claim row. The break: change `scripts/next.py:465` `Rule("gate-status row", lambda s: s.ready, "run",` so the pick is `"continue"`. The precondition holds: `m` has one `spec_ready` row and no tagged item, re-specced row, milestone record, or merge candidate, in plain mode, so before the break the gate-status row gives `pick: run`. After the break `pick: continue` fails line 142. Replace the row's failing line with `test_next_property.py:142`.

## Acceptance criteria

1. pass: `test_next.py:196` row "gate-status row" prints `pick: run`, `forced: yes`, and the ids on `why:`. The base run at d7f67fa2 fails on the forced assertion `test_next.py:217` (implementer report 4, Bug regression). The fix is at the cause, in `decide` and `notes` (`next.py:428-432`, `493-496`).
2. pass: rows "nothing else" (`continue`), "lean low-risk row", and "lean pass". `test_next.py:219` requires exactly `Q1, Q3, Q10`, and the first-id-only break fails it.
3. pass: `test_next.py:221-230` (open and queued items only) asserts `forced: no` and the unchanged `why:`. The "any board item" break fails line 228.
4. pass: `test_next.py:796-823` keeps `then` equal to the rule-off pick. Unreadable-file exits raise `Failure` at `next.py:490-491` before `notes` or the forced value runs.
5. pass: the docstring statements of `why:`, `forced:`, `merge`, the lean gate row, and lean pass-for match `decide` and `notes`. So do `commands/manage.md:567-569`, `references/manage/questions.md:110-111`, `references/manage/lean.md:18-19`, and the `scripts/drive-loop.py:50` header. Non-blocking note 1 covers one stale clause.
6. pass: `check_forced` (`test_next_property.py:112-121`) includes the answered term, and the example test at 136 runs it without hypothesis. If the oracle ignored the answered item, line 141 would fail. The drawn property runs only in CI (REPO.md Tooling gaps).
7. pass, on the implementer's record: report 4 ran the full suite (157/157 modules). Rework 1 changed only a comment's position and added one assertion; report 6 re-ran `test_next_property.py` and `test_next.py`. Every pre-existing test edit is listed with its Scope rule. See note 5.
8. pass: see Invariants.

## Invariants touched

- Rules agree across agents: holds. The answered-item trigger is stated the same way in manage.md Mode `next` step 2, questions.md, lean.md, the next.py docstring, and the drive-loop.py header. `pipelines/milestone.md:58` and `references/manage/merge.md:45` agree with it.
- Plugin paths stay portable: holds; no path added.
- Merging stays gated: holds; no ready, merge, or PR-open call added.

## Spec checklist

- The `forced:` and `why:` line forms are unchanged, and `answered Q<n>, ...` reuses the `movers` format.
- Nothing out of scope is touched: run-pass.py prescan, the drive-loop rerun logic, and the mode choice are unchanged.
- No invented constants and no open questions.
- No REPO.md field or state format changes, so no migration is needed.

## Lint

`commands.lint` exits 0 in the scratch: py_compile, allow-coverage (20 OK), load-budget (8 OK), and migration-check all pass. shellcheck is absent locally and was skipped; no migration changed.

## mutation-items.py check

I ran `mutation-items.py check <task checkout> origin/main ENG-322-implementer-4.md ENG-322-implementer-6.md` with no `--skip-hash` or `--skip-item`, since no acceptance-test report exists. It printed no item or hash problems. Every item has an item row and the newest hash is current. The only lines it printed were skips:
- sandbox dotfile placeholders in the task checkout ("unreadable");
- `tests/acceptance/models/drive-loop.json` ("unrecognized test file kind"). That file holds only a state description and no assertions.

I checked the claim rows by reading them; finding 1 is the only gap. The other new claim rows check their claims:
- `test_drive_loop.py:252`: the open-PR mover break gives a drained pick, and line 256 (no `not run:`) checks "runs a pass".
- `:260`: the `A -> rule.forced` break fails line 264 (`skipped next.py pick run`).
- `test_next_property.py:136`: the "answered item forces" row fails 142, and the "otherwise unforced" row fails 145.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

1. `scripts/next.py:28-29`: the unchanged clause "the unforced `run` for a row in a gate status" is untrue while an answered item exists. Lines 17-20 and 64 state the exception, which is why this is not blocking. Possible rewrite: "the `run` for a row in a gate status (unforced unless an answered board item exists)". Carried from review 5.
2. `scripts/next.py:27,64,68` and `scripts/drive-loop.py:50`: the edited docstring lines run to 120-150 columns, while the rest of each docstring wraps near 100. Carried from review 5.
3. `tests/acceptance/test_drive_loop.py:258-259`: there are two blank lines between methods inside `LeanLoopTest`; the rest of the file uses one. Carried from review 5.
4. `tests/acceptance/test_drive_loop.py:224`: `LeanLoopTest.board` now holds a (file, contents) pair, which is `checkpoint.json` in one test. A name like `state_file` would fit better. Carried from review 5.
5. `ENG-322-implementer-6.md` Tests run: the whole-file run of `test_drive_loop.py` ran in the background and its result was not captured. The rework did not touch that file's tests (`drive_loop_stubs.py` changed only comment order), so criterion 7 still rests on report 4's full-suite run.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Coverage

I reviewed every changed file:
- production code: `scripts/next.py` and `scripts/drive-loop.py`;
- prose: `commands/manage.md`, `references/manage/lean.md`, `references/manage/questions.md`;
- tests: `drive_loop_stubs.py`, `models/drive-loop.json`, `test_drive_loop.py`, `test_drive_loop_model.py`, `test_drive_loop_port.py`, `test_next.py`, `test_next_chat.py`, `test_next_property.py`.

Test files across the whole branch: no test was deleted or weakened in the rework. I applied the REPO.md Review checklist sections Every diff, Engine prompts, and Scripts, with no findings beyond those above. No LSP tool was available. I ran no tests and no mutations.

## Required fixes

- [ ] tests/acceptance/test_next_property.py:136 - In the implementer report's Mutation checks, replace the claim row `claim test_next_property.py:136 "gate status run"`. Its current failing line (144) checks the oracle, not the pick. Run this break: `scripts/next.py:465` gate-status row pick `"run"` -> `"continue"`. Before the break `m` gives `pick: run` (one `spec_ready` row, plain mode, no earlier rule); after it, `pick: continue`. Record the failing line as `test_next_property.py:142`.

## Verdict
verdict: REQUEST_CHANGES
tip: 8ac0a2b358d64f903da0f6036dfe4885af6068ef
text-only: no
