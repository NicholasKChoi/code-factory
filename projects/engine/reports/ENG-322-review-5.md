# ENG-322 review 5

- Branch `eng-322-next-py-answered-items`, tip `c899a64a534afad525067622d4cdb5d222ebcc70`, base `origin/main` (d7f67fa2), one commit. Full review (first review of this ticket).
- Scratch: `worktrees/review-eng-322-next-py-answered-items` (removed after this report).

## Blocking findings

1. `tests/acceptance/drive_loop_stubs.py:176-180` - convention - `OPEN_PR` and its comment were put between the existing `# Stands in for run-pass.py: records its call, ...` comment and `DRIVER_STUB`, so that comment now heads `OPEN_PR` (a JSON checkpoint string) and `DRIVER_STUB` has no comment. It matters because a reader takes the run-pass stub description as describing `OPEN_PR`. Direction: move lines 178-180 (the `# A checkpoint that gives a lean pass work ...` comment and `OPEN_PR = ...`) above line 176, after `release_queues_rerun` and separated by the usual two blank lines, so that `# Stands in for run-pass.py ...` again sits directly above `DRIVER_STUB = """...`.
2. `tests/acceptance/test_next_property.py:136` - test - `test_an_answered_item_forces_a_gate_status_run_that_is_otherwise_unforced` claims the run is "otherwise unforced", but no assertion checks next.py's `forced` for that state without the answered item. Line 141 checks only the test's own oracle (`forced` False), and line 145 checks a different state (a milestone record plus a tagged item). Break `scripts/next.py:467` (gate-status row `forced` `False` -> `True`): every assertion in the test still passes, though its name says the run is unforced without the answer. Direction: after line 142 add `self.assertEqual(pick({**m, "items": []})["forced"], "no")`. The precondition holds because `m` without items has no answered item, no tagged or re-specced row, no milestone record, and risk `""` (no merge), so only the gate-status row fires. Before the break the line reads `forced: no`; after it, `forced: yes`, so the assertion fails. Record that break as a claim row for "otherwise unforced".
3. `ENG-322-implementer-4.md` Mutation checks - test - three tests in the diff have item rows but no claim rows for the claims in their names:
   - `tests/acceptance/test_drive_loop.py:252` (`with an open pr`, `runs a pass`);
   - `tests/acceptance/test_drive_loop.py:260` (`reruns an unchanged pass`, `while an answered item forces the pick`);
   - `tests/acceptance/test_next_property.py:136` (`an answered item forces`, `a gate status run`, `otherwise unforced`).

   The only `test_next_property.py` claim row names `:145` (`check_forced`), which is not one of this test's name claims. Direction: add one `claim <file:line>` row per claim, each with a break and the failing assertion that checks that claim. The existing breaks fit most of them: movers drops open PRs fails 256; `A -> rule.forced` fails 264 and 142; the gate-row text break fails on the pick. "Otherwise unforced" needs the assertion from finding 2.

## Acceptance criteria

1. pass: `test_next.py:196` row "gate-status row" prints `pick: run`, `forced: yes`, and the ids on `why:`. The implementer's base run at d7f67fa2 failed 4/4 rows on the forced assertion `test_next.py:217` (`('run', 'no') != ('run', 'yes')`), which is the assertion that names the bug. The fix is at the cause in `decide`/`notes` (`next.py:493-496`, `428-432`).
2. pass: rows "nothing else" (`continue`), "lean low-risk row", and "lean pass" in the same test. `test_next.py:219` requires exactly `Q1, Q3, Q10` (several ids, numeric sort, open Q2 excluded). The recorded break "first id only" fails 219, and the lean drained table's "several answered items" row adds the same check through `movers`.
3. pass: `test_next.py:221` (open Q1/Q2 plus queued Q3) asserts `forced: no` and the exact unchanged `why:`. The recorded "any board item" and "queued/open count" breaks fail 228/230.
4. pass: `test_next.py:796-823` rows "lean with an answered item" and "plain with an answered item" keep `then` equal to the rule-off pick. Exit 1 by code: `decide` raises `Failure` at `next.py:490-491` before `notes` or the forced value is computed, so an answered item cannot change an unreadable-file exit. The existing exit-1 tests are unchanged.
5. pass: in the docstring, the `why:` (14-16), `forced:` (17-20), `merge` (27), lean gate row (64), and lean pass-for (67-68) statements match `decide`/`notes`. `commands/manage.md:567-569`, `references/manage/questions.md:110-111`, `references/manage/lean.md:18-19`, and the `scripts/drive-loop.py:50` header also match. `drive-loop.py:1051/1150` reruns on `forced: yes`, and the fingerprint includes QUESTIONS.md (`drive-loop.py:726`), so a routed and deleted item counts as changed. See note 1.
6. pass: `check_forced` (`test_next_property.py:112-121`) includes the answered term, and the example test at 136 runs it without hypothesis. If the oracle ignored the answered item, `test_next_property.py:141` would fail, and in CI so would the drawn property for any answered state with an unforced earlier rule. The drawn property was not run locally (hypothesis absent, REPO.md Tooling gaps).
7. pass, on the implementer's record: a full suite run of 157/157 modules, then the changed property and next modules re-run. I ran no tests. Each pre-existing test edited is listed with its Scope rule; the setups that swap an answered board for `OPEN_PR` pin the old behavior in setup, as Scope allows, and leave their assertions unchanged.
8. pass: see Invariants.

