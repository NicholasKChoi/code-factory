# ENG-282 review (4)

- Branch `eng-282-checkout-model`, tip `734544609ba3d425304bae59fc8961240845e3c7`, base `origin/main` (`fc5887baba5501cef53bc7718b697fa4dbef3c71`). Full review (not delta), in scratch `review-eng-282-checkout-model`.
- Diff: `tests/acceptance/models/checkout.json` (new, 323 lines), `tests/acceptance/test_checkout_model.py` (new, 574 lines). Nothing else.

## Blocking findings

1. `tests/acceptance/test_checkout_model.py:215` - convention - `state_legacy` calls `git worktree add -q -b eng-1 <root>/eng-1 origin/eng-1` by hand. That is exactly what `Scratch.legacy_worktree(BRANCH, f"origin/{BRANCH}")` does (`fixture.py:147-154`: same path `<factory>/worktrees/<branch>`, same `-b`). Ticket Scope item 2 names this helper ("legacy worktrees through `Scratch.legacy_worktree`"), and `test_checkout.py:565,599,1212` use it. Why it matters: the copy repeats the worktree-root path logic the fixture owns, so a change to the fixture's legacy layout skips this test. Direction: `self.s.legacy_worktree(BRANCH, f"origin/{BRANCH}")` in `state_legacy`. `state_legacy_detached` and `state_legacy_differs` can stay hand-written, since the helper cannot put a detached or other-branch worktree at `<root>/eng-1`.
2. `tests/acceptance/test_checkout_model.py:124` and `:110` - convention - dead code. `World.tip()` has no caller in the file (grep finds only its definition). `make_clone`'s `tag` and `project` parameters are never passed: its only caller, `:231`, passes just the path. common.md Code shape bans dead code, and a PR reviewer would flag it. Direction: delete `tip()`. Drop the `tag`/`project` parameters and their two `if` blocks from `make_clone`, leaving `git init -b side` and the one commit.
3. `tests/acceptance/test_checkout_model.py:3-5` - contract (text) - the module docstring lists the bystanders as "(a `debug/eng-1` task checkout, a stale worktree admin dir)". `state_task_bad_graph` (`:162-167`) builds a third one: another project's unreadable `projects/broken/TASK-GRAPH.md`, which `read_world` reads (`:276`). Facts kept: every state is a world around `<root>/eng-1`; the world covers what sits there, its graph row, and how it relates to origin's `eng-1`; the debug checkout; the stale admin dir. Replacement for lines 3-5, verbatim:
   "Every state is a world around the path `<root>/eng-1` (what sits there, its graph row, how it relates to
   origin's `eng-1`), plus the few bystanders the cases need (a `debug/eng-1` task checkout, a stale
   worktree admin dir, another project's unreadable TASK-GRAPH.md). Builders create task and scratch checkouts with the shell original from"
   Line 6 stays as it is.

## Acceptance criteria

1. `load_model` accepts the model and the model test passes on the live `.sh`: **pass**. The class is generated at import, so `_generate` and `load_model` check totality (26 states x 17 inputs = 442 pairs: 10 per-state inputs x 26 + 7 `*` transitions = 267 transitions, no `impossible`), reachability (every state is in `initial`), and `exits` use. `test_modelcheck.py:154` (`test_every_shipped_model_loads`) also loads it. The implementer's run: 270 tests OK in 85 s. Review runs no acceptance tests.
2. Input argv covers every subcommand and exits 0-5: **pass**. `test_inputs_cover_every_subcommand_and_a_usage_error` (`:561`) and `test_every_exit_code_is_produced_by_a_transition` (`:567`). The mutation record has a row for every item and claim.
3. Each Scope item 3 case has a transition and the predicates read disk, and the mutations are recorded: **pass**. I checked the list case by case against the JSON (clean: lines 240-265; scratch: 109-135; remove: 188-239; task: 55-108; fetch: 136-187; convert: 266-317; project and factory args: 318-321). The `to` predicates go through `read_world`, which reads the target on disk. The implementer's production-break table records every mutation the criterion requires (clean keeps or removes the wrong checkout, scratch and remove act on refused targets) and names the failing test. Two weaker spots are under Non-blocking notes.
4. A transition that calls `gh` or changes origin's refs fails: **pass**. `assert_untouched` is registered per world (`:82`) and runs before `s.cleanup` (LIFO). Mutations are recorded at `:31` and `:34`.
5. No pattern pins an interpreter word or the `.sh` extension: **pass**. `:570-574` checks every pattern against `INTERPRETER_OR_EXTENSION`. I read the rerun patterns `\S+ '\S*{script}' convert '\S+'`: they match `python3 '<self>' convert '<factory>'`.
6. No other test file is added, `checkout.sh` and `test_checkout.py` are unchanged, and `test_checkout.py` runs once: **pass**. The diff stat shows only the two new files. The test does not import `test_checkout`.
7. `commands.lint` passes, and the shard, load-budget, and allow-coverage tests pass: **pass**. I ran `commands.lint` in the scratch through `run.sh`: exit 0, with allow-coverage 19 OK and load-budget 8 OK. I did not run `test_ci_shard.py` (an acceptance module). It discovers modules by `glob("test_*.py")` (`test_ci_shard.py:43`), so a new module needs no edit; the implementer recorded 8 OK.
8. No INVARIANTS.md regressions: **pass** (below).

