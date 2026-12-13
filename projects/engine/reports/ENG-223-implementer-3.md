# ENG-223 implementer report 3

- Ticket: ENG-223 (board links field). Branch: eng-223-board-links-field. Base: origin/main.
- Tip: 104604a4ddce7afa1ebbad13639d040a65229133 (one commit on top of 2828c809).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-223-board-links-field
- Fresh branch (no earlier implementer pass); checkout.sh created it, so no own-commit check applied.
- Migration number: origin/main's highest was 017, so this is 018; templates/REPO.md `stateVersion` is 18.

## Files touched

- bot/board.py: `links` in FIELD_ORDER after `research`; `check_fields` validates (every token `https://`, at most 5 distinct) and returns the fields with links deduplicated in first-seen order; `add` and `set_fields` use the returned fields; docstring line for the field rule.
- bot/discord_transport.py: `render()` rewritten: prints `links:` plus one URL per line after the research line; over TEXT_MAX drops whole body lines from the end (marker `… (cut; see research)`), then whole links from the end; the old `text[:TEXT_MAX - 1]` cut is gone.
- templates/QUESTIONS.md: `links:` item-shape line after `research:`.
- templates/REPO.md: stateVersion 17 -> 18.
- migrations/018-board-links.sh: inserts the `links:` line (after `research:`, else before `thread:`, else at the block end) under the board lock; shape of 016.
- bot/tests/test_board.py: three new tests (dedupe/order/empty delete; the 5-distinct/https acceptance and refusal; CLI refusal leaves the file unchanged).
- tests/acceptance/test_render_links.py (new): five render() cases through a subprocess with a stand-in `discord` module.
- tests/acceptance/test_board_links_migration.py (new): migration cases on `BoardLockCases`.

## Tests run

- `python3 -m unittest discover -s bot/tests`: 158 run, OK, 61 skipped (the skips are the pre-existing discord.py tests; discord.py is not installed locally, as REPO.md Tooling gaps says).
- `cd tests/acceptance && python3 -m unittest test_render_links`: 5 pass.
- `cd tests/acceptance && python3 -m unittest test_board_links_migration`: 8 pass (6 own, 2 inherited lock cases).
- Also run: test_board_retro_migration, test_board_followup_migration, test_migration_check, test_pass_driver_migration (28 pass), test_allow_coverage (19 pass). Not run: the whole acceptance suite (acceptance-test's).
- Invariants encoded: links stored once in first-seen order after research; invalid link values refused by both commands with the board unchanged; render output never exceeds TEXT_MAX when the head, options and footer fit; URLs, options, footer and header are never cut; only whole body lines then whole links are shed; the migration is idempotent, lock-respecting, and never edits items or `next:`.
- Acceptance spec files added: tests/acceptance/test_render_links.py and tests/acceptance/test_board_links_migration.py. Single-file commands (cwd tests/acceptance; `commands.acceptanceSetup` is empty): `python3 -m unittest test_render_links` and `python3 -m unittest test_board_links_migration`; both pass. No skip. This is not a Bug ticket.

## Pre-existing tests edited

None. Every existing test that reads the template's item-shape block or FIELD_ORDER passed unchanged (016's test derives its expected text from the template, which now holds the links line on both sides). No existing test pinned render()'s whole-message cut.

## Doc claims

- bot/board.py module docstring: "A `links` value is up to 5 distinct space-separated https:// URLs; add and set refuse any other form, and keep a repeated URL once, in first-seen order." True by `check_fields` (the `startswith("https://")` check, the `LINKS_MAX` check, `dict.fromkeys`).
- templates/QUESTIONS.md: "links: <url> <url> ...  (optional; at most 5 https:// URLs; filers only)". Matches `check_fields`; "filers only" is the ticket's wording.
- migrations/018-board-links.sh header: checked against the script's `insert_at`, the already-present skip, `board.locked`, and the final exit line.

## Pinned outputs

None pinned from an engine.

## Mutation checks

