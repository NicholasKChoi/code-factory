# ENG-162 implementer report 9 (Rework 2)

- Branch `eng-162-mutation-items-script`, tip `5ac258559de69060eab909b9aaa4700c294c1694`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-162-mutation-items-script`.
- `checkout.sh task` was not re-run (existing checkout, no `origin/<branch>` ref, own-commit check skipped). All 3 Rework 2 boxes ticked.

## Files touched
- `scripts/mutation-items.sh`: `Lang` gains an `escaped` field, a per-language escape set (js: backtick, `"`, `'`; py: `"""`, `'''`, `"`, `'`; go: `"`, `'`; sh: `"`, `'`, backtick). `scan()` tests the open quote against `spec.escaped`; the global `ESCAPED` is removed.
- `tests/acceptance/test_mutation_items.py`: new `RECOGNIZED` row "js escaped backtick in template literal" (`s.test.ts`, expects `[(4, "assertion")]`).

## Tests
- `cd tests/acceptance && python3 -m unittest test_mutation_items test_allow_coverage`: 30 OK. `commands.unit`: 113 OK (36 skipped). Lint (bash -n, py_compile, shellcheck if present): no errors.
- Single-spec command: `timeout 300 python3 -m unittest test_mutation_items` (11 tests, run via the combined command above).

## Mutation checks (ran in scratch `mutate-ENG-162`)
| Item | Break | Failing assertion |
|---|---|---|
| test_mutation_items.py:81 row "js escaped backtick in template literal" (and the `:122` assertion for it) | `scripts/mutation-items.sh` js `escaped` `{"`", '"', "'"}` -> `{'"', "'"}` (backtick removed) | `test_mutation_items.py:124` subTest language='js escaped backtick in template literal': `['s.test.ts:2 assertion expect(1);'] != ['s.test.ts:4 assertion expect(2);']` |

- No other subTest failed under that break. Reset: `git checkout -- scripts/mutation-items.sh`, `git diff --exit-code` clean; scratch removed.
- `tree-record.sh` on the task checkout before and after: empty status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. They match. No provisioning needed (stdlib python3 and git).
- Earlier items' rows are unchanged from `ENG-162-implementer-7.md`; the new commit changes no other behavior.

## Doc claims
None added or changed.

## Invariant check
Rules agree across agents, merging stays gated, and plugin paths stay portable: upheld (no prompt edits).

## Unverified assumptions added
None.

## Out-of-scope findings
Carried over from report 7: Go raw strings and shell heredoc bodies are not tracked; no acceptance case for the `no merge-base` exit 1.

## Status
needs_review
