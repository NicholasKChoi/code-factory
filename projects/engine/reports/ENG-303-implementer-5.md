# ENG-303 implementer report 5 (rework 1)

- Ticket: ENG-303, Rework 1 (review bounce).
- Branch: `eng-303-port-mutation-items`, base `origin/main` 2c1610790a35209e655113371b8a35fe4e1da1ad.
- Tip: 69fe24b99b5c2f146a459527899d2d391db05d3e (one commit on top of 69c515745e69).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-303-port-mutation-items`
- The checkout had no `origin/eng-303-port-mutation-items` ref, so no own-commit check applied; the tip was unchanged by `checkout.sh`.

## Rework checklist

- [x] `tests/acceptance/test_mutation_items_model.py:7` docstring sentence replaced with the given text (wrapped across lines at word boundaries).
- [x] `agents/implementer.md:76` and `:164`, `agents/review.md:105`: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py"` quoted; nothing else on those lines changed.
- [x] Mutation record rebuilt below at the new tip.

## Files touched

- `tests/acceptance/test_mutation_items_model.py`: docstring text only (shifts later lines by +2).
- `agents/implementer.md`, `agents/review.md`: quote the plugin-root path in three call lines.

## Tests run

- `test_mutation_items*.py` (model, port, base, check, stamp): 243 tests OK. `test_load_budget.py` OK, `test_allow_coverage.py` OK.
- No production or test logic changed, so the full suite from the first pass stands (151/151).

## Doc claims

- Model docstring: "A report's hash comes from the live script's listing of the state (the `.py` once it exists) ... its item row names `a.test.ts:1`, the one item of every state that lists one." True by `test_mutation_items_model.py` `listed_hash` (picks `.py` when present, else `.sh`, for every impl) and `ITEM = "a.test.ts:1"`.

## Mutation checks

`at 69fe24b99b5c2f146a459527899d2d391db05d3e 7dbf80743206f687`

Source: `mutation-items.py . origin/main` at that tip. Breaks ran in the `mutate-ENG-303` scratch (stdlib only; no provisioning command). `tree-record.py` of the task checkout before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. Scratch removed; each break reset with `git checkout -- <file>` and `git diff --exit-code`.

This pass changed only a docstring and prompt lines; `scripts/mutation-items.py` and the lines of `test_mutation_items_port.py` are byte-identical to the tip the first-pass breaks ran on, so those rows carry over. Re-run at this tip: the three model items, and the two new claim rows.

