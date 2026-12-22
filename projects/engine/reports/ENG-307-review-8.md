# ENG-307 review 8 (rework 1)

- Branch `eng-307-drive-loop-model`, tip `dee30ce1150e4a3a0d353392c557047757dedf34`, base `origin/main`. Type Chore.
- I bounced `c8a4e58` in `ENG-307-review-6.md`, and that rework was not text-only. So this review covers the delta `c8a4e58..dee30ce` (commits `d57d5bb`, `dee30ce`, one file: `tests/acceptance/test_drive_loop_model.py`) and the code it touches. It checks that each Required fix landed and holds the whole branch's test files to the Bar. Review 6 reviewed the rest of the branch in full, and nothing outside the delta changed since then.
- Scratch: `review-eng-307-drive-loop-model`.

## Blocking findings

None.

## Required fixes from review 6

1. Stop end states read the stub calls and their own stop text. **Landed.**
   - `STOPS` (lines 75-84) gives each stop cause its own `LOG` key (`pass_failed`, `context_capped`, `forced_twice`, `usage_stuck`, `discovery_failed`, `refused`) and the stub calls it expects.
   - `stopped_as` (350) checks both. `end_kind` (384) returns None when a named start world's stop does not match.
   - `not-run` now needs sessions 0 (`sessions_as`, 357).
   - I reproduced each break from review 6 in my scratch, and each named transition now fails:
     - `drive-loop.sh:838` `-ge 1`: `test_sh_start_fail_twice` and `test_sh_start_driver_fails`.
     - `:851` `capped >= 1`: `test_sh_start_capped_twice`.
     - `:624` `usage_waits >= 1`: `test_sh_start_usage_cap_stuck`.
     - `:862` `skipped >= 1`: `test_sh_start_backlog_debug`.
   - All ten probed transitions pass at the tip.
2. `updated` checks the named file and that no further session ran. **Landed.**
   - `names_removed` (338-347) compares the `plugin-updated:` name, with its extension stripped and the ` (.py or .sh)` form split off, against `world.json` `removed`. `removed` is set by `removes_after_acquire` and by the `pass1-*` builders.
   - It also checks sessions and `pass N:` lines: 1 for `pass1-*`, 0 for `between-*`.
   - Reproduced:
     - `:708` printing `drive-loop.sh` fails `updated_pass1_next`, `_pass1_guard` and `_between_guard`. For `_pass1_guard` the message is `is_updated is false after the input`, which is the predicate's own check and not a setup error.
     - `:728` with `(( n > 2 ))` fails `updated_pass1_self`, `_pass1_next` and `_pass1_guard`.
3. `discovered` and `discovered-error` need sessions 2. **Landed** (`sessions_as`). With `[[ $result == error ]] && passes=no` inserted before `:691`, `test_sh_start_discovery_error` fails.
4. Claim rows for the resolver-failure test (now line 869). **Landed.** Each row's failing line checks its own claim:
   - "names plugin.py": the `echo lock` break fails at 844, the assertion that the name is in the log group.
   - "fails for another reason": the break that treats the failure as none fails at 838, the exit-1 stop.
5. Claim row "run once" for the discovery test (now line 798). **Landed.** It fails at 807, the assertion on the count of ids.

Each break above was reset with `git checkout --` and checked with `git diff --exit-code`. The scratch was clean at the end.

## Acceptance criteria

1. `load_model` accepts the model and every transition passes on the live `.sh`: **pass**. The implementer's run records 70 transitions OK. I ran 10 of the reworked transitions at the tip, all OK. The model JSON did not change in the delta.
2. Each of exits 0, 1 and 2 is produced by a transition: **pass**. Unchanged since review 6.
3. Each Scope item 6 case has a `from` builder and a `to` predicate that reads the result, and the four named removals each fail a transition: **pass**. Review 6's findings 1-3 are fixed and reproduced above. The four removals are unchanged from the record of `ENG-307-implementer-5.md`.
4. Start-missing for every file of the checked set: **pass** (unchanged; `StartMissingTest`).
5. Lease wait for `lock`/`plugin.py`, and an immediate request for a guard: **pass**. The `updated` predicate is now stricter. The lease and watch checks are unchanged.
6. The path hook runs for both impls after the builder: **pass** (unchanged).
7. A transition that calls `gh` fails: **pass** (unchanged).
8. Per-test plugin copy, live trees byte-identical: **pass** (unchanged).
9. No pattern pins an interpreter or one extension, and predicates accept both spellings: **pass**.
   - The new `LOG` keys either name no other script or accept `next\.(sh|py)`.
   - `names_removed` strips `.sh` and `.py` before it compares names.
10. No leftover processes, and locks free: **pass** (unchanged; `World.checked`, `Holder`).
11. `test_drive_loop.py` keeps every assertion and runs once, no extra test file, `drive-loop.sh` unchanged: **pass**. The delta touches neither file, and `drive-loop.sh` is not in `git diff origin/main...HEAD`.
12. `commands.lint` passes: **pass**. I ran it at the tip: exit 0, shellcheck ran, allow-coverage 20 OK, load-budget 8 OK, migration-check OK. I did not rerun `test_ci_shard`. The delta adds no test file and changes no CI input.
13. No INVARIANTS.md regressions: **pass**.

## Invariants

- **Merging stays gated**: holds. The delta changes no script, and the `gh` stub and the `World.checked` raise are unchanged.
- No other invariant's `Paths:` are touched.

## Contract and checklist

- Chore check: the delta is test-only. It changes no pre-existing test assertion and no behavior the owner sees.
- `mutation-items.sh check` over `origin/main` with `ENG-307-implementer-5.md` and `ENG-307-implementer-7.md` printed only `skipped tests/acceptance/models/drive-loop.json: unrecognized test file kind` (exit 0). So every item has an item row and the newest hash is current. There is no acceptance-test report for this ticket, so I used no skip flags.
- Doc claims (the `names_removed` and `sessions_as` docstrings, the `STOPS` comment): all three agree with the code.
- Test files across the branch: the delta only strengthens predicates, and no test was deleted or weakened.

## Bot reconciliation

REPO.md has no `reviewBot` block, so no bot ran.

## Non-blocking notes

- `end_kind` line 382: `restarted` still matches when `prompts` is empty. Only `restarted-lean` now needs prompts. The implementer's report says "restarted* ... now needs prompts", which is true for `-lean` only. The review 6 note about a second stub run on restart stays open, non-blocking.
- `World.count` (276) does the same thing as `World.sessions` (269) for `counter`. `snap` could use `count("counter")` and drop `sessions`. `snap` also calls `self.load()` twice (309-310).
- `sessions_as` docstring (356) reads as if it returns a count, but the function returns a bool ("Whether a started world's end state holds the sessions it expects ..." would be clearer).
- `StartMissingTest.check` (830) now has one caller. The table test (861-866) repeats its body instead of calling it. This predates the delta.

## Coverage

- Reviewed: the full delta in `tests/acceptance/test_drive_loop_model.py` (lines 1-560 and 795-872 read at the tip), plus the `drive-loop.sh` lines the breaks touch (624, 691, 708, 728, 838, 851, 862).
- Probes: single generated transitions only, run under single-line breaks in the review scratch. I ran no full suite and no `commands.acceptance`.
- REPO.md Review checklist: "Every diff" does not apply, since no REPO.md field, state format or prompt changed. There is no section for `tests/**`.
- No UI is involved, so no inspection ran.

## Verdict

verdict: APPROVE
tip: dee30ce1150e4a3a0d353392c557047757dedf34
