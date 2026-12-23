# ENG-286 implementer report 7

Ticket ENG-286, branch `eng-286-port-locate`, tip `bb87e866bc5a954bfb161e5e10ba66b6f1ca9b02`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-286-port-locate`. Rework 1 (text): one fix. `checkout.sh task` reused the checkout at the same tip; there was no `origin/<branch>` ref, so the own-commit check is skipped.

## Files touched
- `scripts/locate.py`: the two comment lines above `READ_STATE_DIR` replaced with the exact text from Required fixes. Rework checklist box ticked in the ticket.

## Tests
`python3 -m unittest discover -s tests/acceptance -p 'test_locate*.py'`: 87 OK. Comment-only change; no code, tests, or generated files changed, so codegen, build, and the wider suite from report 5 stand.

## Doc claims
`scripts/locate.py` comment above `READ_STATE_DIR`: "Run as a child so a config that is not a JSON object ends the script with the interpreter's own traceback from "<string>" and exit 1, as it always has; reading it in-process would change the traceback." True per the `config_invalid` and `config_list` model transitions: the child runs `python3 -c`, so the traceback names "<string>".

## Mutation checks
No test, row, or assertion changed in this pass. `mutation-items.sh` line at the new tip: `at bb87e866bc5a954bfb161e5e10ba66b6f1ca9b02 1ad52d505ae1bd55`. The content hash is the same as in report 5, so that run's breaks still stand. They ran in scratch `mutate-ENG-286`, with no provisioning needed; `tree-record.py` hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` matched before and after.

| item | break | failing line |
|---|---|---|
| tests/acceptance/test_locate.py:42 | claim: empty env var is ignored; `scripts/locate.py`: keep `CODE_FACTORY_DIR=""` as a path (`state is None` tests) | tests/acceptance/test_locate.py:44 |
| tests/acceptance/test_locate.py:44 | same break | tests/acceptance/test_locate.py:44 |
| tests/acceptance/test_locate.py:75 | claim: runs the sibling `code-repo.py`; `scripts/locate.py`: `repo = "/other"` | tests/acceptance/test_locate.py:78 |
| tests/acceptance/test_locate.py:78 | same break | tests/acceptance/test_locate.py:78 |
| tests/acceptance/test_locate.py:80 | claim: a failing `code-repo` is not success; `scripts/locate.py`: drop the returncode check | tests/acceptance/test_locate.py:83 |
| tests/acceptance/test_locate.py:83 | same break | tests/acceptance/test_locate.py:83 |
| tests/acceptance/test_locate.py:87 | claim: `script_cmd` names the `.py`; `scripts/plugin.py`: `RENAMES` maps `locate` to `loc` | tests/acceptance/test_locate.py:88 |
| tests/acceptance/test_locate.py:88 | same break | tests/acceptance/test_locate.py:88 |
| claim tests/acceptance/test_locate.py:87 | docstring names no `locate.sh`; `scripts/locate.py`: docstring starts "locate.sh prints" | tests/acceptance/test_locate.py:90 |
| tests/acceptance/test_locate.py:90 | same break | tests/acceptance/test_locate.py:90 |
| tests/acceptance/test_locate.py:96 | `scripts/locate.py`: default dir `.claude/code-factory-x` | tests/acceptance/test_locate.py:96 |
| tests/acceptance/test_locate_model.py:142 | claim: live `.sh` gone; add `scripts/locate.sh` | tests/acceptance/test_locate_model.py:143 |
| claim tests/acceptance/test_locate_model.py:142 | `.py` exists; remove `scripts/locate.py` | tests/acceptance/test_locate_model.py:144 |
| tests/acceptance/test_locate_model.py:143 | add `scripts/locate.sh` | tests/acceptance/test_locate_model.py:143 |
| tests/acceptance/test_locate_model.py:144 | remove `scripts/locate.py` | tests/acceptance/test_locate_model.py:144 |
| tests/acceptance/test_checkout.py:327 | default dir `.claude/code-factory-x` | tests/acceptance/test_checkout.py:327 |
| tests/acceptance/test_fixture.py:37 | same break | tests/acceptance/test_fixture.py:37 |
| tests/acceptance/test_allow_coverage.py:196 | `scripts/allow.py`: `("locate", "")` becomes `("locate", " *")` | tests/acceptance/test_allow_coverage.py:196 |
| tests/acceptance/test_allow_coverage.py:228 | same break | tests/acceptance/test_allow_coverage.py:228 |

## Invariant check
Unchanged from report 5; a comment edit touches none.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: bb87e866bc5a954bfb161e5e10ba66b6f1ca9b02
