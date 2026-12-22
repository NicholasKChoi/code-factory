# ENG-264 ticket report 2

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-264-model-checker.md`

Summary: "Add the state-machine model checker for script ports". Feature, component scripts, milestone M7, risk standard, about 350 lines of logic (`tests/acceptance/modelcheck.py` about 300, `fixture.py` about 50), depends on none, `On merge: none`. The design's names are used as is, with the checker at `modelcheck.py` and its test at `test_modelcheck.py`; `scripts/model.py` and `test_model.py` stay untouched.

- Scope: `load_model`, `ModelError` and every validation rule, `ModelCase` (generation, predicates, impls, skip and fail on missing history), `Scratch.run` dispatch by extension with `impl`, `Scratch.old_scripts`, `fetch-depth: 0` on both checkouts, the 42-name constant, the missing-model check, and a toy model.
- Criteria cover one bad model per rule, line-by-line stream matching, class-creation errors, toy in both impls, live-versus-history `.sh` selection, `.py` generated only when present, `CI=true` fail, `old_scripts` caching and survival after cleanup, the missing-model check, the ci.yml depth check, and an unchanged chooser test.
- Diagrams: none (the single-component sentence).
- Overlap: TASK-GRAPH holds only ENG-258 (discarded), so no overlap or dependency.
- Lint: `ticket-lint.py --graph ... --spec` passes with no warnings. `Invariants` names "Merging stays gated" because lint matches the `scripts/` glob.

Choices I made that the design leaves open (the plan's Q4-Q6 are applied as written):
- Stream matching: the line count equals the pattern count, so `[]` means an empty stream. The design says "matched in order against successive lines" without saying whether extra lines are allowed.
- `old_scripts` cache: the design says "extraction into the scratch root, cached per commit per process", which conflicts. I specified one process-level directory removed at exit, not under any `Scratch` root, so one scratch's cleanup cannot break another.
- `RENAMES` lives in a separate ticket's `scripts/plugin.py`, which this ticket does not depend on. Scope reads it when that file exists and otherwise maps the name to itself. The rename branch is untested here; the first test for `run` → `run-command` comes with the `run` port.
- `old_scripts` extracts only `scripts/`, as the design says. A script that reads `templates/` or `migrations/` through its own location may need more in its port's model test (Unverified assumptions).
- The missing-model check is a function in `modelcheck.py`, so a test can feed it a temp plugin root and it can fail.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-264-model-checker.md
risk: standard
questions: 0
