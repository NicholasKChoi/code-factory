# ENG-316 implementer 7 (text-only rework 1)

Ticket ENG-316, branch `eng-316-simplify-rebases-independent-members`, tip `9fd519fcf281b6d42e0dd3c46aa3f0e4201539d2`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-316-simplify-rebases-independent-members`.

`checkout.py task` reused the checkout at the unchanged tip `93394beb`. The checkout held no `origin/<branch>` ref before the call, so the own-commit check was skipped.

## Files touched

- `agents/simplify.md`: Inputs sentence replaced with the exact text from the Required fixes item.
- Ticket Rework 1 checklist item ticked.

## Doc claims

- `agents/simplify.md:15-17`: "followed by one trailing field `base=<lower branch>` when the member depends on a lower member given in this prompt, the last such one bottom-up (a member with no base has only the three fields)." This is true because of `scripts/gate.py:336-340`, which draws the base only from `in_brief[:i]` and takes `base[-1]`.

## Tests

No test or code changed. I ran `test_load_budget.py` (8 OK) and `test_allow_coverage.py` (20 OK). Acceptance and lint results in the previous report stand, since no script or test changed.

## Mutation checks

No test file changed in this pass, so the table in `ENG-316-implementer-5.md` (`at 93394beb88e7bb754821f528fb991236257fe18e 4b8aa88e3326ceef`) still holds. I ran no new breaks. The table below repeats it.

| item | break | alternative | failing assertion |
|---|---|---|---|
| tests/acceptance/test_gate.py:122 | gate.py: drop the base suffix (`""`, the base's output) | none | test_gate.py:122 |
| tests/acceptance/test_gate.py:125 | gate.py: base = member directly below (`in_brief[max(i-1,0):i]`) | rejected alternative: "the member directly below" | test_gate.py:129 |
| claim test_gate.py:125 independent members carry no base | same break | same | test_gate.py:129 |
| tests/acceptance/test_gate.py:132 | same "directly below" break | same | test_gate.py:137 |
| claim test_gate.py:132 the middle member has no base | same break | same | test_gate.py:137 |
| claim test_gate.py:132 the top's base is the bottom | drop the suffix | none | test_gate.py:137 |
| tests/acceptance/test_gate.py:137 | drop the suffix | none | test_gate.py:137 |
| tests/acceptance/test_gate.py:141 | `base[-1]` -> `base[0]` | first dependency instead of last | test_gate.py:146 |
| tests/acceptance/test_gate.py:146 | same | same | test_gate.py:146 |
| claim test_gate.py:141 the last dependency wins | same | same | test_gate.py:146 |
| (not listed) test_gate.py:202 failing batch-risk row | drop the suffix | none | test_gate.py:202 |
| (not listed) test_gate.py:232 relaunch eng-2 has no base | candidate bases drawn from all members | dependency outside the brief named | test_gate.py:232 |

These checks ran in scratch `mutate-ENG-316` in the earlier pass. `tree-record.py` on the task checkout before and after gave an empty status listing and hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. The scratch needed no provisioning.

## Others

- Invariant check: Rules agree across agents holds. Inputs now matches the `gate.py` header and the code.
- Unverified assumptions added: none. Defects fixed: none beyond the fix. Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: 9fd519fcf281b6d42e0dd3c46aa3f0e4201539d2