`mutation-items.sh` at final tip: `at 104604a4ddce7afa1ebbad13639d040a65229133 670d0328454fad5f`. The first run of that script (hash d9609bd9b8fb3baa) was before I reworked two tests; every break below was run against the final test files, so the table is for the final hash.

Checks ran in the `mutate-223` scratch (made from the branch tip; the scratch tip equals the task tip). It needed no install: the tests use stdlib only, and the scratch is a full clone. `tree-record.sh` of the task checkout before the scratch (status listing empty, committed) gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; after removing the scratch it gave the same hash and the same empty listing. Breaks were applied by script, each reset with `git checkout -- .`.

Line numbers are the final files. "Own line" is the failing assertion.

### bot/tests/test_board.py (run: `python3 -m unittest discover -s bot/tests -p test_board.py`)

| item | break | own failing line |
|------|-------|------------------|
| 193 add stores deduped, first-seen order | board.py: drop `dict.fromkeys` | test_board.py:193 |
| 194 set stores deduped | `set_fields` skips `check_fields` | test_board.py:194 |
| 195 add order kind, research, links, priority, thread | FIELD_ORDER puts links after priority | test_board.py:195 |
| 196 set order kind, blocks, links, thread (not appended) | `set_fields` stores `new` unordered | test_board.py:196 |
| 198 empty `links=` deletes | `set_fields` keeps empty value for links | test_board.py:198 |
| test_links_take_five... accept five (add and set) | board.py: `>= LINKS_MAX` | test_board.py:203 |
| 205 stored value equals the five | stored links truncated to four | test_board.py:205 |
| 206/207 five distinct plus a duplicate accepted | count raw tokens instead of distinct | test_board.py:206 |
| row http://x.example | `startswith("http")` (alternative); and check removed | test_board.py:212 |
| row reports/x.md (bare path) | https check removed | test_board.py:212 |
| row https mixed with a bare path | https check removed | test_board.py:212 |
| row six distinct | limit raised to 6 | test_board.py:212 |
| 212 add refuses | add keeps dedupe but skips validation | test_board.py:212 |
| 214 set refuses | set keeps dedupe but skips validation | test_board.py:214 |
| 216 board unchanged after a refusal | `set_fields` mutates before checking | test_board.py:216 |
| test_cli_refuses... returncode 1, empty stdout | validation raises nothing | test_board.py:316 |
| 317 message names links | message says "field" instead | test_board.py:317 |
| 319 file unchanged | `update` writes the board on ValueError, with `set_fields` mutating first | test_board.py:319 |
| 321 valid value accepted, rc 0 | every links value refused | test_board.py:321 |
| Claim rows (name: "deduplicated", "first seen order", "after research") | covered by 193/194, 193 (order of first occurrence in `want`), 195/196 | as listed |
| Claim rows (name: "five distinct", "https", "nothing else") | covered by 203-207, 212, 214 | as listed |

The `set` and `add` dedupe each break at their own call: 193 (add) fails on the dedupe break; 194 fails when `set_fields` skips `check_fields` (B-set-skips-check), which I ran and which failed at test_board.py:194 among others.

### tests/acceptance/test_render_links.py (run: `python3 -m unittest test_render_links`, cwd tests/acceptance)