Chore check: no behavior the owner sees changes, no production file is touched, and no pre-existing test assertion changes. Pre-existing tests edited: none, which matches the implementer report.

## Invariants touched

- Merging stays gated (Paths `scripts/**`; listed on the ticket): **holds**. The diff touches no script. The model test makes any `gh` call fail its test.
- No other INVARIANTS.md entry's `Paths:` matches `tests/acceptance/**`.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-282-implementer-3.md`: exit 0. Its only output is the expected skip, `tests/acceptance/models/checkout.json: unrecognized test file kind`, so the hash is current and every item has a row. No acceptance-test report exists for this ticket, so I used no `--skip-hash` and no `--skip-item`. I read the claim rows: each failing line is the assertion that checks that claim (`:564`, `:565`, `:568`, `:572`, `:574`).

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `scratch-own-on-scratch` (json:120) cannot tell a replaced scratch from a kept one. The builder and the input both leave a fresh scratch at `origin/main`, so a script that kept the existing own scratch and printed `created` would pass. The implementer's break failed only because it hit `lost a race`. To make it observable, the own scratch's builder could leave a marker (an untracked file) and the post-input state could require it gone. That needs a separate state.
- `fetch` transitions (json:146-160) check only the `fetched main <sha>` line. No predicate reads `refs/heads/main` in the checkout, which is absent before the fetch (`clone_into_tmp` deletes every local branch) and present after. A port that fetched into the wrong ref but printed a sha would pass.
- `silence_rebase` (`:187-194`) drops all `git rebase` output, so the model does not pin that the script relays git's failure text with its prefix. That is acceptable under the git-version lesson; `test_checkout.py` keeps that coverage.
- `state_task_archived` (`:159`) and `Scratch.add_row` call `scripts/graph.sh` by path. The graph port will need to update both.
- The exact stderr line counts were recorded on git 2.43. CI's newer git is not yet exercised on this model (LESSONS.md, git behavior that varies by version). The obvious variable source, rebase output, is already silenced.

## Coverage

- Read in full: both new files, `tests/acceptance/modelcheck.py`, `fixture.py` (`Scratch`), the `CheckoutCase` setup in `test_checkout.py`, `test_modelcheck.py` (Toy mixin layout, which `World` follows), the `checkout.sh` header and its `cmd_fetch`, `cmd_scratch`, `clone_into_tmp`, `fetch_branch`, `git_q`, `die`, and `replay`/`undo_replay`.
- Profile: REPO.md, LESSONS.md, CONTEXT.md, INVARIANTS.md, spec-checklist.md (no item's `Paths:` matches `tests/acceptance/**`; the unscoped items hold: no Key surfaces touched, nothing out of scope, no open question answered), PROJECT.md, and design/M7.md "State machine model".
- REPO.md Review checklist: Every diff steps do not apply (no REPO.md field, state format, prompt, or rule change). No section's `Paths:` matches `tests/acceptance/**`.
- Not done: no UI (`commands.preview` empty), no review bot, no LSP. I ran no acceptance tests and judged the model run by the implementer's record.

## Required fixes

- [ ] tests/acceptance/test_checkout_model.py:215 - In `state_legacy`, replace `self.git("worktree", "add", "-q", "-b", BRANCH, self.p(BRANCH), f"origin/{BRANCH}")` with `self.s.legacy_worktree(BRANCH, f"origin/{BRANCH}")`.
- [ ] tests/acceptance/test_checkout_model.py:124 - Delete the unused `World.tip()` method. In `make_clone` (`:110`), drop the unused `tag` and `project` parameters and their two `if` blocks.
- [ ] tests/acceptance/test_checkout_model.py:3 - (text) Replace docstring lines 3-5 with exactly:
  "Every state is a world around the path `<root>/eng-1` (what sits there, its graph row, how it relates to
  origin's `eng-1`), plus the few bystanders the cases need (a `debug/eng-1` task checkout, a stale
  worktree admin dir, another project's unreadable TASK-GRAPH.md). Builders create task and scratch checkouts with the shell original from"

## Verdict
verdict: REQUEST_CHANGES
tip: 734544609ba3d425304bae59fc8961240845e3c7
text-only: no
