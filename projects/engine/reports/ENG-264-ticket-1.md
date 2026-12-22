# ENG-264 ticket report 1

No ticket written. Row A cannot be specced with the design's names: they collide with files that already exist at origin/main 42dbe68.

## Collision (evidence at origin/main 42dbe68)

- `tests/acceptance/test_model.py` already exists. It is the acceptance test of `scripts/model.py` (the per-agent, per-risk model chooser). Row A and the design put the checker's own test at `tests/acceptance/test_model.py`, which would overwrite it.
- `tests/acceptance/model.py` (the checker module, imported as `model` by every `test_<name>_model.py`) has the same module name as `scripts/model.py`. Python holds one `model` per process:
  - `tests/acceptance/test_model.py` runs `sys.path.insert(0, scripts)` and then `import model`.
  - `scripts/run-pass.py`, `scripts/runlog.py` and `scripts/gate-skip.py` also `import model` from `scripts/`.
  - Acceptance runs put `tests/acceptance` on `sys.path`: `unittest discover -s tests/acceptance`, and CI's `PYTHONPATH=tests/acceptance`.
  - Whichever `model` is imported first wins in `sys.modules`. So `from model import ModelCase` fails or returns the chooser module, or the chooser's tests and the tests that load it get the checker. The result depends on test order.
- The class name `ModelCase` is also already defined locally in `tests/acceptance/test_model.py`. That is harmless once the file is renamed, but it is a second thing a reader finds under that name.

## What the design must settle (designer)

Names for: the checker module (design: `tests/acceptance/model.py`), its own test file (design: `test_model.py`), and the import line each of the 42 `test_<name>_model.py` files uses. All 42 ports and rows S1 and AQ1 use these names, so the choice cannot be left to the A ticket.

A proposal that keeps every other design name (`load_model`, `ModelError`, `ModelCase`, `Scratch.run(path, *args, impl=None)`, `Scratch.old_scripts(commit)`, the model JSON format) unchanged:

- Checker module `tests/acceptance/modelcheck.py`, with `from modelcheck import ModelCase` in each model test.
- The checker's test is `tests/acceptance/test_modelcheck.py`. The existing `test_model.py` for `scripts/model.py` stays untouched.
- The design's Layouts, Modules and Criteria-map rows, and the plan's rows A, S1, AQ1 and the "base names" Q6 text, change `model.py` and `test_model.py` to those names.

The other option is to rename `scripts/model.py` and its three importers. That is a far larger change, and every `model.py` mention in prompts would change, so I do not recommend it.

## Other facts checked, for the re-launch

- 42 `scripts/*.sh` exist at the base; `ci.yml` has two `actions/checkout@v7` steps (jobs `check` and `acceptance`), both at default depth.
- `Scratch.run` in `tests/acceptance/fixture.py` always runs `bash`; there is no `impl` parameter or `old_scripts` today.
- No other open ticket touches `fixture.py` or `ci.yml` that I could see; `fixture.py` is a hub file (REPO.md hubFiles lists only `docs/guide.md` and `commands/manage.md`, the plan says to treat `fixture.py` as a hub anyway).
- Once the names are fixed, A is a single ticket: standard risk, about 350 lines of logic as the plan sizes it, no dependency.

## Verdict

verdict: NEEDS_DESIGN
