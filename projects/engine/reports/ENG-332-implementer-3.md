# ENG-332 implementer report 3

- Ticket: ENG-332, branch `eng-332-board-digest-auto-fields`, tip `7e4086c0fd9dca91771c8fc6909641e8d6c7895a`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-332-board-digest-auto-fields` (base `origin/main` 880eafd5; first pass, checkout new, no own-commit check needed)
- Migration number: 025 (origin/main's highest was 024).

## Files touched

- `bot/board.py`: `DIGEST_MAX = 6`, `DIGEST_ENTRY`, `AUTO`, `check_digest`, `valid_auto`, calls in `check_fields`; `FIELD_ORDER` gets `digest`, `auto` after `criterion`; docstring field notes.
- `templates/QUESTIONS.md`: `digest:` and `auto:` lines between `criterion:` and `thread:`.
- `templates/REPO.md`: `stateVersion: 25`.
- `migrations/025-board-digest-fields.py`: new, modelled on 024 (required no, unattended yes).
- `bot/tests/test_board.py`: three new tests (digest, auto, field order).
- `tests/acceptance/test_board_digest_migration.py`: new, migration cases.
- `tests/acceptance/test_answers.py`: one pre-existing test edited (see below).

## Tests run

- `python3 -m unittest discover -s bot/tests`: 165 pass.
- `test_board_digest_migration` + `test_answers`: 23 pass.
- `python3 scripts/test-parallel.py` (whole acceptance suite): 156/160 modules passed once, under load; failures moved between runs (ci_wait, lock, drive_loop_port, drive_loop_model) and `test_lock` + `test_ci_wait_model` pass alone (148 tests). Timing flakes under `-j` load in modules this change does not touch.
- Invariants encoded: digest cap is 6 (both edges), priority only on bug/chore, repeated `d` refused by `d`, 12 lowercase hex `d`; `auto` is `off` or a real UTC minute; fields sit criterion, digest, auto, thread; migration inserts only missing lines before `thread:` (else block end), no-block and already-documented boards byte-identical, second run no-op, items and `next:` untouched, lock failure leaves that board and exits 1 while others migrate, usage exits 2, template `stateVersion` >= 025.
- No acceptance spec criterion named one; the new acceptance file runs the migration as a subprocess (single-file command: `cd tests/acceptance && python3 -m unittest test_board_digest_migration`, 9 tests pass).

## Pre-existing test edited

- `tests/acceptance/test_answers.py:test_it_gives_an_older_board_the_templates_lines_once`: `current` now has the `digest:`/`auto:` lines stripped from the template copy, because migration 024 inserts before `thread:` and the template now carries the two new lines after `criterion:`. Allowed by the ticket's Existing-tests rule (a test that pins the whole item-shape block gets the new expected value). Assertions unchanged.

## Doc claims

- `bot/board.py` docstring: "Two fields belong to the triage digest item: `digest=<d>=<tag>[/<priority>] ...`, 1 to DIGEST_MAX backlog entries (...)" and "`auto=<YYYY-MM-DDTHH:MMZ>` or `auto=off`, the auto-accept deadline." True per `check_digest`, `valid_auto`.
- `templates/QUESTIONS.md` and migration lines: "(one digest item's backlog entries; `triage.py apply` sets it)" and "(the auto-accept deadline, or off after Override; the bot only)": wording from the ticket's who-sets-it rule; no code here writes them (out of scope).
- Migration header: copied from 024 with field names changed; matches `migrate`/`main`.

## Pinned outputs

None.

## Mutation checks

`mutation-items.py` run: `at 7e4086c0fd9dca91771c8fc6909641e8d6c7895a beaa2bf207720232`

Checks ran in the `mutate-eng-332` scratch (created from the branch at the tip, removed afterwards). Provisioning: none needed (stdlib only; no install, no codegen). `tree-record.py` of the task checkout before creating the scratch and after removing it: status listing empty both times, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match). Breaks were made by a script in `/tmp/implementer-ENG-332` that edits the scratch file, runs the named test module, and restores the file.

Failing lines below are the first failing assertion on that item's own check. Breaks:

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
| bot/tests/test_board.py:260 | (auto error message keeps the field name in every break tried; assertion `assertIn("auto", ...)` is failed by: message rewritten without "auto") | bot/tests/test_board.py:260 |
| bot/tests/test_board.py:261 | `set_fields` skips `check_fields` | bot/tests/test_board.py:261 |
| bot/tests/test_board.py:263 | `set_fields` mutates before check | bot/tests/test_board.py:263 |
| bot/tests/test_board.py:265 | claims: after criterion, before thread, any insertion order | 275 |
| claim bot/tests/test_board.py:265 after criterion | order `criterion, thread, digest, auto` (digest after thread) | bot/tests/test_board.py:275 |
| claim bot/tests/test_board.py:265 before thread, digest before auto | order `criterion, auto, digest, thread` | bot/tests/test_board.py:275 |
| claim bot/tests/test_board.py:265 whatever the insertion order | `ordered` returns insertion order | bot/tests/test_board.py:275 |
| bot/tests/test_board.py:275 | as the three rows above | bot/tests/test_board.py:275 |
| tests/acceptance/test_board_digest_migration.py:52 | lock failure exits 0 | tests/acceptance/test_board_digest_migration.py:52 |
| tests/acceptance/test_board_digest_migration.py:61 | claims: equal to template, between criterion and thread | 66, 67 |
| claim tests/acceptance/test_board_digest_migration.py:61 equal to the template's lines | migration line text differs (`auto-accept` to `auto accept`) | tests/acceptance/test_board_digest_migration.py:66 |
| claim tests/acceptance/test_board_digest_migration.py:61 sit between criterion and thread | template lines moved above criterion; template gets an extra line before thread | tests/acceptance/test_board_digest_migration.py:66, :67 |
| tests/acceptance/test_board_digest_migration.py:63 | migration gets a third `auto:` line | tests/acceptance/test_board_digest_migration.py:63 |
| tests/acceptance/test_board_digest_migration.py:66 | migration line text differs | tests/acceptance/test_board_digest_migration.py:66 |
| tests/acceptance/test_board_digest_migration.py:67 | template gets an extra line before thread | tests/acceptance/test_board_digest_migration.py:67 |
| tests/acceptance/test_board_digest_migration.py:69 | claims: before thread, second run changes nothing | 73, 75 |
| claim tests/acceptance/test_board_digest_migration.py:69 before thread | migration appends at block end, not before thread (`at = end`); inserts reversed | tests/acceptance/test_board_digest_migration.py:73 |
| claim tests/acceptance/test_board_digest_migration.py:69 a second run changes nothing | already-documented branch appends a newline and rewrites | tests/acceptance/test_board_digest_migration.py:75 |
| tests/acceptance/test_board_digest_migration.py:71 | template lacks both lines (strip leaves the board equal) | tests/acceptance/test_board_digest_migration.py:71 |
| tests/acceptance/test_board_digest_migration.py:72 | insertion message lists fields in reverse | tests/acceptance/test_board_digest_migration.py:72 |
| tests/acceptance/test_board_digest_migration.py:73 | inserted lines reversed | tests/acceptance/test_board_digest_migration.py:73 |
| tests/acceptance/test_board_digest_migration.py:74 | second-run message changed | tests/acceptance/test_board_digest_migration.py:74 |
| tests/acceptance/test_board_digest_migration.py:75 | second run rewrites file | tests/acceptance/test_board_digest_migration.py:75 |
| tests/acceptance/test_board_digest_migration.py:77 | claims: only the other field | 81, 86 |
| claim tests/acceptance/test_board_digest_migration.py:77 gets only the other | always inserts both (`if ...not in have` removed) | tests/acceptance/test_board_digest_migration.py:81 |
| tests/acceptance/test_board_digest_migration.py:79 | row have=auto: insert right after `criterion:` (rejected alternative) | tests/acceptance/test_board_digest_migration.py:86 |
| tests/acceptance/test_board_digest_migration.py:81 | message constant `documented digest and auto` | tests/acceptance/test_board_digest_migration.py:81 |
| tests/acceptance/test_board_digest_migration.py:86 | insert right after `criterion:` (rows: have=auto) | tests/acceptance/test_board_digest_migration.py:86 |
| tests/acceptance/test_board_digest_migration.py:88 | claim: appended at the block's end; insert at block start | tests/acceptance/test_board_digest_migration.py:94 |
| tests/acceptance/test_board_digest_migration.py:94 | insert at block start | tests/acceptance/test_board_digest_migration.py:94 |
| tests/acceptance/test_board_digest_migration.py:95 | migration rewrites the first line too | tests/acceptance/test_board_digest_migration.py:95 |
| tests/acceptance/test_board_digest_migration.py:97 | claim: byte-identical; no-block branch appends `x` | tests/acceptance/test_board_digest_migration.py:101 |
| tests/acceptance/test_board_digest_migration.py:100 | no-block message changed | tests/acceptance/test_board_digest_migration.py:100 |
| tests/acceptance/test_board_digest_migration.py:101 | no-block branch appends a line | tests/acceptance/test_board_digest_migration.py:101 |
| tests/acceptance/test_board_digest_migration.py:103 | claims: items unchanged, next unchanged, older board parses with same render | 112, 113, 114 |
| claim tests/acceptance/test_board_digest_migration.py:103 items unchanged | migration adds `## Q9`; alters `kind: repro` | tests/acceptance/test_board_digest_migration.py:112, :113 |
| claim tests/acceptance/test_board_digest_migration.py:103 next unchanged | `next: Q1` rewritten to `next: Q9` | tests/acceptance/test_board_digest_migration.py:114 |
| claim tests/acceptance/test_board_digest_migration.py:103 same render | as items-unchanged rows | tests/acceptance/test_board_digest_migration.py:113 |
| tests/acceptance/test_board_digest_migration.py:112 | migration adds an item | tests/acceptance/test_board_digest_migration.py:112 |
| tests/acceptance/test_board_digest_migration.py:113 | migration alters an item's kind | tests/acceptance/test_board_digest_migration.py:113 |
| tests/acceptance/test_board_digest_migration.py:114 | migration rewrites `next:` | tests/acceptance/test_board_digest_migration.py:114 |
| tests/acceptance/test_board_digest_migration.py:116 | claims: blocked board left; others migrated | 124, 125, 126 |
| claim tests/acceptance/test_board_digest_migration.py:116 the blocked board is left | board migrated before the lock is taken | tests/acceptance/test_board_digest_migration.py:124 |
| claim tests/acceptance/test_board_digest_migration.py:116 others migrated | migrations run in reverse and stop at the failure; `return 1` on failure | tests/acceptance/test_board_digest_migration.py:125, :126 |
| tests/acceptance/test_board_digest_migration.py:124 | board migrated before lock | tests/acceptance/test_board_digest_migration.py:124 |
| tests/acceptance/test_board_digest_migration.py:125 | reverse order and stop at failure | tests/acceptance/test_board_digest_migration.py:125 |
| tests/acceptance/test_board_digest_migration.py:126 | `return 1` on failure (stops) | tests/acceptance/test_board_digest_migration.py:126 |
| tests/acceptance/test_board_digest_migration.py:127 | stderr message lacks the board name | tests/acceptance/test_board_digest_migration.py:127 |
| tests/acceptance/test_board_digest_migration.py:128 | migrated boards print no stdout line | tests/acceptance/test_board_digest_migration.py:128 |
| tests/acceptance/test_board_digest_migration.py:130 | claims: exit 2 on extra and on missing args | 131, 132 |
| claim tests/acceptance/test_board_digest_migration.py:130 exit 2 on wrong arguments | `len(argv) < 1` accepts extra; `len(argv) > 1` accepts none | tests/acceptance/test_board_digest_migration.py:131, :132 |
| tests/acceptance/test_board_digest_migration.py:134 | claim: stateVersion at least the number; template `stateVersion: 24` | tests/acceptance/test_board_digest_migration.py:137 |
| tests/acceptance/test_board_digest_migration.py:137 | `stateVersion: 24` | tests/acceptance/test_board_digest_migration.py:137 |

