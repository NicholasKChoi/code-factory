# ENG-240 implementer report 7

- Ticket: ENG-240; branch `eng-240-mutation-record-check`; tip `722ab3cce0078e07302b95045cd59ec2700f5f85`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-240-mutation-record-check`

## Files touched

- `scripts/mutation-items.sh`: new `check` mode (header contract, bash arg parsing and usage exit 2, python comparison); the listing is unchanged.
- `tests/acceptance/test_mutation_items_check.py`: new, 17 cases for `check`.
- `agents/implementer.md`: item row first cell is the `file:line` alone, claim row first cell is `claim <file:line>`; run `check` against every implementer report before handoff.
- `agents/review.md`: replaces the by-eye comparison with `check` on the full range (also in delta mode), `--skip-hash` when an acceptance-test report exists, one `--skip-item` per item of a test such a report names; names the `claim <file:line>` marker.
- `commands/manage.md`: `Mutation record check` paragraph under Gate order (run `check` before review; a nonzero exit continues the implementer once).
- `docs/guide.md`: GATES row names the check mode.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_mutation_items_check.py`: 17 pass. Invariants: whole-cell item rows, claim rows never item rows, newest report by numeric `-<n>.md`, rows from every report, hash compare and `--skip-hash`, exact `--skip-item`, usage exit 2, listing mode kept for two arguments.
- `test_mutation_items.py` (pre-existing, unedited): 16 pass. `test_allow_coverage.py`, `test_load_budget.py`: pass. `commands.unit` (`python3 -m unittest discover -s bot/tests`): 160 run, OK (63 skipped, discord.py absent).
- Acceptance spec files added: `tests/acceptance/test_mutation_items_check.py`, run alone with `python3 -m unittest discover -s tests/acceptance -p test_mutation_items_check.py` (`commands.acceptanceSetup` is empty): 17 pass.
- Pre-existing tests edited: none.
- Pinned outputs: none.

## Doc claims

- `scripts/mutation-items.sh` header (check mode paragraph): states the mode, rules, output, and exits; true of the code at the lines the mutation table cites.
- `docs/guide.md`: "`mutation-items.sh check` compares the implementer's mutation record with that list and hash, printing a line per missing or empty row or stale hash" is true of `scripts/mutation-items.sh` check mode (the output also names a missing section or `at` line).
- `commands/manage.md` and `agents/*.md` sentences describe the call shape above; nothing claims more than the script does.

## Mutation checks

