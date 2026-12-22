# ENG-281 spec gate (run 4)

Read at `origin/main` after `git fetch`. Lint: no errors. Warnings: `sibling-overlap` with ENG-269, ENG-270 and others, and `critical-path` for `scripts/checkout.sh`.

1. **Grounded scope.** Every named file exists at base. `git grep push.sh` over the repo outside `migrations/` finds exactly the sites in Scope: `agents/{babysitter,debugger,rebase,tech-lead}.md`, `pipelines/debug.md`, `commands/{init,manage,upgrade}.md`, `references/manage/prs.md`, `scripts/{push,rebase,checkout}.sh`, `tests/acceptance/test_allow_coverage.py:160` and `tests/acceptance/test_push.py:73`. Nothing is stale in `README.md`, `docs/`, `templates/`, `hooks/` or `bot/`. `push` is already in `modelcheck.py`'s ported-script list.
2. **Testable criteria.** Every criterion has an observable outcome. Each one is met by a test: the model test, `test_push.py`, `test_rebase.py`, the load-budget test or the allow-coverage test. The doc criterion is a search over prose only. The rule for added tests covers any site that changes later. Re-spec 1 resolved the earlier gap: the `run-pass.py` state-push criterion is now carried by the existing `test_plugin_callers.py` row plus the `script_cmd("push")` criterion.
3. **Open questions.** None.
4. **Invariants.** Named with reasons, and no criterion contradicts one.
5. **Contracts.** Matches the M7 "Ported script" contract. ENG-264, ENG-266 and ENG-268 are integrated.
6. **Size.** About 80 LOC, standard.
7. **Diagrams.** Correctly omitted.
8. **Decisions.** Consistent with the M7 design.
9. **On merge.** `none` is valid.
10. **Risk.** `standard` holds. The `checkout.sh` edit is comment text only, so the `critical-path` warning does not apply: no `read_rows`, `judge_checkout` or `clear_scratch_path` behavior changes.
11. **Docs.** All stale sites are in Scope.
12. **Input validation.** N/A: one environment variable and a URL, both hand-checked.
13. **Correct as written.** Every quoted message, the two regex forms, the retry statuses (124, 137, 128), the `--kill-after=5` command shape, the usage-row caveat and the `rebase.sh:441-442` call line and fallback text match `push.sh` at base. The Type Feature is right.
14. **Throwaway work.** ENG-284 (`rebase.py`) depends on this ticket, so the `rebase.sh` edit is not thrown away. ENG-269 and ENG-270 name the same prompt and doc files, but they edit different lines (their own ported scripts), so they can run in parallel. Expect a textual merge conflict only if the same lines are touched.
15. **Unverified assumptions.** The `timeout` exit codes, git's exit codes 128 and 1, and the `gh` credential helper are listed. The happy path is covered.
16. Not applicable at `standard`.
17. No exception clauses are added against a rule stated elsewhere.

## Notes

- The `sibling-overlap` warnings are judged benign: each sibling edits different lines of the shared files.
- The shell `[[ =~ ]]` `$` anchor rejects a trailing newline in an origin URL. Python's `re` `$` accepts one, so the implementer should use `fullmatch` for the URL patterns. The ticket's "accept and reject the same URLs" rule already covers this.

## Verdict
verdict: READY
