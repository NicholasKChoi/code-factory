# ENG-310 spec-gate report 2

Read at `origin/main` (ENG-267 and ENG-268 are integrated, so `scripts/allow.py` and `migrations/020-python-allow-rules.py` are at the base). ENG-309 and ENG-297 are not integrated, and neither is needed to read the code this ticket changes. No scratch checkout was made.

## Notes

- The lint `sibling-overlap` warning (ENG-312) is a false positive. ENG-312 edits only `docs/guide.md` and names `origin/main` as the version to check against. Nothing overlaps.
- Risk `standard` holds. The ticket touches no `criticalPaths` symbol and no strong-model trigger. `allow.py` only gains a flag that removes rules, and the migration calls no `gh`.
- The `stateVersion` equality tests (`test_pass_driver_migration.py:126` and `test_task_clones_migration.py:646`) compare against the highest migration number. They stay green when the migration and the bump land together. The ticket's "at least, never equal" rule is right for its own test.
- Criterion 9 is a docstring check. A reviewer may confirm it, since no test can run the docstring's wording. Once the gap below is fixed, the criterion can name the exact sentence.
- ENG-310 depends on ENG-309 only for effect: with `scripts/*.sh` present, nothing is pruned. The ticket's reasoning is sound.
- Scope says "none of these files is at the base in this form". That is stale for `allow.py`, `020-python-allow-rules.py` and the `.py` dispatch, which are at the base now. Only ENG-297's `migration-check.py` and ENG-309's deletions are still ahead of the base.

## Spec gaps

- Scope item 1, Settings file - a `permissions` or `allow` value of the wrong type is specified as "the handling a normal `allow` run already gives". Base `allow.py` has no such handling. `merge` calls `data.setdefault("permissions", {}).setdefault("allow", [])`, which raises a traceback or `AttributeError` on a string or list there. Only `sandbox` keys are type-checked. The implementer must invent the behavior, and the ticket's "a test pins it" has nothing to pin. Fix: state the rule. For `--prune`, a non-object `permissions`, a non-array `permissions.allow`, or a non-object top level exits 1 with stderr `allow.py: <settings>: <key path> is <value, cut to 40 chars>, not a JSON object|array; nothing written`, the same shape as the existing sandbox check. The file stays byte-identical. Add a criterion to the edge-paths item. Say whether the migration selects such a file, as 020 does for an unreadable file, or not. The Scope sentence says only invalid JSON counts as holding a rule.
- Scope item 1, last bullet, and the docstring criterion - the ticket says the docstring states "existing rules are never removed or edited". The base docstring (line 35) says "Existing settings are kept; rules already present are not duplicated". No sentence has the quoted meaning, so the implementer is told to narrow a claim that is not there. Fix: name that sentence as the one to amend, so it says `--prune` removes stale `.sh` rules and every other entry is kept. Reword the criterion to match. [mechanical]
- Scope item 1 and lint errors `migration-check.py` and `allow.sh` - these do not exist at `origin/main`, and the ticket does not say they are new or archived. Fix: write `migration-check.py` as "new in ENG-297, not at the base". Write `allow.sh` as "the archived implementation that `tests/acceptance/models/allow.json` and `test_allow_model.py` run (the live `scripts/allow.sh` is gone)". [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=2
