# ENG-307 ticket report (3): re-spec 1

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-307-drive-loop-model.md`

## Summary

"Add the total state-machine model and model test for drive-loop.sh". Component scripts, Chore, Risk standard, Depends on ENG-264, ENG-266, ENG-267 (all integrated). Size is about 20 lines of harness code: a path hook in `tests/acceptance/modelcheck.py`. The rest is test-only: `models/drive-loop.json`, `test_drive_loop_model.py`, a stub helper module, and a `test_modelcheck.py` case. The criteria cover:
- model load and pass on the live `.sh`, and exit coverage
- per-case transitions, with observable mutation outcomes
- install-incomplete at start for every file of the plugin check
- the `plugin-updated` end, with and without the lease wait
- the path hook for both impls
- the `gh` guard, isolation of the per-test copy, extension-neutral patterns, teardown, and the single run of `test_drive_loop.py`
- lint and the gates

I read the code at `origin/main` (c4a1099): `scripts/drive-loop.sh` (`plugin_files`, `plugin_missing`, the start check before `code-repo.sh`, `plugin_updated`, `lock_cmd`, the lease wait in the end path) and `tests/acceptance/modelcheck.py` (`_generate`, `_make_test`, `_run_transition`).

## Findings folded in (spec-gate 2)

1. **`set -e` claim false.** Start-missing is now its own case. Every file of the set gives exit 1, the install-incomplete log line and stderr line, no lock, no session and no request, `code-repo` included. A non-zero exit of the resolver names `plugin.py`. `plugin-updated` now covers only removal after the start check or during pass 1. Both claims are dropped: the `set -e` one and "as ENG-309 keeps it".
2. **Hard-coded set that left out `plugin.py`.** The set is now a rule: `plugin_files` of the `.sh` under test, plus `lock` and the guards in `plugin_resolved`. A table test reads `plugin_files` from the live script, so a port that edits the array is covered.
3. **Path override assumed but missing.** Scope item 4 states that at the base the path is resolved before the builder runs. It adds a hook with a fixed contract: it is called after the builder and the `is_` check and before the run, it gets the impl and the default path, it returns the path to run, and the default returns the path unchanged. The `{script}` check uses the basename of the path that ran. Both impls are covered, and there is a `test_modelcheck.py` case. The module docstring is updated. I removed this from Unverified assumptions.
4. **Unobservable input-set criterion.** Dropped. The exit-coverage half stays.
5. **Mutation record criterion.** Rewritten as the outcome: removing each named behavior makes a model transition fail.
6. **Lease for `lock` / `plugin.py`.** The input sets `CODE_FACTORY_LOCK_LEASE` to a small positive integer. The expected end is the request written after the lease, the flock free and the manager lock acquirable. When a guard is removed, the request is written at once with both locks free.
7. **Port tickets that land first.** Scope item 8: each port keeps the model test passing on its own branch, since CI runs it. The ports leave `origin.commit` alone while the `.sh` is live; ENG-309 resets it. No Depends-on was added.

## Diagrams

None required: a single-component change that only tests the loop.

## Open questions

none

## Overlap and lint warnings

`ticket-lint.py` printed no errors. Two errors from the first run are fixed: Invariants were triggered by the directory names in the search sentence, and the new test file was named as a path. These `sibling-overlap` warnings stand:
- **`scripts/drive-loop.sh`** (ENG-269, 270, 271, 289, 290, 291, 292, 293): ENG-307 does not change the file. Those tickets edit it and keep the model passing (Scope item 8).
- **`tests/acceptance/test_drive_loop.py`** (the same tickets): ENG-307 moves only the stub definitions into a helper module. Their edits touch runner paths and assertion text. Whichever lands second rebases a small textual conflict, so I added no serialization. Spec-gate 2 also says to add Depends-on only if the owner wants serialization.
- **`tests/acceptance/modelcheck.py`** (ENG-280) and **`tests/acceptance/test_modelcheck.py`** (ENG-278, 301): those tickets only use `ModelCase` or run the missing-model check. No open ticket edits either file.
- **`origin/main`, `plugin.py`, `scripts/plugin.py`, `README.md`, `CLAUDE.md`**: string matches. ENG-307 edits none of them.

For the manager: spec-gate asked for a check of ENG-309 against finding 1. ENG-309 does not repeat the `set -e` claim. Its Scope item on the `plugin-updated` check does two things wrong:
- its check list leaves out `plugin.py`;
- it sends every missing file through the yield end path, with nothing for the install-incomplete stop at start.

Its next re-spec should take both points from this ticket.

## Self-check (low-only items)

Skipped: Risk is standard, so spec-gate runs items 1-15 and 17. I ran the searches behind items 2, 11 and 17:
- tests pinning `ModelCase`'s path or the stubs' location: only `test_drive_loop.py`, which is covered;
- docs and comments: only the `modelcheck.py` docstring;
- rule exceptions: none.

## Sandbox note

The first `code-repo.sh` call failed in the sandbox: bwrap could not find `.claude/code-factory/.claude/settings.json`. I reran it, and the fetch, outside the sandbox.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-307-drive-loop-model.md
risk: standard
questions: 0
