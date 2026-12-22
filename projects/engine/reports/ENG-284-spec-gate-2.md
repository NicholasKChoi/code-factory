# ENG-284 spec-gate report 2

I read `rebase.sh`, `plugin.py`, `rebases.py` and the tests that name the script at `origin/main`. ENG-273, 281 and 283 have no branches yet, so I did not read the callee ports. I made no scratch checkout.

`ticket-lint` exits 1 with two path errors:
- `rebase.py` at ticket lines 42 and 44 is flagged as not existing.
- `scripts/rebase.py` at line 44 is flagged the same way.

The lint also warns that the LOC estimate is 420. The estimate gives the one-unit reason, so item 6 is met. It adds about 110 sibling-overlap warnings on the shared hub files `manage.md`, `upgrade.md`, `init.md`, `README.md`, `prs.md` and `test_allow_coverage.py`. The design's port-conflict rule (M7.md line 210) answers these: conflicts are mechanical and get no `dependsOn`.

## Notes

- The Depends-on tickets ENG-273, 281 and 283 are draft or ready, not integrated. The "read at the PR base" instruction is correct, and the implementer must wait for them.
- Risk `high` is right: `rebase` force-pushes.
- The base `rebase.sh` has a `using the last-fetched refs` check on checkout's scratch output, and it parses the `created <dir> <sha>` line. ENG-283 keeps both, so this is consistent.
- The criteria cover these hotspots with a failing test: push before the full stack check, a bare `--force`, a lease without the expected value, a conflicted child pushed, and a skipped scratch removal.
- The signal criterion names only SIGTERM, but Scope also says SIGINT takes the same path. Add SIGINT as a second row.

## Spec gaps

- Scope item 2 (exit paths) and Acceptance criteria - Scope requires "an unexpected exception exits 1 through the same cleanup, never with a traceback" and "an unexpected status of `merge-base --is-ancestor`, `rev-list --count`, or `rev-parse` is a failure, never 'no'". Neither the model list in item 1 nor any criterion has a transition or test for these. They are the most damaging places for a port to get wrong, because a status such as 128 read as "not an ancestor" turns a broken repo into exit 4 or a wrong push decision. The implementer would guess whether to test them. Proposed fix: add model transitions and criteria. (a) A git status other than 0 or 1 from `merge-base --is-ancestor`, and a failing `rev-list` or `rev-parse`, give exit 1 with `failed <child>: ...` and no push. (b) An injected unexpected failure after the scratch exists exits 1 with no traceback, the scratch removed, and the `action:` line last. Each needs a test that fails when the status is read as "no".
- Acceptance criteria 94 - "no file outside `migrations/` names `rebase.sh` except where a test pins the old-form parser" is a search over code, and it contradicts the end state Scope requires. After the port these files still name `rebase.sh`: the model's `origin.path` (`scripts/rebase.sh`); the model test and docstring-compare test, which read the base text from `old_scripts`; and the `rebases.py` regex that accepts the `.sh` form of the head-record line. Proposed fix: limit the criterion to the doc and prompt files in the Scope item 3 list (review-confirmed text). Drop the repo-wide "no file names" search, and rely on `test_rebases.py` (stub renamed) and `test_allow_coverage.py` for the code.
- Scope item 1 (model) and Acceptance criteria 92 - the model test must pass on both the `sh` impl (the base's `rebase.sh`) and the `py` impl. Scope item 2 requires `rebase.py` to name the callees by their `.py` form, "whatever the base `rebase.sh` printed". The `stop` cause rows (`checkout... scratch`, `graph... list`, `push... exited non-zero`, `checkout... remove ... failed`) would then differ between the two impls. The ticket does not say how the model pins them, so an implementer would guess an exact string and one impl would fail. Proposed fix: the model rows that carry a callee name match the name by a regex accepting the `.sh` and `.py` forms. Criterion 92 then holds for the `py` impl only, through a test of `rebase.py`'s output. [mechanical]
- Scope items 3 and 4 (ticket lines 42 and 44) - `rebase.py` and `scripts/rebase.py` are named without saying they are the new file from item 2, and the lint reports them as missing at `origin/main`. Proposed fix: at those mentions add "(new, item 2)", or reword so the line names the file as created by this ticket. [mechanical]
- Acceptance criteria 91 - the signal criterion covers SIGTERM only, but Scope item 2 and the model item say SIGINT and SIGTERM both end the run with exit 1 through the same cleanup and `action:` line. Proposed fix: make the criterion a two-row table (SIGINT, SIGTERM) with the same observable outcome. [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 5 owner=0 mechanical=3