| item | break | failing line |
|------|-------|--------------|
| `tests/acceptance/test_mutation_items_model.py:194` | claim of the test: both `.sh` gone and `.py` present, see next two rows | `test_mutation_items_model.py:195`, `:196` |
| `tests/acceptance/test_mutation_items_model.py:195` | created `scripts/mutation-items.sh` in the scratch (re-run at this tip) | `test_mutation_items_model.py:195` |
| `tests/acceptance/test_mutation_items_model.py:196` | moved `scripts/mutation-items.py` away (re-run at this tip) | `test_mutation_items_model.py:196` |
| claim `tests/acceptance/test_mutation_items_model.py:194` `.sh` gone | scratch got a `.sh` | `test_mutation_items_model.py:195` |
| claim `tests/acceptance/test_mutation_items_model.py:194` `.py` exists | `.py` moved away | `test_mutation_items_model.py:196` |
| `tests/acceptance/test_mutation_items_port.py:41` | `main`: `sys.exit(5)` after the print | `test_mutation_items_port.py:41` |
| `tests/acceptance/test_mutation_items_port.py:42` | `print(listing(top, sha))` becomes `print(listing(top, sha) + " ")` | `test_mutation_items_port.py:42` |
| `tests/acceptance/test_mutation_items_port.py:44` | `state_hash` digest separator `b"\0"` becomes `b"\1"` | `test_mutation_items_port.py:42` |
| claim `tests/acceptance/test_mutation_items_port.py:44` the listing matches | print adds a trailing space | `test_mutation_items_port.py:42` |
| claim `tests/acceptance/test_mutation_items_port.py:44` the hash matches | digest separator changed | `test_mutation_items_port.py:42` |
| claim `tests/acceptance/test_mutation_items_port.py:44` tracked edit | `git diff` gets `--cached` | `test_mutation_items_port.py:42` (state tracked only) |
| claim `tests/acceptance/test_mutation_items_port.py:44` staged-only edit | `git diff` runs without `base` | `test_mutation_items_port.py:42` (state staged only) |
| claim `tests/acceptance/test_mutation_items_port.py:44` untracked file | untracked files skipped in `listing` | `test_mutation_items_port.py:42` (state untracked only) |
| claim `tests/acceptance/test_mutation_items_port.py:44` deleted file | marker `"deleted"` becomes `"gone"` | `test_mutation_items_port.py:42` (state deleted only) |
| claim `tests/acceptance/test_mutation_items_port.py:44` moved line | `unpaired(removed, added)` becomes `added` | `test_mutation_items_port.py:42` (state moved only) |
| claim `tests/acceptance/test_mutation_items_port.py:44` non-test change | `if language(p) is not None` becomes `if True` in `state_hash` | `test_mutation_items_port.py:42` (state non_test only) |
| `tests/acceptance/test_mutation_items_port.py:66` | the six state breaks above, one per subTest | `test_mutation_items_port.py:42` |
| `tests/acceptance/test_mutation_items_port.py:70` | `sys.exit(5)` after the print | `test_mutation_items_port.py:41` |
| `tests/acceptance/test_mutation_items_port.py:72` | the problem claims below | `test_mutation_items_port.py:41`, `:42` |
| claim `tests/acceptance/test_mutation_items_port.py:72` complete record | `quoted.group(2) != listed_hash` becomes `==` | `test_mutation_items_port.py:41` (report complete) |
| claim `tests/acceptance/test_mutation_items_port.py:72` none row | `("", "none", "gap")` becomes `("", "gap")` | `test_mutation_items_port.py:41` (report none) |
| claim `tests/acceptance/test_mutation_items_port.py:72` stale hash | `"stale record: "` becomes `"stale: "` | `test_mutation_items_port.py:42` (report stale) |
| claim `tests/acceptance/test_mutation_items_port.py:72` no item row | `"%s: missing item row"` becomes `"%s: missing row"` | `test_mutation_items_port.py:42` (report no-rows) |
| claim `tests/acceptance/test_mutation_items_port.py:72` missing at line | `no \`at <sha> <hash>\` line` text changed | `test_mutation_items_port.py:42` (report no-at) |
| claim `tests/acceptance/test_mutation_items_port.py:72` missing section | `"no ## Mutation checks section in"` text changed | `test_mutation_items_port.py:42` (report no section) |
| claim `tests/acceptance/test_mutation_items_port.py:72` unreadable report | `err.strerror` becomes `str(err)` | `test_mutation_items_port.py:42` (report unreadable) |
| `tests/acceptance/test_mutation_items_port.py:85` | the five report-row breaks above | `test_mutation_items_port.py:41`, `:42` |
| `tests/acceptance/test_mutation_items_port.py:90` | the same five breaks | `test_mutation_items_port.py:41`, `:42` |
| `tests/acceptance/test_mutation_items_port.py:92` | the two report-row breaks above (missing section, unreadable) | `test_mutation_items_port.py:42` |
| `tests/acceptance/test_mutation_items_port.py:99` | unreadable-report `sys.exit(1)` becomes `sys.exit(3)` | `test_mutation_items_port.py:41` |
| `tests/acceptance/test_mutation_items_port.py:101` | claim of the test: sibling stdlib-named modules are not imported | `test_mutation_items_port.py:109` |
| claim `tests/acceptance/test_mutation_items_port.py:101` a stdlib-named module beside the script is not imported | `del sys.path[0]` becomes `pass` in `scripts/mutation-items.py` (re-run at this tip) | `test_mutation_items_port.py:109` |
| `tests/acceptance/test_mutation_items_port.py:109` | same `del sys.path[0]` to `pass` | `test_mutation_items_port.py:109` |
| `tests/acceptance/test_mutation_items_port.py:110` | print appends `"\nx"` | `test_mutation_items_port.py:110` |
| `tests/acceptance/test_mutation_items_port.py:112` | claim of the test: a failed git is not an empty diff | `test_mutation_items_port.py:121` |
| claim `tests/acceptance/test_mutation_items_port.py:112` a failed git command is not an empty diff | `scripts/mutation-items.py:110` in `git()`: `if code:` becomes `if False:` (re-run at this tip) | `test_mutation_items_port.py:121` |
| `tests/acceptance/test_mutation_items_port.py:114` | untracked files skipped in `listing` (control run has one item, not two) | `test_mutation_items_port.py:114` |
| `tests/acceptance/test_mutation_items_port.py:121` | `if code:` becomes `if False:` in `git()` | `test_mutation_items_port.py:121` |
| `tests/acceptance/test_mutation_items_port.py:122` | message `git %s failed` becomes `git %s broke` | `test_mutation_items_port.py:122` |

Rejected-alternative break: `sorted(reports, key=number)` to `sorted(reports)` (string order) fails `test_py_check_newest_tracked_edit`.

## Codegen, build, lint

- codegen, build: not set. `py_compile` of `scripts/mutation-items.py` OK; the acceptance and load-budget runs above passed.

## Invariant check

- Rules agree across agents: the three prompt call lines now quote the path in the same form as `commands/manage.md`.
- Plugin paths stay portable, Merging stays gated: unchanged.

## Out-of-scope findings

None new. The `--skip-item --` note from report 3 stands.

## Verdict

verdict: needs_review
tip: 69fe24b99b5c2f146a459527899d2d391db05d3e