| item | break | own failing line |
|------|-------|------------------|
| 57 driver exit 0 | `render` raises | test_render_links.py:57 |
| 66 links line after research, URLs one per line | links printed before research | :66 |
| 67 short body shown | body not printed | :67 |
| 68 nothing cut (no marker) | always take the cut branch | :68 |
| 73 data guard: body longer than the limit | test body shortened to 3 lines | :73 |
| 74 result within TEXT_MAX | limit check made 10**6 (no cut) | :74 |
| 77 every URL whole | last URL lost | :77 |
| 79 options, footer and marker present | marker dropped / footer text changed / option text changed | :79 (each) |
| 81 some but not all body lines kept | zero body lines kept | :81 |
| 82 kept lines are a prefix of the body | tail of body kept instead | :82 |
| 83 marker right after the last kept line | marker placed first | :83 |
| 89 test 3 within limit | no cut | :89 |
| 91/92 test 3 whole lines, prefix | same breaks as 81/82 | :91, :92 |
| 93 no `links:` label without links | label always printed | :93 |
| 95 test 3 options, footer, marker | footer text changed | :95 |
| 96 no partial line (no ellipsis) | header gets an ellipsis (base-style cut) | :96 |
| 102 data guard: five URLs overflow | options narrowed to 100 | :102 |
| 103 data guard: one URL fits | options widened to 345 | :103 |
| 105 within limit after dropping links | links never dropped | :105 |
| 107 some, not all, links kept | all links dropped / links never dropped | :107 |
| 108 kept links are the first ones, whole | drop from the front | :108 |
| 109 header kept | header removed | :109 |
| 111 all five options whole | option text altered, same length | :111 |
| 112 footer kept | footer text changed | :112 |
| 117 no URL when none fits | last link always kept | :117 |
| 118 no `links:` label when all links drop | label always printed | :118 |
| 119 footer kept | footer text changed | :119 |
| Rejected alternative: the base's mid-text cut | `render` cut as `text[:TEXT_MAX - 1] + "…"` | failed at :79, :92, :107, :117 |

### tests/acceptance/test_board_links_migration.py (run: `python3 -m unittest test_board_links_migration`)

| item | break | own failing line |
|------|-------|------------------|
| 54 migrate helper rc 0 | script always exits 1 | :54 |
| 61 inserted after research | inserted before research | :61 |
| 62 message "after research" | message changed | :62 |
| 63 second run says already documented | already-present check disabled | :63 |
| 64 second run leaves file identical | skip falls through and adds again | :64 |
| 69 without research, message "before thread" | message changed | :69 |
| 71 without research, placed before thread | placed after thread | :71 |
| 76 neither: message "at the end" | message changed | :76 |
| 78 neither: placed at the block end | placed one line early | :78 |
| 89 files with the field or no block byte-identical | check disabled; shape found inside an item | :89 |
| 90 "current: links already documented" | message changed | :90 |
| 91 "shapeless: no item-shape block" | message changed | :91 |
| 94 no projects message | message changed | :94 |
| 100 template version at least the migration's | template set to 17 | :100 |
| 105 older version is behind (rc 1) | state-version.sh returns 0 | :105 |
| 106 migration listed as optional | header says `required: yes` | :106 |

The lock cases (inherited from `BoardLockCases`) failed under the always-exit-1 and before-research breaks; they are not new items.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint: ran its parts by hand because the command has nested quotes: `bash -n` on scripts and migrations (clean), `python3 -m py_compile bot/*.py scripts/*.py tests/acceptance/*.py` (clean), `shellcheck -S warning migrations/018-board-links.sh` (clean), `python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py` (19 OK), `bash scripts/migration-check.sh` (exit 0).
- `commands.unit`: 158 run, OK, 61 skipped (no discord.py).
- Not run: the whole acceptance suite.

## Invariant check

- State upgrades are never skipped: template line, stateVersion bump, and migration 018 ship together; migration-check passes.
- No owner answer is lost: no change to the sync, answer, or delete paths. `add` and `set` still write under the lock and the migration holds the same lock; the lock cases pass.
- Rules agree across agents: no agent, command, or pipeline file was edited. Filer prose for `links` is out of scope per the ticket, so no filer yet writes the field.

## Unverified assumptions added

None; the ticket's Discord rendering assumption stands (the tests only render text).

## Defects fixed in code this ticket adds

None found beyond the mutation-driven test changes (the Q7 ordering assertion and the duplicate-in-five row were added so the set path is checked on its own).

## Notes

- A bad `links` value exits 1 with the message on stderr, as the existing `followup` check does (the CLI maps ValueError to exit 1).
- If header, options, footer and the research line alone exceed TEXT_MAX with every link dropped, `render()` returns the text over the limit; the ticket forbids cutting those lines, and the 100-character margin to Discord's 2000 limit absorbs normal cases.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 104604a4ddce7afa1ebbad13639d040a65229133