## Invariants touched

- Rules agree across agents: holds. The answered-item trigger is stated in manage.md Mode `next` step 2, questions.md "At the start of every mode", lean.md Picks, the next.py docstring, and the drive-loop.py header. `pipelines/milestone.md:58` ("route answered items first") and `references/manage/merge.md:45` (`forced: no` when `then:` is `wait`/`drained`) agree: an answered item rules out `wait` and `drained`, through `movers` and the lean pass row. `pick: wait` handling in manage.md is unaffected for the same reason.
- Plugin paths stay portable: holds; no path added.
- Merging stays gated: holds; no gh pr create, ready, or merge call added.

## Spec checklist

- Key surfaces and names: `forced:`/`why:` line forms are unchanged; `answered Q<n>, ...` reuses the `movers` format. Holds.
- Out of scope: run-pass.py prescan, the drive-loop rerun logic, and the mode choice are untouched. Holds.
- No invented constants; no open questions. Holds.
- Naming: `answered_note` and `notes(s, rule)` are fine. See note 4 about the `board` attribute.
- Engine invariants: covered above. No REPO.md field or state format change, so no migration is needed.

## Lint

`commands.lint` passes in the scratch: py_compile, allow-coverage 20 OK, load-budget 8 OK, migration-check. shellcheck was absent and skipped, and no migration changed.

## mutation-items.py check

`mutation-items.py check <task checkout> origin/main ENG-322-implementer-4.md` (no acceptance-test report exists, so no `--skip-hash` or `--skip-item`) printed only `skipped tests/acceptance/models/drive-loop.json: unrecognized test file kind`. Every item has an item row, and the hash is current. For the model file, the edit is a state description with no assertions; the model test's world writer change is covered by the unchanged model assertions.

## Bot reconciliation

REPO.md has no `reviewBot` block; the section was skipped.

## Non-blocking notes

1. `scripts/next.py:28-29`: "the unforced `run` for a row in a gate status" is an unchanged line that is now untrue while an answered item exists. Line 64 and the `forced:` definition state the exception, so it is not blocking. Consider "the `run` for a row in a gate status (unforced unless an answered board item exists)".
2. `scripts/next.py:27,64,68` and `scripts/drive-loop.py:50`: the edited docstring lines run to 120-150 columns, while the rest of each docstring wraps near 100. Rewrap them.
3. `tests/acceptance/test_drive_loop.py:258-259,266-267`: two blank lines between methods inside `LeanLoopTest`. The file uses one elsewhere (for example 243, 251).
4. `tests/acceptance/test_drive_loop.py:227`: `LeanLoopTest.board` now holds a (file, contents) pair that is `checkpoint.json` in one test. A name such as `state_file` would say what it holds.
5. `tests/acceptance/test_next_property.py:144-145`: these lines check the test's oracle and `check_forced`'s non-answered branch, not this test's named claim. They are harmless, but they could live in their own example test.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Coverage

Reviewed every changed file:
- `scripts/next.py` (full rules table, `decide`, `notes`, `movers`, docstring) and `scripts/drive-loop.py` (header, `one_pass`, `fingerprint`);
- `commands/manage.md` Mode `next`, `references/manage/lean.md`, and `references/manage/questions.md`;
- the tests: `drive_loop_stubs.py`, `models/drive-loop.json`, `test_drive_loop.py`, `test_drive_loop_model.py`, `test_drive_loop_port.py`, `test_next.py`, `test_next_chat.py`, and `test_next_property.py`.

I also grepped `agents/`, `commands/`, `pipelines/`, `references/`, and `scripts/` for `forced` and `answered` statements, and checked `run-pass.py` (it does not read `forced`/`why`). REPO.md Review checklist: the Every diff, Engine prompts, and Scripts sections were applied, with no findings beyond those above. No LSP was available. I ran no tests and no mutations.

## Required fixes

- [ ] tests/acceptance/drive_loop_stubs.py:176 - Move the `# A checkpoint that gives a lean pass work ...` comment and `OPEN_PR = '{"openPRs": {"12": {}}}'` (lines 178-180) above line 176, so that `# Stands in for run-pass.py: records its call, ...` sits directly above `DRIVER_STUB`.
- [ ] tests/acceptance/test_next_property.py:142 - After line 142 add `self.assertEqual(pick({**m, "items": []})["forced"], "no")`, so the "otherwise unforced" claim is checked against next.py. Breaking `scripts/next.py:467` (gate-status row forced `False` -> `True`) turns it from `forced: no` to `forced: yes` and fails it. Record that break as the claim row.
- [ ] tests/acceptance/test_drive_loop.py:252 - In the implementer report's Mutation checks, add claim rows for the name claims of `tests/acceptance/test_drive_loop.py:252` (open pr; runs a pass), `tests/acceptance/test_drive_loop.py:260` (reruns an unchanged pass; answered item forces the pick), and `tests/acceptance/test_next_property.py:136` (answered item forces; gate status run; otherwise unforced). Each row names a break and the failing assertion that checks that claim.

## Verdict
verdict: REQUEST_CHANGES
tip: c899a64a534afad525067622d4cdb5d222ebcc70
text-only: no
