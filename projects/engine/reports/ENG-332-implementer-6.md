# ENG-332 implementer report 6 (record fix)

- Ticket ENG-332, branch `eng-332-board-digest-auto-fields`, tip `54a546307276a4932c7cd11c2e51d79ab3199165`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-332-board-digest-auto-fields`.
- No code changed in this pass. It rewrites the mutation table so its acceptance-file rows carry the line numbers at the current tip (report 5 deleted `import shutil` at line 6, moving every later line of `tests/acceptance/test_board_digest_migration.py` up by one). Report 5 holds the rework itself; report 3 holds the files, tests and doc claims.

## Mutation checks

`mutation-items.py` run: `at 54a546307276a4932c7cd11c2e51d79ab3199165 e126ac438e25da60`

The breaks were run in the `mutate-eng-332` scratch for report 3, at tip 7e4086c0. The production code and every assertion are unchanged since, so each break and failing assertion below is that run's, with the acceptance-file line numbers moved up by one. I did not run the breaks again. The `bot/tests/test_board.py` rows are unchanged. Provisioning: none needed (stdlib only; no install, no codegen). `tree-record.py` of the task checkout, taken before creating the scratch and after removing it in report 3: status listing empty both times, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match). The same command at tip 54a5463 prints the same hash.

| item | break | failing line |
|------|-------|--------------|
| bot/tests/test_board.py:218 | test name claims: see claim rows | 225, 237 |
| claim bot/tests/test_board.py:218 one to six entries | cap 7 allowed (`len(entries) > DIGEST_MAX + 1`, board.py check_digest) | bot/tests/test_board.py:237 |
| claim bot/tests/test_board.py:218 one to six entries | cap 5 (`>= DIGEST_MAX`) | bot/tests/test_board.py:225 |
| claim bot/tests/test_board.py:218 with and without priority | drop priority `blocker` from the pattern; drop `low`; priority forbidden (`/...` required) | bot/tests/test_board.py:225 |
| claim bot/tests/test_board.py:218 priority only on bug and chore | `not in ("bug","chore")` replaced by `== "docs"` (rejected alternative: only docs refused) | bot/tests/test_board.py:237 |
| bot/tests/test_board.py:224 | per value: drop tag docs / bug / debug / milestone / drop / chore, drop priority blocker / low, cap 5, priority forbidden | bot/tests/test_board.py:225 |
| bot/tests/test_board.py:226 | `add` stores `digest` upper-cased (check_fields) | bot/tests/test_board.py:226 |
| bot/tests/test_board.py:228 | `set_fields` stores `digest` upper-cased (`new[k] = v.upper()`) | bot/tests/test_board.py:228 |
| bot/tests/test_board.py:236 | per value: cap 7 (7 entries); tag `feature` allowed; `/urgent` allowed; tags case-insensitive (`=BUG`); priority check off (`docs/low`, `debug/low`, `milestone/high`, `drop/low`); tag optional (bare `d`); `:` allowed; d length 11-13 (short, long); uppercase hex d (`ABCDEF012345=bug`); repeat check off (two repeated-d rows); split on any whitespace (double space); comma separator; empty priority allowed (`=bug/`) | bot/tests/test_board.py:237 |
| bot/tests/test_board.py:237 | digest check removed (`if False`) | bot/tests/test_board.py:237 |
| bot/tests/test_board.py:239 | entry error message lacks "digest" | bot/tests/test_board.py:239 |
| bot/tests/test_board.py:240 | `set_fields` skips `check_fields` | bot/tests/test_board.py:240 |
| bot/tests/test_board.py:242 | `set_fields` mutates before check; `add` appends an item before check | bot/tests/test_board.py:242 |
| bot/tests/test_board.py:244 | empty digest kept on set (`elif k != "digest"`) | bot/tests/test_board.py:244 |
| claim bot/tests/test_board.py:218 repeated d by d, not by tag | repeat detected by whole entry (`entry in seen`), rejected alternative | bot/tests/test_board.py:237 |
| bot/tests/test_board.py:246 | claims: off, real date, UTC minute, see rows below | 250, 258 |
| claim bot/tests/test_board.py:246 off | `off` rejected | bot/tests/test_board.py:250 |
| claim bot/tests/test_board.py:246 real date | strptime removed (regex only, rejected alternative): 02-30, 02-29 non-leap, 24:00, 10:60, month 13 | bot/tests/test_board.py:258 |
| claim bot/tests/test_board.py:246 UTC minute | Z optional; seconds allowed; regex off | bot/tests/test_board.py:258 |
| bot/tests/test_board.py:249 | per value: `off` rejected; rejects Feb 29 (`2028-02-29T23:59Z`); rejects 23:59; rejects midnight (`2027-01-01T00:00Z`); rejects minute 00 (`2027-02-28T10:00Z`) | bot/tests/test_board.py:250 |
| bot/tests/test_board.py:251 | `set_fields` stores `auto` upper-cased | bot/tests/test_board.py:251 |
| bot/tests/test_board.py:252 | `parse` drops a trailing `Z` | bot/tests/test_board.py:252 |
| bot/tests/test_board.py:257 | per value: Z optional (no `Z`); seconds allowed; space separator; one-digit month; `off ` (strip); any alpha text (`OFF`, `never`); strptime off (date/time rows); unicode digits (ASCII flag dropped); check off | bot/tests/test_board.py:258 |
| bot/tests/test_board.py:258 | auto check removed | bot/tests/test_board.py:258 |
| bot/tests/test_board.py:260 | auto error message rewritten without "auto" | bot/tests/test_board.py:260 |
| bot/tests/test_board.py:261 | `set_fields` skips `check_fields` | bot/tests/test_board.py:261 |
| bot/tests/test_board.py:263 | `set_fields` mutates before check | bot/tests/test_board.py:263 |
| bot/tests/test_board.py:265 | claims: after criterion, before thread, any insertion order | 275 |
| claim bot/tests/test_board.py:265 after criterion | order `criterion, thread, digest, auto` (digest after thread) | bot/tests/test_board.py:275 |
| claim bot/tests/test_board.py:265 before thread, digest before auto | order `criterion, auto, digest, thread` | bot/tests/test_board.py:275 |
| claim bot/tests/test_board.py:265 whatever the insertion order | `ordered` returns insertion order | bot/tests/test_board.py:275 |
| bot/tests/test_board.py:275 | as the three rows above | bot/tests/test_board.py:275 |
| tests/acceptance/test_board_digest_migration.py:51 | lock failure exits 0 | tests/acceptance/test_board_digest_migration.py:51 |
| tests/acceptance/test_board_digest_migration.py:60 | claims: equal to template, between criterion and thread | 65, 66 |
| claim tests/acceptance/test_board_digest_migration.py:60 equal to the template's lines | migration line text differs (`auto-accept` to `auto accept`) | tests/acceptance/test_board_digest_migration.py:65 |
| claim tests/acceptance/test_board_digest_migration.py:60 sit between criterion and thread | template lines moved above criterion; template gets an extra line before thread | tests/acceptance/test_board_digest_migration.py:65, :66 |
| tests/acceptance/test_board_digest_migration.py:62 | migration gets a third `auto:` line | tests/acceptance/test_board_digest_migration.py:62 |
| tests/acceptance/test_board_digest_migration.py:65 | migration line text differs | tests/acceptance/test_board_digest_migration.py:65 |
| tests/acceptance/test_board_digest_migration.py:66 | template gets an extra line before thread | tests/acceptance/test_board_digest_migration.py:66 |
| tests/acceptance/test_board_digest_migration.py:68 | claims: before thread, second run changes nothing | 72, 74 |
| claim tests/acceptance/test_board_digest_migration.py:68 before thread | migration appends at block end, not before thread (`at = end`); inserts reversed | tests/acceptance/test_board_digest_migration.py:72 |
| claim tests/acceptance/test_board_digest_migration.py:68 a second run changes nothing | already-documented branch appends a newline and rewrites | tests/acceptance/test_board_digest_migration.py:74 |
| tests/acceptance/test_board_digest_migration.py:70 | template lacks both lines (strip leaves the board equal) | tests/acceptance/test_board_digest_migration.py:70 |
| tests/acceptance/test_board_digest_migration.py:71 | insertion message lists fields in reverse | tests/acceptance/test_board_digest_migration.py:71 |
| tests/acceptance/test_board_digest_migration.py:72 | inserted lines reversed | tests/acceptance/test_board_digest_migration.py:72 |
| tests/acceptance/test_board_digest_migration.py:73 | second-run message changed | tests/acceptance/test_board_digest_migration.py:73 |
| tests/acceptance/test_board_digest_migration.py:74 | second run rewrites file | tests/acceptance/test_board_digest_migration.py:74 |
| tests/acceptance/test_board_digest_migration.py:76 | claims: only the other field | 80, 85 |
| claim tests/acceptance/test_board_digest_migration.py:76 gets only the other | always inserts both (`if ...not in have` removed) | tests/acceptance/test_board_digest_migration.py:80 |
| tests/acceptance/test_board_digest_migration.py:78 | row have=auto: insert right after `criterion:` (rejected alternative) | tests/acceptance/test_board_digest_migration.py:85 |
| tests/acceptance/test_board_digest_migration.py:80 | message constant `documented digest and auto` | tests/acceptance/test_board_digest_migration.py:80 |
| tests/acceptance/test_board_digest_migration.py:85 | insert right after `criterion:` (rows: have=auto) | tests/acceptance/test_board_digest_migration.py:85 |
| tests/acceptance/test_board_digest_migration.py:87 | claim: appended at the block's end; insert at block start | tests/acceptance/test_board_digest_migration.py:93 |
| tests/acceptance/test_board_digest_migration.py:93 | insert at block start | tests/acceptance/test_board_digest_migration.py:93 |
| tests/acceptance/test_board_digest_migration.py:94 | migration rewrites the first line too | tests/acceptance/test_board_digest_migration.py:94 |
| tests/acceptance/test_board_digest_migration.py:96 | claim: byte-identical; no-block branch appends `x` | tests/acceptance/test_board_digest_migration.py:100 |
| tests/acceptance/test_board_digest_migration.py:99 | no-block message changed | tests/acceptance/test_board_digest_migration.py:99 |
| tests/acceptance/test_board_digest_migration.py:100 | no-block branch appends a line | tests/acceptance/test_board_digest_migration.py:100 |
| tests/acceptance/test_board_digest_migration.py:102 | claims: items unchanged, next unchanged, older board parses with same render | 111, 112, 113 |
| claim tests/acceptance/test_board_digest_migration.py:102 items unchanged | migration adds `## Q9`; alters `kind: repro` | tests/acceptance/test_board_digest_migration.py:111, :112 |
| claim tests/acceptance/test_board_digest_migration.py:102 next unchanged | `next: Q1` rewritten to `next: Q9` | tests/acceptance/test_board_digest_migration.py:113 |
| claim tests/acceptance/test_board_digest_migration.py:102 same render | as items-unchanged rows | tests/acceptance/test_board_digest_migration.py:112 |
| tests/acceptance/test_board_digest_migration.py:111 | migration adds an item | tests/acceptance/test_board_digest_migration.py:111 |
| tests/acceptance/test_board_digest_migration.py:112 | migration alters an item's kind | tests/acceptance/test_board_digest_migration.py:112 |
| tests/acceptance/test_board_digest_migration.py:113 | migration rewrites `next:` | tests/acceptance/test_board_digest_migration.py:113 |
| tests/acceptance/test_board_digest_migration.py:115 | claims: blocked board left; others migrated | 123, 124, 125 |
| claim tests/acceptance/test_board_digest_migration.py:115 the blocked board is left | board migrated before the lock is taken | tests/acceptance/test_board_digest_migration.py:123 |
| claim tests/acceptance/test_board_digest_migration.py:115 others migrated | migrations run in reverse and stop at the failure; `return 1` on failure | tests/acceptance/test_board_digest_migration.py:124, :125 |
| tests/acceptance/test_board_digest_migration.py:123 | board migrated before lock | tests/acceptance/test_board_digest_migration.py:123 |
| tests/acceptance/test_board_digest_migration.py:124 | reverse order and stop at failure | tests/acceptance/test_board_digest_migration.py:124 |
| tests/acceptance/test_board_digest_migration.py:125 | `return 1` on failure (stops) | tests/acceptance/test_board_digest_migration.py:125 |
| tests/acceptance/test_board_digest_migration.py:126 | stderr message lacks the board name | tests/acceptance/test_board_digest_migration.py:126 |
| tests/acceptance/test_board_digest_migration.py:127 | migrated boards print no stdout line | tests/acceptance/test_board_digest_migration.py:127 |
| tests/acceptance/test_board_digest_migration.py:129 | claims: exit 2 on extra and on missing args | 130, 131 |
| claim tests/acceptance/test_board_digest_migration.py:129 exit 2 on wrong arguments | `len(argv) < 1` accepts extra; `len(argv) > 1` accepts none | tests/acceptance/test_board_digest_migration.py:51 |
| tests/acceptance/test_board_digest_migration.py:133 | claim: stateVersion at least the number; template `stateVersion: 24` | tests/acceptance/test_board_digest_migration.py:136 |
| tests/acceptance/test_board_digest_migration.py:136 | `stateVersion: 24` | tests/acceptance/test_board_digest_migration.py:136 |

Line-number caveat for the two wrong-arguments rows: the calls are `self.migrate(2, self.s.factory, "extra")` at :130 and `self.migrate(2)` at :131. They fail through the helper's assertion at :51.

Known equivalent mutant (not a test item): `AUTO.match` for `AUTO.fullmatch` survives because `strptime` also refuses trailing text.

## Verdict

verdict: needs_review
tip: 54a546307276a4932c7cd11c2e51d79ab3199165
