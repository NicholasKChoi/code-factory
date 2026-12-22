# ENG-278 implementer report 7 (Rework 1)

- Ticket ENG-278, branch `eng-278-port-stale-body`, tip `5e4370c06a82bae7e5936c6cb84868dc72bf20c2`, base `origin/main` 0e8336a309514a54f8bae3713463d3d0242f6799.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-278-port-stale-body`.
- The prior work (report 5) stands. This pass adds one commit on top of `4c855f3`.

## Rework 1 checklist

- [x] `tests/acceptance/models/stale-body.json`: the `why` of each of the seven `impossible` `unsaved` entries is now exactly the text the review gave.
- [x] Mutation checks: the claim row for "names next.py only" is below, from a break run against the current test and model.

## Files touched

- `tests/acceptance/models/stale-body.json`: the seven `impossible` `unsaved` `why` values only.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_stale_body_model.py`: 245 pass (`py` and `sh` impls). The change is in `why` text only, which the loader does not interpret beyond requiring it.
- No code, script, prompt, or doc changed, so lint, build, and the rest of the report 5 results stand.
- Pre-existing tests edited: none this pass.
- Doc claims: the seven `why` strings, quoted by the review's fix; they are true of the model: `unsaved-idle` and `unsaved-unsaved` are the transitions that pin the logging behavior.

## Mutation checks

`mutation-items.sh` line: `at 5e4370c06a82bae7e5936c6cb84868dc72bf20c2 752c712cd68553b7` (it skipped `models/stale-body.json`, an unrecognized kind). Breaks ran in the `mutate-278` scratch (provisioned by `checkout.sh scratch` only; no dependency install is needed). `tree-record.sh` of the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, status listing empty, equal. The scratch was removed.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_merge.py:265 | `declines.py` `latest` skips lines holding `stale-body.sh`; and `prints` returns `bool(head)` (always reprints) | tests/acceptance/test_merge.py:269 |
| claim tests/acceptance/test_merge.py:265 old-name line is read like the new one | `latest` skips `.sh` lines (rejected alternative: parser keyed on the name) | tests/acceptance/test_merge.py:269 |
| tests/acceptance/test_merge.py:267 | the `.sh` row only: `latest` skips `.sh` lines | tests/acceptance/test_merge.py:269 |
| tests/acceptance/test_merge.py:269 | `prints` returns `bool(head)` | tests/acceptance/test_merge.py:269 |
| tests/acceptance/test_merge.py:270 | `prints` returns False | tests/acceptance/test_merge.py:270 |
| tests/acceptance/test_stale_body.py:172 | `check` cap removed (`4 <= n`) | tests/acceptance/test_stale_body.py:192 |
| claim tests/acceptance/test_stale_body.py:172 names the script | `USAGE` text printed with `stale-body.sh` | tests/acceptance/test_stale_body.py:193 |
| claim tests/acceptance/test_stale_body.py:172 touches nothing | a usage error creates `reports/stray.md` | tests/acceptance/test_stale_body.py:196 |
| tests/acceptance/test_stale_body.py:190 | cap removed, row `check with 100 arguments` | tests/acceptance/test_stale_body.py:192 |
| tests/acceptance/test_stale_body.py:192 | cap removed | tests/acceptance/test_stale_body.py:192 |
| tests/acceptance/test_stale_body.py:193 | `USAGE` printed with `.sh` | tests/acceptance/test_stale_body.py:193 |
| tests/acceptance/test_stale_body.py:194 | the message line printed to stdout | tests/acceptance/test_stale_body.py:194 |
| tests/acceptance/test_stale_body.py:195 | `num` failure runs `gh pr list` first | tests/acceptance/test_stale_body.py:195 |
| tests/acceptance/test_stale_body.py:196 | `num` failure creates `reports/stray.md` | tests/acceptance/test_stale_body.py:196 |
| tests/acceptance/test_stale_body.py:198 | `4 <= n <= 98` | tests/acceptance/test_stale_body.py:199 |
| tests/acceptance/test_stale_body.py:199 | `4 <= n <= 98` | tests/acceptance/test_stale_body.py:199 |
| claim tests/acceptance/test_stale_body.py:198 takes up to 99 | `4 <= n <= 98` | tests/acceptance/test_stale_body.py:199 |
| tests/acceptance/test_stale_body.py:201 | `NEEDS` drops the unsaved alternative | tests/acceptance/test_stale_body.py:205 |
| claim tests/acceptance/test_stale_body.py:201 old next name | `NEEDS` unsaved alternative requires `\(next\.py` (rejects the old name) | tests/acceptance/test_stale_body.py:205 |
| tests/acceptance/test_stale_body.py:205 | same two breaks | tests/acceptance/test_stale_body.py:205 |
| tests/acceptance/test_stale_body_model.py:151 | `unsaved-idle` pattern list gets a second pattern | tests/acceptance/test_stale_body_model.py:153 |
| claim tests/acceptance/test_stale_body_model.py:151 names next.py only | unsaved-idle pattern accepts next\.(py\|sh) (rejected alternative) | tests/acceptance/test_stale_body_model.py:156 |
| tests/acceptance/test_stale_body_model.py:153 | same | tests/acceptance/test_stale_body_model.py:153 |
| tests/acceptance/test_stale_body_model.py:155 | `unsaved-idle` pattern pins `next\.sh` | tests/acceptance/test_stale_body_model.py:155 |
| tests/acceptance/test_stale_body_model.py:156 | pattern accepts `next\.(py\|sh)` (the rejected alternative) | tests/acceptance/test_stale_body_model.py:156 |

The new claim row's break was run this pass: `stale-body.json` line 154 `next\.py exit 1` changed to `next\.(py|sh) exit 1`; `-k names_next_py_only` failed at `test_stale_body_model.py:156` (`assertFalse(re.search(patterns[0], line % "next.sh"))`).

## Codegen, build, lint

No codegen or build command. Only model JSON text changed; the model run above passes.

## Invariant check

Unchanged from report 5.

## Unverified assumptions

None added.

## Defects fixed / out-of-scope findings

- None. Out of scope, carried: `check` with a repo argument that holds no `/` raises a traceback (exit 1) in both the `.sh` and `.py`; BACKLOG candidate.

## Verdict
verdict: needs_review
tip: 5e4370c06a82bae7e5936c6cb84868dc72bf20c2
