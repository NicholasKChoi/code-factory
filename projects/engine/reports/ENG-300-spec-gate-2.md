# ENG-300 spec-gate report 2

Read at `origin/main`. `ticket-lint.py` exited 0 with warnings only. I made no scratch checkout and read files with `git show` and `git grep`.

## Checks

1. **Grounded scope.** READY.
   - `scripts/simplify-proof.sh`, `agents/simplify.md` line 57, `commands/upgrade.md` line 60, the `gate.py` docstring line 34, and `tests/acceptance/test_simplify_proof.py` all exist as described.
   - `SCRIPT`, `header_exits` (it splits at `set -euo`) and `SimplifyProofAllowTest` match the ticket.
   - `gate.py` line 357 calls `run_script("simplify-proof", ...)`. `plugin.py` `script_cmd` prefers `.py` and falls back to `.sh`, so no call edit is needed, as the ticket says.
   - `git grep` of `simplify-proof` outside `migrations/` finds nothing the ticket misses. `test_gate.py` and `test_plugin_callers.py` use only proof lines and the base name. `allow.py` uses the base name, which ENG-267 covers.
2. **Testable criteria.** READY.
   - Every criterion names a test or the model checker.
   - The lint's review-only warning is on criterion 7. That criterion covers prompt text no test can run, so reviewer confirmation is allowed.
   - The usage-error criterion (4) needs a new stderr assertion. The existing test checks only "cannot read report", but the criterion says a test reads stderr, so this is not a gap.
3. **Open questions.** None.
4. **Invariants.** The ticket lists them, and no criterion contradicts one.
5. **Contracts.** Names match the design. `modelcheck.py` `BASE_NAMES` already includes `simplify-proof`, and the checker supports the `{script}` placeholder in stderr patterns.
6. **Size.** About 100 LOC, so it is within the limit. The dependencies are stated.
7. **Diagrams.** None are triggered.
8. **Decisions.** The ticket agrees with the design's rule that a line naming the script uses the `.py` name.
9. **On merge.** `none`, which is correct.
10. **Risk.** `standard`. `simplify-proof.sh` is not in `criticalPaths`, and the `gate.py` change is a docstring only.
11. **Docs.** The stale-doc search found only the sites in Scope item 3: `agents/simplify.md`, `commands/upgrade.md`, the `gate.py` docstring, and the tests. `test_simplify_proof.py` is covered, and `allow.py` needs no edit.
12. **Input validation.** Does not apply. The arguments are positional triples and the script parses them by hand, unchanged.
13. **Correct as written.**
    - The quoted behavior matches the `.sh`: exits 0, 2, 3 and 4, the `missing`, `rerun`, `rebase` and `verdict` lines, the proof regex, and the `merge-base --is-ancestor` check.
    - The `fail()` prefix `simplify-proof.sh:` and the usage line both name the file, as the ticket says.
    - The model's stderr patterns can use `{script}` so the model passes on both the `.sh` and the `.py`. This is an implementer detail.
14. **No throwaway work.** ENG-299 edits the header comment and the `gate.py` docstring paragraph. ENG-300 depends on it, so the base already carries those edits when ENG-300 starts.
15. **Unverified assumptions.** Listed. Git and `--is-ancestor` run for real in the tests.
16. **Untested hotspots.** Does not apply, because the risk is `standard`.
17. **Rule exceptions.** The ticket adds none.

## Notes

- The lint reports `sibling-overlap` warnings on `commands/upgrade.md` (many ENG tickets) and on `scripts/gate.py` and `test_gate.py` (ENG-270, 273, 276, 278, 280, 283). They can run in parallel. Each ticket edits a different bullet or docstring line, and the rebase agent resolves any mechanical conflict.
- Criterion 8 compares the docstring with the header at `origin.commit`. That header already carries ENG-299's `batch-risk.py` edit, so the comparison holds when the PR base includes ENG-299.

## Verdict
verdict: READY
