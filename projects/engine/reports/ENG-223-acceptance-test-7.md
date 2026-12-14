# ENG-223 acceptance-test 7

Branch eng-223-board-links-field, base main, risk standard. Input tip 941626c0; tip after my commit 303e3d25adca78bd9bd20095a554bbb8148d899d.

## Tests written

The diff already adds `tests/acceptance/test_render_links.py` (5 cases: render criteria 4-7) and `tests/acceptance/test_board_links_migration.py` (migration criteria 8-9). I wrote nothing for those. The uncovered surface was the `board.py add` and `set` CLI boundary, which only had a unit-level CLI test. I added `tests/acceptance/test_board_links_cli.py` (3 tests, CLI subprocess against a copy of templates/QUESTIONS.md):

- test_add_and_set_store_a_repeated_url_once_in_first_seen_order: criterion 2, dedupe and order on both `add` and `set`, from an unsorted input with a repeat.
- test_links_sit_right_after_research_and_an_empty_set_removes_them: criterion 3 field order, and `set links=` deletes the field.
- test_five_distinct_urls_are_accepted_and_a_sixth_or_non_https_value_is_refused_unchanged: criterion 1. It covers 5 URLs accepted, 5 plus a repeat accepted (distinct count), and four refused values: `http://`, a bare path, a mixed value (a valid URL plus a bare path), and 6 distinct. Each is refused by both `add` and `set` with exit 1, a `links` message on stderr, empty stdout and the board unchanged.

## Run

I ran everything in one `run.sh` call (`commands.acceptanceSetup` is empty). All passed:

- test_board_links_cli.py: 3 of 3.
- test_board_links_migration.py: 8 of 8 (includes the inherited BoardLockCases).
- test_render_links.py: 5 of 5.
- The existing test_board_followup_cli.py and test_board_followup_migration.py: 12 of 12.
- Lint pieces for my file: py_compile, `bash -n` on the migration, test_allow_coverage (19 OK).

I did not run `commands.lint` as a whole. Commit: 303e3d25.

## Skipped tests

None.

## Mutation checks

The checks ran in scratch `mutate-ENG-223` (`checkout.sh scratch`), with my file copied in and committed there. No provisioning was needed (stdlib only). Each break was reset with `git checkout -- bot/board.py` and `git diff --exit-code` was clean. The scratch was then removed.

| Break (bot/board.py) | Item | Failed at |
|---|---|---|
| check_fields dedupe uses `sorted(...)` instead of first-seen order (rejected alternative) | dedupe test, add | :43 |
| `set_fields` ignores `check_fields`' return (about :244) | dedupe test, set | :46 |
| `set_fields` ignores the return; the five-URL repeat case stores the raw value | five test, 5 plus repeat accepted | :60 |
| `add` ignores the return (about :218) | dedupe test, add | :43 |
| check only the first token (`urls[:1]`) | mixed row, `https://a.example/1 reports/x.md` | :66 |
| prefix check `startswith("http")` | `http://x.example` row | :66 |
| allow any `.md` token | `reports/x.md` row | :66 |
| `LINKS_MAX = 6` | 6-distinct row | :66 |
| count raw tokens instead of distinct URLs (rejected alternative) | 5 plus repeat accepted | :59 |
| `links` placed after `priority` in FIELD_ORDER | field order test | :51 |
| `set_fields` keeps empty values (`if True`) | empty-set deletes the field | :53 |

The first run of the first-token break survived. I added the mixed row to the refused list, and the break then failed on that row. Every item of the checked unit has a break: the three tests, the four refused rows, the 5 plus repeat case and the order and empty-delete assertions.

Tree record of the task checkout, status `?? tests/acceptance/test_board_links_cli.py`:
- Before (hash 979cbac85feb8c4a02f8311f124761be8937bb02): taken before I edited the test twice, to add the 5-plus-repeat case and the mixed row.
- After (hash 1047b320940c9bc14face66ce1bc966266151fff): taken once the scratch was removed.

The hashes differ only because of those two edits to my own untracked file. No other path changed, and the breaks never touched the task checkout.

I did not re-mutate the implementer's two spec files. Their mutation record is in implementer 3 and 5 and was checked by review 6.

## Failures

None.

## Criteria not expressible

None. The render and migration criteria are covered by the spec files already in the diff (judged: each case asserts as rendered text through `render()` in a subprocess, or through the migration script).

## Verdict
verdict: PASS
tip: 303e3d25adca78bd9bd20095a554bbb8148d899d
