# ENG-223 implementer report 5 (rework 1)

- Ticket ENG-223, branch eng-223-board-links-field, tip 941626c0724699cbed8ae21aaf41c9923eb8bf62, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-223-board-links-field.
- `checkout.sh task` reused the checkout at 941626c; the branch has no `origin/` ref, so no own-commit check applies. The tip already held the first Required fix (commit 941626c "test: Pin links dedupe order with an unsorted input", written before this pass). I verified it and made no further code change; this pass produced the mutation record (the second Required fix).

## Rework checklist

- [x] bot/tests/test_board.py:186 - unsorted input with a repeat (`c a c b` -> `c a b`) is in place at :186-:192. Under `sorted(set(...))` at bot/board.py:135 the test fails at :193 (add). A set-only sort break fails at :194; see the table.
- [x] Mutation record completed below: claim rows for test_render_links.py :62 :70 :85 :98 :114 and test_board_links_migration.py :57 :66 :73 :80 :93 :96, one row per value of the :313 subTest, :207 re-recorded, new hash quoted.

## Files touched

None in this pass (tip 941626c holds the test change: bot/tests/test_board.py, 2 lines).

## Tests

- `python3 -m unittest discover -s bot/tests`: 158 run, OK, 61 skipped (discord.py absent).
- Acceptance spec files run alone (no acceptanceSetup set): `cd tests/acceptance && python3 -m unittest test_render_links` 5 OK; `... test_board_links_migration` 8 OK (both added in the earlier commit, not edited now).
- `bash scripts/migration-check.sh` exit 0. Lint/codegen/build: nothing changed since the reviewed run, which passed; codegen and build are not set.

## Mutation checks

`mutation-items.sh` at the final tip: `at 941626c0724699cbed8ae21aaf41c9923eb8bf62 44521e00afcabbb9`. Its items are the same lines the review listed; only the test_board.py:186 test input changed since 104604a.

Checks ran in the `mutate-ENG-223b` scratch (a full clone of the branch tip; stdlib-only tests, so no install or codegen). `tree-record.sh` of the task checkout before the scratch: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; after removing the scratch: the same listing and hash. Each break was applied by script (/tmp/implementer-ENG-223/breaks.py), then `git checkout -- .` and `git diff --exit-code` before the next. "Fails at" is the item's own test-file line, picked from the tracebacks of that item's test (other tests may fail too under a shared break).

### bot/tests/test_board.py (`python3 -m unittest discover -s bot/tests -p test_board.py`)

| item | break | fails at |
|------|-------|----------|
| :193 claim "first seen order" (add) | board.py:135 `sorted(set(fields["links"].split()))` (rejected alternative, a working dedupe) | test_board.py:193 |
| :193 claim, add alone | add (board.py:218) re-sorts the returned links | test_board.py:193 |
| :194 claim "first seen order" (set) | set_fields (board.py:244) re-sorts the returned links | test_board.py:194 |
| :207 stored value is the deduped five | board.py:244 `check_fields(fields)` result unused | test_board.py:207 (:206 stores six tokens and does not raise) |
| :313 row `http://x.example` | board.py:139 `startswith("http")` | test_board.py:316 (first failing row; also :212 in the unit test) |
| :313 row `reports/x.md` | board.py:139 accepts `reports/` prefix | test_board.py:316 (first failing row is `reports/x.md`) |
| :313 row six URLs | board.py LINKS_MAX = 6 | test_board.py:316 (only this row fails; the earlier rows still refuse) |

Rows that follow a row whose break lets a write through also fail at :316/:319, because that write changed the board; the first failing row in each run is the row broken.

### tests/acceptance/test_render_links.py (`cd tests/acceptance && python3 -m unittest test_render_links`)

| item / claim | break | fails at |
|--------------|-------|----------|
| :62 "links after research" | discord_transport.py links lines placed before `head` | :66 |
| :62 "one url per line" | URLs joined on one line | :66 |
| :62 "cuts nothing" | `if n_body == len(body):` replaced by `if False:` (always the cut branch) | :68 |
| :70 "drops whole lines" (rejected alternative: the base's mid-text cut `text[:TEXT_MAX - 1] + "…"`) | both loops replaced by the base cut | :79 |
| :70 "from the end" | keeps `body[len(body) - n_body:]` | :82 |
| :70 "keeps links" | links dropped whenever the body is cut | :77 |
| :70 "options" | option text sliced to 5 characters | :79 |
| :70 "footer" | footer text replaced | :79 |
| :85 "still cuts" (within limit) | limit check against 10**6 | :89 |
| :85 "whole lines only" (prefix) | tail kept instead of the head | :92 |
| :85 "never a partial line" | header gets an ellipsis on a cut | :96 |
| :98 "dropped whole" | last shown URL cut to 30 characters | :108 |
| :98 "from the end" | links kept from the end, `urls[len(urls) - n_urls:]` | :108 |
| :98 "rest alone is too long" | fixture options narrowed to 100 characters (test-file break) | :102 |
| :114 "all links go" / "not even one fits" | second loop stops at one link (`range(len(urls) - 1, 0, -1)`) | :117 |
| :114 no `links:` label when all go | label printed even with no URLs | :118 |

### tests/acceptance/test_board_links_migration.py (`cd tests/acceptance && python3 -m unittest test_board_links_migration`)

| item / claim | break | fails at |
|--------------|-------|----------|
| :57 "after research" | inserted before the research line | :61 |
| :57 "once" | the already-present branch prints but does not `continue` | :64 |
| :66 "before thread" | inserted after the thread line | :71 |
| :73 "at its end" | inserted one line early | :78 |
| :80 "with the field byte-identical" | already-present check disabled (`if False:`) | :89 |
| :80 "without the shape byte-identical" | `if line... == SHAPE:` replaced by `if True:` | :89 |
| :80 "shape line inside an item" | the `ITEM.match` return removed | :89 |
| :93 "no projects" message | message text changed | :94 |
| :93 "exits zero" | `sys.exit(1 if unlocked or not paths else 0)` | :54 (the exit-code assertion in `migrate()`, called from :94) |
| :96 "at least this migration" | templates/REPO.md `stateVersion: 17` | :100 |
| :96 "pending one below" | state-version.sh `n > current + 1` (018 no longer pending at version 17) | :106 |
| :96 "listed optional/pending" | header `# required: yes` | :106 |

## Doc claims

None added or changed in this pass.

## Invariant check

Unchanged from the reviewed tip: template line, migration 018 and stateVersion 18 ship together; no answer path touched.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 941626c0724699cbed8ae21aaf41c9923eb8bf62