`at 722ab3cce0078e07302b95045cd59ec2700f5f85 e8a22f753e22bead` (the `mutation-items.sh` run at the final tip; `tree-record.sh` hash of the task checkout before and after the scratch work: `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing, equal both times).

Checks ran in the `mutate-eng240` scratch (`checkout.sh scratch ... mutate-eng240 <branch> <branch>`), each break a single-line edit reset with `git checkout -- scripts`; no provisioning was needed (stdlib only, no install, no codegen). Each break ran only the named test with `python3 -m unittest test_mutation_items_check -k <test>` from `tests/acceptance`. The scratch was recreated twice and removed after each use. Two tests were changed after the main run (a usage row deleted, one case renamed); line numbers above are the final ones.

| item | break | failing line |
|---|---|---|
| `tests/acceptance/test_mutation_items_check.py:24` | scripts/mutation-items.sh:393 `if number in kinds` -> `if False`; listing prints no items | `tests/acceptance/test_mutation_items_check.py:24` |
| `tests/acceptance/test_mutation_items_check.py:46` | scripts/mutation-items.sh:155 `if item in good:` -> `if False:` | `tests/acceptance/test_mutation_items_check.py:48` |
| `tests/acceptance/test_mutation_items_check.py:48` | scripts/mutation-items.sh:155 `if item in good:` -> `if False:` | `tests/acceptance/test_mutation_items_check.py:48` |
| `tests/acceptance/test_mutation_items_check.py:50` | scripts/mutation-items.sh:154 `for item in wanted` -> `wanted[:1]` (only the first item checked) | `tests/acceptance/test_mutation_items_check.py:54` |
| `tests/acceptance/test_mutation_items_check.py:52` | scripts/mutation-items.sh:154 `for item in wanted` -> `wanted[:1]`; subTest dropped=a.test.ts:12 prints nothing | `tests/acceptance/test_mutation_items_check.py:54` |
| `tests/acceptance/test_mutation_items_check.py:54` | scripts/mutation-items.sh:163 `sys.exit(1)` -> `sys.exit(0)` | `tests/acceptance/test_mutation_items_check.py:54` |
| `tests/acceptance/test_mutation_items_check.py:55` | scripts/mutation-items.sh:160 message `missing item row` -> `bad failing line (empty, none, or gap)` | `tests/acceptance/test_mutation_items_check.py:55` |
| `tests/acceptance/test_mutation_items_check.py:57` | scripts/mutation-items.sh:150 a two-item cell covers its first listed item | `tests/acceptance/test_mutation_items_check.py:60` |
| `tests/acceptance/test_mutation_items_check.py:60` | scripts/mutation-items.sh:150 a two-item cell covers its first listed item | `tests/acceptance/test_mutation_items_check.py:60` |
| `tests/acceptance/test_mutation_items_check.py:62` | scripts/mutation-items.sh:126 first cell with the `claim ` prefix stripped (claim row counts as item row) | `tests/acceptance/test_mutation_items_check.py:65` |
| `tests/acceptance/test_mutation_items_check.py:65` | scripts/mutation-items.sh:126 first cell with the `claim ` prefix stripped | `tests/acceptance/test_mutation_items_check.py:65` |
| `tests/acceptance/test_mutation_items_check.py:67` | scripts/mutation-items.sh:150 prefix match: `name.startswith(item)` covers the item | `tests/acceptance/test_mutation_items_check.py:72` |
| `tests/acceptance/test_mutation_items_check.py:69` | scripts/mutation-items.sh:150 prefix match; subTest only=a.test.ts:12 covers a.test.ts:1 | `tests/acceptance/test_mutation_items_check.py:72` |
| `tests/acceptance/test_mutation_items_check.py:72` | scripts/mutation-items.sh:150 prefix match: `name.startswith(item)` covers the item | `tests/acceptance/test_mutation_items_check.py:72` |
| `tests/acceptance/test_mutation_items_check.py:74` | scripts/mutation-items.sh:149 row named by any cell that is an item | `tests/acceptance/test_mutation_items_check.py:78` |
| `tests/acceptance/test_mutation_items_check.py:78` | scripts/mutation-items.sh:149 row named by any cell that is an item | `tests/acceptance/test_mutation_items_check.py:78` |
| `tests/acceptance/test_mutation_items_check.py:80` | scripts/mutation-items.sh:153 `("", "none", "gap")` -> `("", "gap")` | `tests/acceptance/test_mutation_items_check.py:86` |
| `tests/acceptance/test_mutation_items_check.py:82` | scripts/mutation-items.sh:153 tuple without "none" (subTest last='none'); without "" fails last=''; without "gap" fails last='GAP' | `tests/acceptance/test_mutation_items_check.py:86` |
| `tests/acceptance/test_mutation_items_check.py:86` | scripts/mutation-items.sh:153 `("", "none", "gap")` -> `("", "gap")` | `tests/acceptance/test_mutation_items_check.py:86` |
| `tests/acceptance/test_mutation_items_check.py:88` | scripts/mutation-items.sh:126 claim prefix stripped, and scripts/mutation-items.sh:155 bad checked before good | `tests/acceptance/test_mutation_items_check.py:91` |
| `tests/acceptance/test_mutation_items_check.py:91` | scripts/mutation-items.sh:126 claim prefix stripped, and scripts/mutation-items.sh:155 bad checked before good | `tests/acceptance/test_mutation_items_check.py:91` |
| `tests/acceptance/test_mutation_items_check.py:93` | scripts/mutation-items.sh:147 `for body in sections.values()` -> `for body in [newest]` | `tests/acceptance/test_mutation_items_check.py:97` |
| `tests/acceptance/test_mutation_items_check.py:97` | scripts/mutation-items.sh:147 `for body in sections.values()` -> `for body in [newest]` | `tests/acceptance/test_mutation_items_check.py:97` |
| `tests/acceptance/test_mutation_items_check.py:99` | scripts/mutation-items.sh:130 `sorted(reports, key=number)` -> `sorted(reports)` (lexical: -10 before -9) | `tests/acceptance/test_mutation_items_check.py:107` |
| `tests/acceptance/test_mutation_items_check.py:105` | scripts/mutation-items.sh:130 `sorted(reports, key=number)` -> `list(reports)` (first argument newest); fails order=impl-10.md and impl-9.md | `tests/acceptance/test_mutation_items_check.py:107` |
| `tests/acceptance/test_mutation_items_check.py:107` | scripts/mutation-items.sh:130 `sorted(reports, key=number)` -> `sorted(reports)` | `tests/acceptance/test_mutation_items_check.py:107` |
| `tests/acceptance/test_mutation_items_check.py:108` | scripts/mutation-items.sh:142 `elif not skip_hash and ...` -> `elif False` (stale newest hash ignored) | `tests/acceptance/test_mutation_items_check.py:112` |
| `tests/acceptance/test_mutation_items_check.py:112` | scripts/mutation-items.sh:142 `elif not skip_hash and ...` -> `elif False` | `tests/acceptance/test_mutation_items_check.py:112` |
| `tests/acceptance/test_mutation_items_check.py:113` | scripts/mutation-items.sh:143 message `stale record:` -> `old record:` | `tests/acceptance/test_mutation_items_check.py:113` |
| `tests/acceptance/test_mutation_items_check.py:114` | scripts/mutation-items.sh:143 message names `order[0]` instead of `order[-1]` | `tests/acceptance/test_mutation_items_check.py:114` |
| `tests/acceptance/test_mutation_items_check.py:116` | scripts/mutation-items.sh:142 `elif not skip_hash and ...` -> `elif False` | `tests/acceptance/test_mutation_items_check.py:119` |
| `tests/acceptance/test_mutation_items_check.py:119` | scripts/mutation-items.sh:142 `elif not skip_hash and ...` -> `elif False` | `tests/acceptance/test_mutation_items_check.py:119` |
| `tests/acceptance/test_mutation_items_check.py:120` | scripts/mutation-items.sh:143 message `the listing's is` -> `the listing is` | `tests/acceptance/test_mutation_items_check.py:120` |
| `tests/acceptance/test_mutation_items_check.py:123` | scripts/mutation-items.sh:142 `not skip_hash` dropped (the flag is ignored) | `tests/acceptance/test_mutation_items_check.py:123` |
| `tests/acceptance/test_mutation_items_check.py:125` | scripts/mutation-items.sh:139 the no-section problem not recorded | `tests/acceptance/test_mutation_items_check.py:130` |
| `tests/acceptance/test_mutation_items_check.py:128` | scripts/mutation-items.sh:139 no-section problem dropped fails missing=section; scripts/mutation-items.sh:140 `elif quoted is None` -> `elif False` fails missing=at line | `tests/acceptance/test_mutation_items_check.py:130` |
| `tests/acceptance/test_mutation_items_check.py:130` | scripts/mutation-items.sh:139 the no-section problem not recorded | `tests/acceptance/test_mutation_items_check.py:130` |
| `tests/acceptance/test_mutation_items_check.py:131` | scripts/mutation-items.sh:140 `elif quoted is None` -> `elif False` | `tests/acceptance/test_mutation_items_check.py:131` |
| `tests/acceptance/test_mutation_items_check.py:133` | scripts/mutation-items.sh:87 `if not items:` -> `if False:` | `tests/acceptance/test_mutation_items_check.py:137` |
| `tests/acceptance/test_mutation_items_check.py:137` | scripts/mutation-items.sh:87 `if not items:` -> `if False:` | `tests/acceptance/test_mutation_items_check.py:137` |
| `tests/acceptance/test_mutation_items_check.py:139` | scripts/mutation-items.sh:145 skip by prefix: `i.startswith(skip)` | `tests/acceptance/test_mutation_items_check.py:142` |
| `tests/acceptance/test_mutation_items_check.py:142` | scripts/mutation-items.sh:145 skip by prefix: `i.startswith(skip)` | `tests/acceptance/test_mutation_items_check.py:142` |
| `tests/acceptance/test_mutation_items_check.py:144` | scripts/mutation-items.sh:83 only the first `--skip-item` kept | `tests/acceptance/test_mutation_items_check.py:144` |
| `tests/acceptance/test_mutation_items_check.py:146` | scripts/mutation-items.sh:145 a skip naming no listed item skips every item | `tests/acceptance/test_mutation_items_check.py:146` |
| `tests/acceptance/test_mutation_items_check.py:148` | scripts/mutation-items.sh:69 `[[ $# -ge 3 ]]` -> `-ge 2` | `tests/acceptance/test_mutation_items_check.py:160` |
| `tests/acceptance/test_mutation_items_check.py:158` | scripts/mutation-items.sh:69 `-ge 3` -> `-ge 2` fails `no report`; scripts/mutation-items.sh:73 removed fails `report without number`; scripts/mutation-items.sh:70 removed fails `empty checkout`; scripts/mutation-items.sh:65 `-n $2` removed fails `skip-item with empty value` | `tests/acceptance/test_mutation_items_check.py:160` |
| `tests/acceptance/test_mutation_items_check.py:160` | scripts/mutation-items.sh:69 `[[ $# -ge 3 ]]` -> `-ge 2` | `tests/acceptance/test_mutation_items_check.py:160` |
| `tests/acceptance/test_mutation_items_check.py:162` | scripts/mutation-items.sh:57 `$# -ge 3` -> `$# -ge 2` (a two-argument call enters check mode) | `tests/acceptance/test_mutation_items_check.py:164` |
| `tests/acceptance/test_mutation_items_check.py:164` | scripts/mutation-items.sh:57 `$# -ge 3` -> `$# -ge 2` | `tests/acceptance/test_mutation_items_check.py:164` |
| `tests/acceptance/test_mutation_items_check.py:166` | scripts/mutation-items.sh:107 unreadable report `sys.exit(1)` -> `sys.exit(0)` | `tests/acceptance/test_mutation_items_check.py:169` |
| `tests/acceptance/test_mutation_items_check.py:169` | scripts/mutation-items.sh:107 unreadable report `sys.exit(1)` -> `sys.exit(0)` | `tests/acceptance/test_mutation_items_check.py:169` |
| `tests/acceptance/test_mutation_items_check.py:170` | scripts/mutation-items.sh:106 message `cannot read` -> `cannot open` | `tests/acceptance/test_mutation_items_check.py:170` |
| `tests/acceptance/test_mutation_items_check.py:172` | scripts/mutation-items.sh:74 `|| exit 1` -> `|| true` | `tests/acceptance/test_mutation_items_check.py:172` |
| claim tests/acceptance/test_mutation_items_check.py:46 | complete record exits 0 with empty output | scripts/mutation-items.sh:155 `if item in good:` -> `if False:` | `tests/acceptance/test_mutation_items_check.py:48` |
| claim tests/acceptance/test_mutation_items_check.py:50 | each item without a row is reported | scripts/mutation-items.sh:154 `wanted[:1]` | `tests/acceptance/test_mutation_items_check.py:54` |
| claim tests/acceptance/test_mutation_items_check.py:50 | reported by its file:line | scripts/mutation-items.sh:160 message names `bad failing line` | `tests/acceptance/test_mutation_items_check.py:55` |
| claim tests/acceptance/test_mutation_items_check.py:57 | a row naming two items is a row for neither | scripts/mutation-items.sh:150 two-item cell covers its first item | `tests/acceptance/test_mutation_items_check.py:60` |
| claim tests/acceptance/test_mutation_items_check.py:62 | a claim row is not an item row | scripts/mutation-items.sh:126 claim prefix stripped | `tests/acceptance/test_mutation_items_check.py:65` |
| claim tests/acceptance/test_mutation_items_check.py:67 | the whole cell matches, not a prefix | scripts/mutation-items.sh:150 `startswith` | `tests/acceptance/test_mutation_items_check.py:72` |
| claim tests/acceptance/test_mutation_items_check.py:74 | an item named in another cell does not cover it | scripts/mutation-items.sh:149 any cell names the row | `tests/acceptance/test_mutation_items_check.py:78` |
| claim tests/acceptance/test_mutation_items_check.py:80 | an item row without a real failing line is reported | scripts/mutation-items.sh:153 tuple without "none" | `tests/acceptance/test_mutation_items_check.py:86` |
| claim tests/acceptance/test_mutation_items_check.py:88 | a claim row with no failing line is not reported | scripts/mutation-items.sh:126 claim prefix stripped, scripts/mutation-items.sh:155 bad first | `tests/acceptance/test_mutation_items_check.py:91` |
| claim tests/acceptance/test_mutation_items_check.py:93 | rows are read from every report | scripts/mutation-items.sh:147 `[newest]` | `tests/acceptance/test_mutation_items_check.py:97` |
| claim tests/acceptance/test_mutation_items_check.py:99 | the hash comes from the highest-numbered report | scripts/mutation-items.sh:130 `sorted(reports)` | `tests/acceptance/test_mutation_items_check.py:107` |
| claim tests/acceptance/test_mutation_items_check.py:116 | a stale hash fails | scripts/mutation-items.sh:142 `elif False` | `tests/acceptance/test_mutation_items_check.py:119` |
| claim tests/acceptance/test_mutation_items_check.py:116 | unless skipped | scripts/mutation-items.sh:142 `not skip_hash` dropped | `tests/acceptance/test_mutation_items_check.py:123` |
| claim tests/acceptance/test_mutation_items_check.py:125 | no section fails | scripts/mutation-items.sh:139 problem dropped | `tests/acceptance/test_mutation_items_check.py:130` |
| claim tests/acceptance/test_mutation_items_check.py:125 | no at line fails | scripts/mutation-items.sh:140 `elif False` | `tests/acceptance/test_mutation_items_check.py:131` |
| claim tests/acceptance/test_mutation_items_check.py:133 | a listing without items needs no record | scripts/mutation-items.sh:87 `if False` | `tests/acceptance/test_mutation_items_check.py:137` |
| claim tests/acceptance/test_mutation_items_check.py:139 | skip-item drops the exact item only | scripts/mutation-items.sh:145 prefix skip | `tests/acceptance/test_mutation_items_check.py:142` |
| claim tests/acceptance/test_mutation_items_check.py:148 | usage errors exit 2 | scripts/mutation-items.sh:69 `-ge 2` | `tests/acceptance/test_mutation_items_check.py:160` |
| claim tests/acceptance/test_mutation_items_check.py:162 | two-argument call stays listing mode | scripts/mutation-items.sh:57 `-ge 2` | `tests/acceptance/test_mutation_items_check.py:164` |
| claim tests/acceptance/test_mutation_items_check.py:166 | an unreadable report exits 1 | scripts/mutation-items.sh:107 `sys.exit(0)` | `tests/acceptance/test_mutation_items_check.py:169` |
| claim tests/acceptance/test_mutation_items_check.py:166 | a listing failure exits 1 | scripts/mutation-items.sh:74 `|| true` | `tests/acceptance/test_mutation_items_check.py:172` |


## Codegen, build, lint

- codegen and build: not set in `REPO.md`. lint pieces run individually: `bash -n scripts/*.sh`, `shellcheck -S warning scripts/mutation-items.sh` clean, `py_compile tests/acceptance/*.py`, `test_allow_coverage.py` and `test_load_budget.py` pass. `migration-check.sh` was not run (no migration or template change).

## Invariant check

- Rules agree across agents: implementer.md, review.md, and manage.md all call `check` against every implementer report and name the same markers; acceptance-test.md untouched by scope.
- Merging stays gated: no merge or PR step added.
- Plugin paths stay portable: only `${CLAUDE_PLUGIN_ROOT}/scripts/...`.

## Behavior notes

- An item with rows but none with a real failing line is reported once as `bad failing line (empty, none, or gap)` instead of also as missing; an item with a good row in any report is not reported even if an older report has a bad row for it.
- A one-cell row is treated as having an empty last cell.
- `--skip-item` also removes the item's rows from the last-cell check.

## Unverified assumptions added

none

## Defects fixed in code this ticket adds or changes

none beyond development iterations.

## Out-of-scope findings

none

## Verdict
verdict: needs_review
tip: 722ab3cce0078e07302b95045cd59ec2700f5f85
