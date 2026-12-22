# ENG-299 spec-gate report (4)

ticket-lint: 0 errors. The only warnings are `sibling-overlap` on ENG-269 and ENG-270. The ticket's re-spec section says why parallel is fine: the tickets edit different lines, one script name each, so the cost is a rebase conflict at worst.

Checked at `origin/main`.
- The gate.py and run-pass.py callers already go through the resolver. The `gate.py` batch-risk call is at line 296 via `run_script`. The `run-pass.py` call at line 933 is `self.script("batch-risk", ...)`.
- The message strings named in Scope exist as quoted: `gate.py` lines 299 and 304, `run-pass.py` lines 935 and 940, and `test_run_pass.py:1416-1420`.
- The `batch-risk.sh` mentions outside `migrations/` match the ticket's list. They are `agents/simplify.md:19`, `commands/manage.md:543`, `commands/upgrade.md:63`, `references/manage/prs.md:8`, the docstrings in `gate.py`, `run-pass.py` and `model.py`, the `simplify-proof.sh` header, and `test_batch_risk.py`.
- `tests/acceptance/test_plugin_callers.py` stubs `batch-risk` by name through the resolver. It names no file, so it is unaffected.
- `run-pass.py`'s `fake_plugin` helper copies the real scripts and overwrites one by name. That supports the new `.py` stub cases.
- `test_gate.py` has `GateCase`, `StartTest` and `PLUGIN_ROOT`. It has no plugin-copy helper yet, so the implementer builds one; the ticket says "in a plugin copy", which is enough.
- The `batch-risk.sh` behavior matches the ticket's model cases: warning text, exit 2 usage, and the output order.
- The gate half of the criteria is now tested: Scope item 3 adds new `test_gate.py` and `test_run_pass.py` cases. This closes the one gap in report 2.
- Criterion 56 now holds. The tests pass with the `.sh` deleted, because the callers use the resolver.

## Notes

- `run-pass.py` `script()` builds `{name}.sh exit 127: no script named ...` generically for every script. It is stale for all ported scripts and is left to a generic ticket. It does not affect the fast-path reason strings.
- The new `test_gate.py` case needs a plugin-copy helper like `test_run_pass.py`'s `fake_plugin`. The ticket leaves its shape to the implementer.

## Verdict
verdict: READY
