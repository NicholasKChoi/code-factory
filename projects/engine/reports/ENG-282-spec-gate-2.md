# ENG-282 spec-gate (round 2)

Read at `origin/main` (fetched). ENG-264 is integrated, so `tests/acceptance/modelcheck.py` and `tests/acceptance/models/toy.*` exist on main. Ticket-lint exited 0 with warnings only.

## Checks

- Grounded scope: `scripts/checkout.sh`, `tests/acceptance/test_checkout.py`, `CheckoutCase` (with its gh logger and `assert_no_gh_call_and_origin_untouched`), `Scratch.add_row`, `Scratch.legacy_worktree`, `ModelCase`, and `load_model` all exist. The two new files are marked new. The exit-code list 0-5 and the exit semantics match the `checkout.sh` header.
- Testable criteria: all criteria run as tests, lint, or mutation records. Scope fixes the set of cases and their boundaries. No pinned counts and no quoted current names.
- Open questions: none. Invariants: the entry is named and consistent. Contracts: model format and `ModelCase` names match modelcheck.py.
- Risk standard is correct. The lint critical-path warning applies only if `read_rows`, `judge_checkout`, or `clear_scratch_path` change. This ticket changes none and Scope says so.
- Sibling-overlap warnings (ENG-267 to ENG-307): this ticket only reads the shared files and edits none of them, so parallel runs are safe. No throwaway work: ENG-283 consumes this model.
- Docs: grepped README, docs, commands, agents, references, pipelines, ci.yml, and test_ci_shard for model-file listings. No stale statement.
- Unverified assumptions: none is right for test-only work against the live script.

## Notes (non-blocking)

- Criterion 5 says no pattern pins "an interpreter word". The implementer should treat that as at least `bash`, `sh`, `python`, `python3`, and the `.sh` and `.py` extensions, matched as whole words.
- Criterion 6, "`unittest discover` runs `test_checkout.py`'s tests once", is easiest to meet by not importing `CheckoutCase` or its subclasses into the new module's namespace. Copy or share only the helper functions.
- The tests that criteria 2 and 5 call for (an argv-coverage test and a pattern-wording test) must live in `test_checkout_model.py`. Criterion 6 allows no other new test file.
- `origin.commit` must come from the `origin/main` tip at implementation time, as Scope says.

## Verdict
verdict: READY
