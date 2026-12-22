# ENG-282 review (6)

- Branch `eng-282-checkout-model`, tip `66c32bc2385dd732bd5d0702b6eada835f9f5174`, base `origin/main` (`fc5887baba5501cef53bc7718b697fa4dbef3c71`). This is a full review requested after the rework of my REQUEST_CHANGES at `734544609ba3d425304bae59fc8961240845e3c7` (reports/ENG-282-review-4.md). It ran in scratch `review-eng-282-checkout-model`.
- Diff against base: `tests/acceptance/models/checkout.json` (new, 323 lines) and `tests/acceptance/test_checkout_model.py` (new, 567 lines). Nothing else.
- Change since the bounced tip: `test_checkout_model.py` only (+3/-10). The model JSON is unchanged since review 4.

## Required fixes from review 4

1. `state_legacy` uses the fixture helper: **landed verbatim**. `:208` is `self.s.legacy_worktree(BRANCH, f"origin/{BRANCH}")`. The helper builds `<factory>/worktrees/eng-1` (`fixture.py:149`, `WORKTREE_ROOT = "worktrees"`), which is the same path as `self.p(BRANCH)` (`:70`). It uses the same `-b` call.
2. Dead code removed: **landed**. `World.tip()` is gone. `make_clone` (`:110`) now takes `path` only, and both `if` blocks are gone. A grep for `def tip`, `tag=`, and `project=` finds nothing.
3. Docstring text: **landed verbatim** at lines 3-6. Every fact from the earlier text survived: the world around `<root>/eng-1`, what sits there, its graph row, its relation to origin, the debug checkout, and the stale admin dir. The added fact is true by `state_task_bad_graph` (`:155-160`).

The rework touches nothing beyond these three fixes.

## Blocking findings

None.

## Acceptance criteria

1. `load_model` accepts the model, and the model test passes on the live `.sh`: **pass**. The JSON is unchanged since review 4, where I checked totality, reachability, and exit coverage. The implementer's run at this tip: 270 tests OK in 86 s. Review runs no acceptance tests.
2. Input argv covers every subcommand, and exits 0-5 are produced: **pass**. Checked by `:554-558` and `:560-561`. The claim rows in implementer-5 cite the current line numbers.
3. Each Scope item 3 case has a transition, the predicates read disk, and the mutations are recorded: **pass**. Case-by-case coverage is unchanged since review 4. For the changed `state_legacy` builder, implementer-5 re-ran the six legacy production breaks (`clean`, `scratch`, `remove`, `task`, `convert`, `convert` mounted), and each failed its own transition check.
4. A transition that calls `gh` or changes origin's refs fails its test: **pass**. `assert_untouched` is registered per world (`:82`), and the mutations are recorded in implementer-3.
5. No pattern pins an interpreter word or the `.sh` extension: **pass** (`:563-567`).
6. No other test file is added, `checkout.sh` and `test_checkout.py` are unchanged, and `test_checkout.py` runs once: **pass**. The diff stat shows only the two new files, and `test_checkout` is not imported.
7. `commands.lint` and the shard, load-budget, and allow-coverage tests pass: **pass**. I ran `commands.lint` in the scratch through `run.sh`: exit 0, allow-coverage 19 OK, load-budget 8 OK. `test_ci_shard.py` (8 OK) is from the implementer's record; I did not run it because it is an acceptance module.
8. No INVARIANTS.md regressions: **pass**.

Chore check: no production file changes, no behavior the owner sees changes, and no pre-existing test is edited.

## Invariants touched

- Merging stays gated (Paths `scripts/**`): **holds**. No script is touched, and the fake `gh` fails any test whose script calls it.

## Mutation record

I ran `mutation-items.sh check <task checkout> origin/main ENG-282-implementer-3.md ENG-282-implementer-5.md`: exit 0. Its only output was the expected skip of `models/checkout.json` (unrecognized test file kind). So the hash is current (the task checkout HEAD is `66c32bc`), and every item has a row. No acceptance-test report exists, so I used no `--skip-hash` and no `--skip-item`. I read the claim rows: each failing line is the assertion that checks its claim (`:557`, `:558`, `:561`, `:565`, `:567`).

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- Docstring line 5 is now about 135 characters, longer than the file's other lines (about 110). That is the text review 4 dictated, so it is cosmetic. Rewrapping it at the next edit would match the rest of the file.
- The notes from review 4 still stand: `scratch-own-on-scratch` cannot tell a replaced scratch from a kept one; the `fetch` predicates do not read `refs/heads/main`; `silence_rebase` drops git's rebase text; `graph.sh` is called by path; and the stderr line counts were recorded on git 2.43.

## Coverage

- Read in full: `test_checkout_model.py` at the tip, the delta against `7345446`, and `fixture.py` `legacy_worktree`. The JSON was reviewed in full in review 4 and is unchanged.
- Profile: the same profile files as review 4. No spec-checklist item, LESSONS.md entry, or REPO.md Review checklist section has `Paths:` matching `tests/acceptance/**`. The Every diff steps do not apply.
- Not done: no UI inspection (`commands.preview` is empty), no review bot, no LSP, and no acceptance tests.

## Verdict
verdict: APPROVE
tip: 66c32bc2385dd732bd5d0702b6eada835f9f5174
