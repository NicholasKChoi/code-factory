# ENG-283 spec-gate report 4

Read at `origin/main` after `git fetch`. I made no scratch checkout. ENG-269 and ENG-273 are not integrated, so I judged their end state from the ticket text. ENG-273 has a branch (`eng-273-port-graph`) but I did not read it, because the ticket only needs `script_cmd('graph') list branch status`, the same arguments as today.

## Notes

- `ticket-lint.py` reports no errors. It gives the LOC warning (the ticket's estimate says why it is one unit), a `code-search` warning on the parser criterion (a false positive: it is proven by tests that feed each parser both line forms), and `sibling-overlap` warnings for ENG-270 to ENG-280, ENG-285, ENG-286. All of the overlaps are on hub files (`commands/manage.md`, `references/common.md`, `README.md`, `gate.py`, `run-pass.py`, `allow.py` and their tests). They are rebase-level text conflicts, not design conflicts, so the tickets can run in parallel if the implementer rebases onto whichever lands first.
- All three gaps from report 2 are closed in this revision:
  - the `allow.sh` reference is gone, and `allow.py` is named as needing no edit;
  - `origin.commit` now has a test criterion;
  - a SIGTERM criterion with the handler is in Scope;
  - the criteria 2 to 5 are worded as behavior.
- TASK-GRAPH row for ENG-283 lists `ENG-264,ENG-266,ENG-268,ENG-269,ENG-273,ENG-282`. The ticket's `Depends on` also has ENG-281, which re-spec 1 added, and ENG-265. The manager should add ENG-281 to the graph row (ENG-265 is integrated and implied by ENG-266). ENG-281 depends only on 264, 266 and 268, so no cycle forms. ENG-284 already depends on both ENG-281 and ENG-283.
- Scope covers SIGINT in the handler, but the criterion tests only SIGTERM. Python's default SIGINT raises `KeyboardInterrupt`, which runs `finally`, so this is low risk. A second row for SIGINT would make the handler fully pinned.
- Item 1: the files named exist at base: `scripts/checkout.sh`, `scripts/plugin.py` with `script_cmd`, `tests/acceptance/models/checkout.json`, `test_checkout_model.py`, `test_checkout.py`, and the callers.
- Item 13: the quoted text matches the base. The `.sh` rerun text is `bash '$self' convert '$factory'`. The messages `lost a race`, `could not remove`, `kept ... (remove failed)` and `normal-shell:` exist. The stderr prefix is `checkout.sh: `, the failure line is `checkout.sh: failed: <cmd>`, and the fetch-timeout check comes before any fetch. The EXIT trap `on_exit` does `rm -rf "$tmp"` and then `cleanup_parents`. `modelcheck.json` has `origin.commit` `fc5887ba...`. The HTTPS-form comment at `checkout.sh:294` names `push.sh`, which ENG-281 changes.
- Item 11 and the test search. I grepped the base for `checkout.sh` and every site has a home in Scope:
  - prompts: `agents/*` (acceptance-test, babysitter, debugger, designer, discovery, docs, implementer, planner, rebase, research, review, simplify, spec-gate, suite, tech-lead, ticket), `commands/manage.md`, `pipelines/debug.md`, `references/common.md` and `references/manage/merge.md`;
  - scripts: `batch.py`, `gate.py`, `rebases.py`, `run-pass.py`, `rebase.sh`, and the `code-repo.sh` header;
  - tests: `test_checkout.py`, `test_checkout_model.py`, `test_task_clones_migration.py`, `test_allow.py` (line 116), `test_run_pass.py`, `test_gate.py`, and `test_fetch_wording.py` (prose only, kept);
  - `migrations/005-task-clones.sh` is frozen, as the ticket says;
  - `docs/`, `README.md`, `templates/`, `hooks/` and `.github/` name nothing;
  - `test_plugin_callers.py` stubs through `script_cmd` and is unaffected;
  - `test_rebase.py` and `test_rebases.py` have no `checkout.sh` text today, so criterion 85 adds new cases there, and the ticket lists both.
- Item 14: the `rebase.sh` call-line edits are forced by deleting the `.sh`, and ENG-284 depends on this ticket, so this is not throwaway work.
- Item 15: the Unverified assumptions field covers `os.rename` onto an empty dir, `PATH`-resolved `git`, and the callee end states.
- Item 16 (high risk): each hotspot has a failing-test criterion:
  - `read_rows` fail-closed: criterion 2;
  - merge across projects: criterion 3;
  - kind judging: criterion 4;
  - `clear_scratch_path`: criterion 5;
  - `remove_path`: criterion 6;
  - the signal and tmp cleanup: criterion 9;
  - the replay guard and the race onto an empty dir: criterion 8;
  - `convert`: criterion 12;
  - the archived `origin.commit`: criterion 1.
- Item 17: the ticket adds no rule exceptions. Items 9, 10 and 12: `On merge: none` is correct, Risk `high` is correct (`criticalPaths` symbols change), and there is no schema input.
- Size: the estimate is at the ~800 ceiling, with the reason stated. If the `.py` grows past it, the implementer should report that.

## Verdict
verdict: READY
