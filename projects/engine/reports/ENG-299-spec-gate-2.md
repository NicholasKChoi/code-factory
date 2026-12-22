# ENG-299 spec-gate report

ticket-lint: 0 errors. Its only output was `sibling-overlap` warnings, on the pairs ENG-299/ENG-269 and ENG-299/ENG-270.

Checked at `origin/main`. The callers already resolve through `plugin.script_cmd`: `gate.py` `run_script` (line 124) and run-pass `script()` (line 242). All grounded names exist: `fast_path`, `test_batch_risk_fails`, `fake_plugin`, `ModelCase`, `load_model`, `Scratch.old_scripts`, and `BASE_NAMES` including `batch-risk`. The grep of `batch-risk` outside `migrations/` matches the ticket's list of sites: `agents/simplify.md`, `commands/manage.md:543`, `commands/upgrade.md:63`, `references/manage/prs.md:8`, `gate.py`, `run-pass.py`, `model.py`, `simplify-proof.sh`, `test_batch_risk.py` and `test_run_pass.py`. The `batch-risk.sh` header and behavior match what the ticket records.

## Notes

- The sibling-overlap warnings on ENG-269 and ENG-270 are about `README.md`, `commands/manage.md`, `commands/upgrade.md`, `scripts/run-pass.py` and `tests/acceptance/test_allow_coverage.py`. The tickets edit different lines (one script's name each), so they can run in parallel. The cost is a rebase conflict in the second to merge. Adding a one-line "parallel is fine because ..." to the ticket would settle the warning.
- Criterion 55 says the test "fails when the call still names the `.sh`". The callers use the resolver, so no call names a file. The check that holds is that the tests pass with the `.sh` deleted. Reword it to that.
- Criterion 54's "docstring names `batch-risk.py` and no `.sh`" is a wording assertion on a script. It is acceptable here because the script is code, but it needs no test of its own beyond the model test.
- `run-pass.py` `script()` builds `f"{name}.sh exit 127: no script named ..."` and `what=f"{name}.sh"` for every script, so it does not name `batch-risk.sh` specifically. It is stale for all ported scripts, so leave it to a generic ticket. It does not affect the fast-path reason strings, which are hand-written at lines 935 and 940.

## Spec gaps

- Acceptance criteria 56 - The gate half of "the gate's `issue:` line names `batch-risk.py`" has no test, and the ticket adds none. `test_gate.py` never makes `batch-risk` exit non-zero or warn, and no test asserts "every member treated as high". An implementer could change the strings with nothing failing, and a reviewer would have nothing to run. Fix: add to Scope item 3's tests a new `tests/acceptance/test_gate.py` case. It makes `batch-risk` exit non-zero, using a stub in a plugin copy, and asserts the `issue:` line names `batch-risk.py`, the exit code, and that every member is trimmed. A second case gives an unknown risk word and asserts the warning `issue:` names `batch-risk.py`. Update criterion 58's "edits are only renames" to allow these new tests. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
