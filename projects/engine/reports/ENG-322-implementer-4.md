# ENG-322 implementer report 4

- Ticket ENG-322, branch `eng-322-next-py-answered-items`, tip `c899a64a534afad525067622d4cdb5d222ebcc70`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-322-next-py-answered-items`
- Base `origin/main` d7f67fa2. One commit.

## Files touched

- `scripts/next.py`: `answered_note` helper, `notes(s, rule)` names answered ids (not on the lean pass rule, whose `why:` already names them), `decide` forces any pick while `answered(s)` is non-empty; docstring updated (why, forced, merge, lean paragraph).
- `scripts/drive-loop.py`: header comment at the `forced: yes` rerun sentence.
- `commands/manage.md`: Mode `next` step 2 routes answered items named on `why:` before the picked mode's work.
- `references/manage/questions.md`: "At the start of every mode" states the drive-pass trigger.
- `references/manage/lean.md`: Picks says the lean `run` pick is `forced: yes` while an answered item remains.
- `tests/acceptance/test_next.py`: new tests, edited rows (below).
- `tests/acceptance/test_next_chat.py`, `test_next_property.py`, `test_drive_loop.py`, `test_drive_loop_model.py`, `test_drive_loop_port.py`, `drive_loop_stubs.py`, `models/drive-loop.json`: edited as below.

## Tests run

- Full suite `python3 scripts/test-parallel.py`: 157/157 modules passed (before the last property-test refactor; after it, `test_next_property.py` re-run alone: 4 tests, 2 skipped (hypothesis absent), OK; `test_next.py` 62 OK).
- `test_allow_coverage.py` (20 OK), `test_load_budget.py` (8 OK), py_compile OK.
- New: `test_next.py` `test_answered_items_force_the_pick_and_are_named_on_why` (rows: gate-status row, nothing else, lean low-risk row, lean pass; three answered ids with Q10 and an open Q2, named once, sorted numerically), `test_open_and_queued_items_leave_forced_and_why_alone`; `test_drive_loop.py` `test_lean_loop_reruns_an_unchanged_pass_while_an_answered_item_forces_the_pick`; `test_next_property.py` `test_an_answered_item_forces_a_gate_status_run_that_is_otherwise_unforced` (runs without hypothesis).
- The hypothesis property test (`test_forced_pick_runs_unless_an_earlier_rule_fires`) is skipped locally (hypothesis not installed, no pip). Its body is now `check_forced`, which the non-hypothesis example test also calls, so the oracle's forced term is exercised locally; the drawn-state run happens only in CI. Not run locally.

## Pre-existing tests edited

- `test_next.py:test_lean_drains_only_when_nothing_a_pass_can_act_on_remains`: expected `forced` is `yes` when the board holds an answered item; added a "several answered items" row; asserts the ids are named once. Ticket Scope (test of the changed behavior).
- `test_next.py:MergePickTest.assert_merge` and `test_then_is_the_pick_with_the_rule_off`: rows carry the forced value (`yes` for "lean with an answered item", new "plain with an answered item"); `then` still equals the rule-off pick, rule-off pick's `forced` also asserted. Ticket Scope (merge with an answered item).
- `test_next_chat.py:test_milestone_pick_stands_when_any_condition_fails` row "answered handoff": `forced` is `yes`. Scope example.
- `test_next_property.py`: `oracle()` returns a fifth value (answered item exists); forced term includes it; callers updated; the forced property extracted to `check_forced`. Criterion 6.
- `test_drive_loop.py` (`LeanLoopTest`, `PluginUpdateTest`, `YieldTest`-style setups), `test_drive_loop_model.py` (`answered` world writer became `open_pr`), `test_drive_loop_port.py:test_restart`, `models/drive-loop.json` state `idle` wording: setups that used an answered board only to give a lean pass a pick now write a checkpoint with an open PR (`drive_loop_stubs.OPEN_PR`), which keeps the pick unforced, pinning the old behavior in setup as Scope allows. `test_lean_loop_with_an_answered_item_runs_a_pass` renamed `test_lean_loop_with_an_open_pr_runs_a_pass`; the answered case is the new rerun test.

## Doc claims

- `scripts/next.py` docstring: "names every answered board item, sorted by id number, as `answered Q<n>, ...` in the parenthesis after the reason whenever one exists (the lean pass-for reason already names them)" - `notes`/`answered_note`; the lean pass rule skips the note in `notes`.
- "always yes while an answered board item exists" - `decide`: `rule.forced or bool(answered(s))`, for every pick except the exit-1 rows, which raise first.
- "`merge` (forced: no, yes with an answered board item; plain and lean)" - same line; `then:` untouched.
- "`forced: no` (`yes` when an answered board item is among them)" lean pass-for - same.
- "one in a gate status picks `run` unforced unless an answered board item exists" - same.
- `commands/manage.md` step 2, `references/manage/questions.md`, `references/manage/lean.md`, `scripts/drive-loop.py` header: prose of the same rule; `drive-loop.py` `forced = "forced: yes" in pick` reruns on it (tested by the new loop test).

## Bug regression

- Regression: `tests/acceptance/test_next.py` `test_answered_items_force_the_pick_and_are_named_on_why`.
- Base d7f67fa2 in scratch `regress-322` (removed after): `python3 -m unittest discover -s tests/acceptance -p test_next.py -k test_answered_items_force`. Failed 4 of 4 rows on `AssertionError: Tuples differ: ('run', 'no') != ('run', 'yes')` (and `('continue', 'no') != ('continue', 'yes')`), i.e. the `forced` assertion at line 217.

## Mutation checks

`at c899a64a534afad525067622d4cdb5d222ebcc70 91626fb86ef7e3b1` (mutation-items.py, `drive-loop.json` skipped: unrecognized kind)

Runs in scratch `mutate-322` (branch tip, tree clean so nothing copied; no provisioning needed, stdlib). `tree-record.py` before: empty status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; after: identical hash, empty status. Breaks made in `scripts/next.py` unless noted. A = `rule.forced or bool(answered(s))` in `decide`.

| Item | Break | Alternative | Failing line |
|------|-------|-------------|--------------|
| tests/acceptance/test_drive_loop.py:252 | next.py `movers` drops `open PRs` (lean drains) | | test_drive_loop.py:256 |
| tests/acceptance/test_drive_loop.py:260 | A -> `rule.forced` (base) | | test_drive_loop.py:264 |
| tests/acceptance/test_drive_loop.py:264 | A -> `rule.forced` | | test_drive_loop.py:264 |
| tests/acceptance/test_drive_loop.py:265 | drive-loop.py message `skipped` -> `ignored` | | test_drive_loop.py:265 |
| tests/acceptance/test_next.py:196 | A -> `rule.forced` | | test_next.py:217 |
| claim test_next.py:196 "answered items force the pick" | A -> not forced for gate-status row / continue / lean pass | forced only on some rules | test_next.py:217 |
| claim test_next.py:196 "are named on why" | `notes` never appends answered note | | test_next.py:219 |
| tests/acceptance/test_next.py:211 | A skips lean gate-status row (lean low-risk row); skips continue (nothing else); skips lean pass | per-row | test_next.py:217 |
| tests/acceptance/test_next.py:217 | A -> `rule.forced` | | test_next.py:217 |
| tests/acceptance/test_next.py:218 | gate row text `standalone` -> `single` | | test_next.py:218 |
| tests/acceptance/test_next.py:219 | answered_note names first id only; lexicographic sort (Q1, Q10, Q3); no note | first-id / string sort | test_next.py:219 |
| tests/acceptance/test_next.py:221 | forcing keyed off any board item | any board item instead of `answered` | test_next.py:228 |
| claim test_next.py:221 "open ... items leave forced alone" | `answered()` also counts `open` | | test_next.py:228 |
| claim test_next.py:221 "queued ... leave forced alone" | `answered()` also counts `queued` | | test_next.py:228 |
| claim test_next.py:221 "leave why alone" | note appends text when board non-empty, no answered | | test_next.py:230 |
| tests/acceptance/test_next.py:228 | forced by any board item | | test_next.py:228 |
| tests/acceptance/test_next.py:229 | note `answered none` appended when no answered item | | test_next.py:229 |
| tests/acceptance/test_next.py:230 | note `open items` appended when no answered item | | test_next.py:230 |
| tests/acceptance/test_next.py:398 | A -> `rule.forced`; lean pass not forced | | test_next.py:398 |
| tests/acceptance/test_next.py:402 | `notes` also appends on lean pass (duplicate ids) | | test_next.py:402 |
| claim test_next.py "several answered items" row | first id only / lexicographic sort | | test_next.py:400 |
| tests/acceptance/test_next.py:610 | A not forced for merge | | test_next.py:610 |
| tests/acceptance/test_next.py:818 | A not forced for merge | | test_next.py:818 |
| tests/acceptance/test_next.py:822 | A not forced for continue (plain row) / lean pass (lean row) | | test_next.py:822 |
| tests/acceptance/test_next_chat.py:130 | A not forced for milestone record | | test_next_chat.py:130 |
| tests/acceptance/test_next_property.py:136 | A -> `rule.forced` | | test_next_property.py:142 |
| tests/acceptance/test_next_property.py:141 | oracle answered -> False | | test_next_property.py:141 |
| tests/acceptance/test_next_property.py:142 | A -> `rule.forced` | | test_next_property.py:142 |
| tests/acceptance/test_next_property.py:144 | oracle answered -> True | | test_next_property.py:144 |
| claim test_next_property.py:145 (check_forced, called from the test) | milestone record rule always forced | | test_next_property.py:121 |

The chosen-alternative break "forcing keyed off any board item" and "queued/open count as answered" are the rejected implementations (criterion 3). Ticket's merge `then:` claim: breaks on merge forcing fail 610/818; `then:` equality at test_next.py:823 is pre-existing and unchanged.

## Codegen, build, lint

- codegen/build empty. Lint: `python3 -m py_compile` over bot, scripts, tests, migrations OK; allow-coverage and load-budget OK; `migration-check.py` ran last in the chain (exit 0 output shown only for the two unittest runs). shellcheck not run (migrations untouched).
- `commands.unit` (bot tests) not run separately; bot/ untouched.

## Invariant check

- Rules agree across agents: manage.md, questions.md, lean.md, drive-loop.py header, next.py docstring all state the answered-item trigger; `drive-loop.py` reruns on `forced: yes` unchanged.
- Plugin paths portable: no path added. Merging stays gated: no ready/merge/PR call added.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds or changes

None found beyond the ticket's bug.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: c899a64a534afad525067622d4cdb5d222ebcc70
