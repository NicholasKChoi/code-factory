# ENG-282: Add the total state-machine model and model test for checkout.sh

- **Type**: Chore
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths include scripts/**; the model only runs the script under test, which never calls gh pr)
- **Unverified assumptions**: none
- **LOC estimate**: 0 (test-only: no business logic changes; `tests/acceptance/models/checkout.json` and `tests/acceptance/test_checkout_model.py` are the whole change)
- **Depends on**: ENG-264
- **On merge**: none
- **Source**: `design/M7.md` "State machine model", Behavior rules "port of `<name>`" and "model checker", criterion M7.6; `plans/M7.md` row S1 and "split ports"

## Context

M7 ports `scripts/checkout.sh` to Python, and the port must pass a total state-machine model on the old `.sh` and the new `.py`. This ticket writes that model and its `ModelCase` test against the live `.sh` only, so the port ticket (ENG-283) starts from a model already known to pass on the shell original. The change is test-only. `checkout.sh` is a `REPO.md` `criticalPaths` entry (symbols `read_rows`, `judge_checkout`, `clear_scratch_path`), but this ticket alters none of them, so Risk stays `standard`.

## Scope

This is a Chore: it adds tests and test data only, changes no behavior an owner or user sees, and edits no pre-existing test assertion. The model format, totality, `ModelCase`, and `from modelcheck import ModelCase` are the design's and ENG-264's (state of the code after that ticket); use their names exactly.

1. `tests/acceptance/models/checkout.json` (new): `script` `checkout`; `origin.path` `scripts/checkout.sh`; `origin.commit` the tip of `origin/main` at implementation time (a commit whose tree holds `scripts/checkout.sh`; the port ticket resets it to its own base); `kind` `stateful`; `exits` `[0, 1, 2, 3, 4, 5]` (the header's exit codes). State ids, input ids, and how the argument space splits into inputs are the implementer's (design, Left to tickets), subject to the coverage rules below. Every (state, input) pair is a transition or an `impossible` entry with a real `why`, as the design's Totality paragraph requires.
2. `tests/acceptance/test_checkout_model.py` (new): `from modelcheck import ModelCase`; one `ModelCase` subclass with `MODEL = "checkout"` and a `state_<id>`, `is_<id>`, `input_<id>` method for every state and input. Builders reuse the world-building the existing `tests/acceptance/test_checkout.py` already does (task checkouts, scratch checkouts for this and another project, untagged clones, legacy worktrees through `Scratch.legacy_worktree`, graph and archive rows through `Scratch.add_row`, dirty trees, diverged `origin/<branch>`, `CODE_FACTORY_MOUNTINFO`, `CODE_FACTORY_FETCH_TIMEOUT`); copy or share the helpers without importing `test_checkout` in a way that makes `unittest discover` run its tests a second time. The fake `gh` that fails the test when called, and the check that origin's refs did not change, carry over from `CheckoutCase`.
3. Coverage, as a rule: the model has transitions for every subcommand (`task`, `scratch`, `fetch`, `remove`, `clean`, `convert`) and for a usage error; every exit code in `exits` is produced by at least one transition that runs on the live `.sh`. The cases below each get a transition, with the `from` state built to put the world in that case and the `to` predicate reading what is left on disk, so a script that removes or keeps the wrong checkout fails:
   - `clean`: a task checkout on a live row, on no row, under `debug/`, a legacy worktree, and an untagged clone are kept; a task checkout only on retired or archived rows, and this project's scratch checkout, are removed; another project's scratch checkout is left silently; a graph or archive that cannot be read removes nothing and exits 1; the stale worktree admin dir `cleanup:` line.
   - `scratch`: refused (exit 2) at a task checkout, an untagged clone, another project's scratch, a plain dir holding a checkout, a file, and a symlink; an existing own scratch is replaced; an unknown `<ref>` exits 3.
   - `remove`: a task, a scratch, and a plain dir holding no checkout are deleted and the emptied parents removed; an untagged clone and a path inside another checkout exit 2; an absent target prints `absent`.
   - `task`: created, reused, and updated (fast-forward and a diverged origin); a dirty tree or an untracked file in the way, and a rebase the replay guard stops or that conflicts, exit 4 with the branch and tree unchanged; a legacy worktree at the path exits 5; a plain dir or untagged clone at the path exits 1; a missing `<base>` exits 3; `<base>` equal to `<branch>` and a bad `CODE_FACTORY_FETCH_TIMEOUT` exit 2.
   - `fetch`: updates listed branches; into a dir that is not a factory checkout, exit 2; an unresolvable branch, exit 3.
   - `convert`: a detached legacy worktree is deleted, one whose HEAD branch is not its path is skipped, an in-progress operation is skipped, a clean one is converted in place, and a mount point exits 3 with a `normal-shell:` line (through `CODE_FACTORY_MOUNTINFO`).
   - project and factory arguments: a bad project slug, a `<PROJECT_DIR>` with no `REPO.md`, and a wrong argument count exit 2.
4. Patterns in the model hold on the future `.py` too: stderr patterns that name the script use `{script}`, and no pattern pins an interpreter word, the `.sh` extension, or `bash` (the exit-5 and `convert` rerun text will change from `bash '<self>' convert` to `python3 '<self>' convert` in the port).
5. The existing `tests/acceptance/test_checkout.py` and `scripts/checkout.sh` are untouched. No `scripts/checkout.py` is added, so only the `sh` impl is generated. Adding a file to `tests/acceptance/` needs no edit to `ci.yml` (the shard list picks it up by glob). No doc or comment becomes untrue: searched `docs/`, `README.md`, the prompts, and `tests/acceptance/` for statements about the set of model files or `test_*_model.py` names; none.

**Out of scope:** `scripts/checkout.py`, caller edits, deleting `checkout.sh`, any change to `test_checkout.py`, `modelcheck.py`, or `fixture.py` beyond a helper the model test cannot do without (state it in the report), models for other scripts.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `load_model` accepts `tests/acceptance/models/checkout.json` (totality, reachability, and every exit in `exits` used by a transition), and the model test passes on the live `checkout.sh` for every transition
- [ ] A test reads the model test class's input methods and asserts the first argument of their argv covers `task`, `scratch`, `fetch`, `remove`, `clean`, and `convert`, and that exits 0, 1, 2, 3, 4, and 5 are each produced by a transition
- [ ] Each case listed under Scope item 3 has a transition whose `from` builder constructs that case and whose `to` predicate reads the checkouts left on disk; a mutation that makes `clean` remove a kept checkout (live row, `debug/`, legacy, untagged, other project's scratch) or keep a removable one fails a model test, and one that makes `scratch` or `remove` act on a refused target fails a model test (the implementer records each mutation and the failing test in the report)
- [ ] A transition that calls `gh` or changes origin's refs fails its test
- [ ] No model pattern pins `bash`, an interpreter word, or the `.sh` extension: a test over the JSON asserts no `stdout`/`stderr` pattern contains them, so the same model passes on a `.py` that prints `python3 '<self>' convert` and `checkout.py:` prefixes
- [ ] No test file other than `test_checkout_model.py` is added, and `scripts/checkout.sh` and `tests/acceptance/test_checkout.py` are unchanged with every existing assertion kept; `unittest discover` runs `test_checkout.py`'s tests once
- [ ] `commands.lint` passes, and `test_ci_shard.py`, the load-budget test, and the allow-coverage test keep passing
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-21 (review)
Source: reports/ENG-282-review-4.md; passed tips: none; bounced tip: 734544609ba3d425304bae59fc8961240845e3c7

### Required fixes
- [x] tests/acceptance/test_checkout_model.py:215 - In `state_legacy`, replace `self.git("worktree", "add", "-q", "-b", BRANCH, self.p(BRANCH), f"origin/{BRANCH}")` with `self.s.legacy_worktree(BRANCH, f"origin/{BRANCH}")`.
- [x] tests/acceptance/test_checkout_model.py:124 - Delete the unused `World.tip()` method. In `make_clone` (`:110`), drop the unused `tag` and `project` parameters and their two `if` blocks.
- [x] tests/acceptance/test_checkout_model.py:3 - (text) Replace docstring lines 3-5 with exactly:
  "Every state is a world around the path `<root>/eng-1` (what sits there, its graph row, how it relates to
  origin's `eng-1`), plus the few bystanders the cases need (a `debug/eng-1` task checkout, a stale
  worktree admin dir, another project's unreadable TASK-GRAPH.md). Builders create task and scratch checkouts with the shell original from"
