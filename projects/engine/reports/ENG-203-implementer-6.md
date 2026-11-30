# ENG-203 implementer report

- Ticket ENG-203, branch eng-203-lint-sibling-overlap-path-matching, tip b10fa1c5d58d3cc30bb743fdb6497c5cda9bb996
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-203-lint-sibling-overlap-path-matching (base origin/main 0c5015f; ENG-200 integrated, in base)

## Files touched
- scripts/ticket-lint.py: `FILE_EXTENSIONS` constant, `scope_files` (file-name filter, strips `./`), `shared_files` (same-file grouping), `sibling_overlap` uses them; header `sibling-overlap` paragraph updated. `scope_paths` unchanged.
- tests/acceptance/test_ticket_lint_siblings.py: 6 new tests on existing helpers (plus a `pair` helper).

## Tests
- `cd tests/acceptance && python3 -m unittest test_ticket_lint_siblings`: 12 pass (6 existing untouched, 6 new). Also test_ticket_lint_invariants, _args, _spec: 47 total pass. `python3 -m unittest discover -s bot/tests`: 113 ok (36 skipped, no discord.py). Whole acceptance suite not run (acceptance-test's).
- Invariants encoded: code-name tokens (`sys.path`, `0.3`) never pair; bare/dir/`./` forms of one file warn once, with the directory form named, in both lint directions; `a/util.py` vs `b/util.py` do not pair; bare `README.md` still warns; `<id>`, `*`, `.git`, `.md` tokens never pair; two forms plus another file give exactly 2 warnings.
- Edited pre-existing tests: none.
- Pinned outputs: none.

## Bug regression
Base 0c5015f: new tests run against base `scripts/ticket-lint.py` in the scratch: 10 subtests fail (code names pair at test_code_names_share_no_file line 118/121; bare vs dir warns nothing at the `len(out) == 1` assertion in the both-directions test; placeholder/glob/dot-only tokens pair). Command: same single-file unittest.

## Doc claims
- ticket-lint.py header: "only file names count: a token with a `/`, or a bare name ending in a known file extension, and none with `<`, `>`, `*`, or `$`" - true per `scope_files`.
- "One file named with and without its directory (`allow.sh`, `scripts/allow.sh`, `./allow.sh`) counts once; two different directories do not match." - true per `shared_files`/`scope_files`.

## Mutation checks
mutation-items.sh at b10fa1c5d58d3cc30bb743fdb6497c5cda9bb996 f7c57253aaadca20 (final tip; table built from it, an earlier run's items were re-broken after each test edit). Breaks ran in scratch `mutate-ENG-203` (task branch committed; nothing to provision, stdlib only). tree-record.sh before and after on the task checkout: clean status, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times (match).

Failing lines are in tests/acceptance/test_ticket_lint_siblings.py.

| Item | Break (scripts/ticket-lint.py) | Failing line |
|---|---|---|
| test_code_names_share_no_file, rows sys.path / 0.3, and the real-file assertion | file filter accepts any dotted token (`if name`) | 118 (both rows), 121 |
| bare+dir both-directions test (rows T-001, T-002; len assertion) | drop bare-vs-dir rule in `shared_files` | 128 (both rows) |
| same, one direction only (stated choice: both directions) | drop the `"/" not in b` half | 128 (T-002 row) |
| same, assertion naming `scripts/allow.sh` | prefer bare form in `max` key | 129 |
| same, assertions naming T-001/T-002 | message uses `{mine} and {mine}` | 130, 131 |
| leading-dot-slash test, `util.py` vs `./util.py` | bare extension rule removed (ext in set -> False) | 135 |
| same, `./a/util.py` vs `a/util.py` | keep `./` (drop strip) | 137 |
| same, different directories (rejected alternative: compare final segment alone) | final-segment equality | 139 |
| bare README test | `ext in FILE_EXTENSIONS` -> False | 144 |
| placeholder test rows `docs/<id>.md`, `src/*.py` | placeholder check off | 148 |
| row `.git` | any-dotted filter (`if name`) | 148 |
| row `.md` | drop `stem != ""` | 148 |
| two-forms-plus-another count | keep bare name beside dir form (`return found`); also no `./` strip | 156 |

Deleted as unbreakable: the `assertIn("src/util.py")`, `assertIn("README.md")` and the sorted-names assertions.

## Build, lint
No codegen or build. lint: `py_compile` of bot, scripts, tests passes; shellcheck step unaffected (no shell files changed).

## Invariant check
Merging stays gated: no PR/gh call added. Upheld.

## Unverified assumptions
None added.

## Out-of-scope findings
- A bare name that matches two different directory forms (`util.py` vs both `a/util.py` and `b/util.py` in the other Scope) yields one warning per directory form; acceptable but not specified.
- `FILE_EXTENSIONS` is a fixed set (md, sh, py, json, yml, yaml, toml, txt, cfg, ini, js, ts, html, css); other extensions bare (e.g. `Makefile.in`) are dropped.

## Verdict
verdict: needs_review
tip: b10fa1c5d58d3cc30bb743fdb6497c5cda9bb996