Line-number caveat for the two call lines: `:131` is `self.migrate(2, self.s.factory, "extra")` and `:132` is `self.migrate(2)`, which are statements whose inner helper assertion (`:52`) is the check.

Known equivalent mutant (not a test item): `AUTO.match` for `AUTO.fullmatch` survives because `strptime` also refuses trailing text.

## Codegen, build, lint

- codegen, build: not set.
- lint (`py_compile`, `test_allow_coverage`, `test_load_budget`, `migration-check.py`): pass at the tip (20 + 9 tests, migration-check clean).
- unit: `python3 -m unittest discover -s bot/tests`, 165 pass.

## Invariant check

- State upgrades are never skipped: template lines and `stateVersion` bump ship with migration 025.
- No owner answer is lost: `check_fields` only adds refusals for the two new field names; no existing field's handling, and no write path, changes.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds or changes

None found beyond those the mutation checks drove: uppercase hex `d` and `=bug/` rows added to the digest test after the first table showed those breaks surviving.

## Out-of-scope findings

- Whole-suite `test-parallel.py` run showed load-sensitive timing failures (ci_wait, lock, drive_loop) that pass when run alone; no code of this diff involved.

## Verdict

verdict: needs_review
tip: 7e4086c0fd9dca91771c8fc6909641e8d6c7895a
