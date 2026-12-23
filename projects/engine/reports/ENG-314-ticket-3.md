# ENG-314 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-314-stale-body-repo-no-slash.md

## Summary

"stale-body.py check rejects a repo argument without a slash as a usage error", component scripts, about 25 business-logic lines. Depends on ENG-278 and ENG-279 (both integrated) and now ENG-307 (in_review, PR 371). The criteria cover:

- the exit-2 usage error, with and without PR arguments, which fails at the base;
- slash repos still accepted;
- the new `impls` key in `load_model` (valid form accepted, each malformed form rejected, which fails at the base);
- generated tests honoring the key, without dropping `sh` tests of unmarked transitions, and totality unchanged;
- the stale-body model passing on both impls, with the new transition checked on `py` only;
- existing tests unchanged;
- no invariant regressions.

## What changed and why

Option chosen: a per-transition marker, `transitions[].impls`. It is an optional non-empty list of distinct names from `sh` and `py`, and a transition without it holds for both. It is the only one of the three options that keeps the `sh` check of the model's other transitions. Both `retired` (design M7 Extension points) and moving `origin.commit` would drop the `sh` check for the whole model.

The change goes in `modelcheck.py`:
- `_transition` reads the key;
- `_generate` filters impls per transition;
- totality, reachability and exits ignore the key;
- the module docstring is updated.

`test_modelcheck.py` gets `BAD_MODELS` rows and a `GeneratedTestsTest` case on the toy model. The stale-body transition `usage-check-repo` is marked `py`-only.

Why the ticket was wrong: Scope item 2 left the marking mechanism to the implementer, and assumed the ENG-264 format might already have one. I had not read `load_model` or `_generate`. Neither has a mechanism.

Risk: low becomes standard. `modelcheck.py` is shared test infrastructure that every model test depends on, and the ticket already listed an adjacent invariant, which the template's `low` excludes. No strongModelTrigger applies: the key is optional and additive, and existing model files keep their behavior.

Depends on: ENG-307 was added. It edits the same `modelcheck.py` (the `run_path` hook and its docstring sentence), so Scope reads that file in ENG-307's end state.

Branch work that still stands at tip 69dc45e: the script check, the `UsageTest` rows, and the model input and transition. The transition only needs `"impls": ["py"]`, and then the `modelcheck.py` change and its tests.

## Lint

`ticket-lint.py --graph ... --spec`:

- Error `risk: Risk 'standard' disagrees with the graph row ('low')`: the manager must set the ENG-314 graph row's risk to `standard`. Only the manager writes TASK-GRAPH.md.
- Warning `sibling-overlap` with ENG-309 on `tests/acceptance/modelcheck.py`: it stands. ENG-309 names that file only in its Out of scope ("other than what ENG-307 already made"), so it does not edit it.

Earlier `README.md` and `agents/` matches came from the searched-paths list in Scope item 6. That wording is fixed.

Self-check of spec-gate items: skipped, because the ticket is now `standard` and spec-gate runs it. The searches behind items 2, 11 and 17 were run:
- `test_modelcheck.py` was searched for tests that pin the transition key set or the generated count; none changes.
- The docs, README and prompts mention neither `modelcheck` nor `ModelCase`; the only statement made untrue is the `modelcheck.py` docstring.
- No rule exception is involved.

## Diagrams

None. The change stays in one component outside the core control loop.

## Open questions

None. The `impls` key is not in design M7's model key table. `On merge` records it in CONTEXT.md Key surfaces. A designer may want to add it to design/M7.md Contracts later, but that is not blocking.

## Overlap

- ENG-317 (upgrade-plan fails closed, spec_ready) adds new exits to `tests/acceptance/models/upgrade-plan.json`. Its `sh` impl from `origin.commit` will likely fail those transitions in the same way. It should depend on ENG-314 and mark those transitions `py`-only. Its ticket needs a re-spec or a note; I did not edit it.
- ENG-307 is the same-file dependency described above.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-314-stale-body-repo-no-slash.md
risk: standard
questions: 0
