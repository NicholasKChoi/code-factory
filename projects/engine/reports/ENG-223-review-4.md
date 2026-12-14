# ENG-223 review 4

- Ticket: ENG-223 (board links field), Feature, risk standard. Branch eng-223-board-links-field, tip 104604a4ddce7afa1ebbad13639d040a65229133, base origin/main (not stacked). Full review (first review of this ticket).
- Scratch: worktrees/review-eng-223-board-links-field (removed after this report).

## Blocking findings

1. bot/tests/test_board.py:186 - test - `test_links_are_deduplicated_in_first_seen_order_and_sit_after_research` claims "first seen order", and criterion 2 says "a test fails if ... the order changes", but the input `https://a.example/1 https://b.example/2 https://a.example/1 https://c.example/3` is already sorted, so its first-seen order equals sorted order. Probe: I replaced bot/board.py:135 `urls = list(dict.fromkeys(fields["links"].split()))` with `urls = sorted(set(fields["links"].split()))` (the rejected alternative, a working dedupe) and `python3 -m unittest discover -s bot/tests -p test_board.py` passed all 38 tests. The record's claim row for "first seen order" points at :193, whose break (drop `dict.fromkeys`) tests dedupe, not order. - The order claim cannot fail, so a sorting dedupe would ship. - Direction: use an unsorted input with a repeat, e.g. `urls = "https://c.example/3 https://a.example/1 https://c.example/3 https://b.example/2"` and `want = "https://c.example/3 https://a.example/1 https://b.example/2"`, for both the `add` (:193) and the `set` (:194) assertions. It fails on bot/board.py:135 changed to `sorted(set(...))`: the stored value goes from the expected `c a b` to `a b c`. Run that break and record it as the claim row for "first seen order" at :193 and :194.
2. bot/tests/test_board.py, tests/acceptance/test_render_links.py, tests/acceptance/test_board_links_migration.py - test - The mutation record (ENG-223-implementer-3.md, Mutation checks; its `at` hash 670d0328454fad5f matches `mutation-items.sh` at the tip, so the rows were checked one by one) is missing rows that `mutation-items.sh` prints, and one row cites another line:
   - No test or claim row for these `test` items, so the claims in their names have no failing assertion on record: test_render_links.py:62, :70, :85, :98, :114; test_board_links_migration.py:57, :66, :73, :80, :93, :96. Each name's claims need a row (for example :57 "after research" -> :61, "once" -> :64; :98 "dropped whole", "from the end", "rest alone is too long" -> :107/:108/:102; :114 "all links go", "not even one fits" -> :117/:118).
   - No row for the `row` item test_board.py:313 (the `subTest` over `http://x.example`, `reports/x.md`, six URLs in `test_cli_refuses_bad_links_and_leaves_the_board_unchanged`). Each value needs a break that only that row catches, as the record does for :211.
   - The row for test_board.py:207 gives :206 as its failing line. Under its break (count raw tokens) `set_fields` raises at :206, a call, before :207 runs. Record a break that fails at :207 itself, e.g. bot/board.py:244 back to the base's `check_fields(fields)` without using its return value: :206 then stores six tokens and :207 fails.
   - Why it matters: an item with no row or with another line's row has no evidence that it can fail. Direction: run the missing breaks in a mutate scratch and add the rows to the next implementer report's Mutation checks, quoting the new `mutation-items.sh` hash.

## Acceptance criteria

1. pass - bot/board.py:135-139 rejects a non-`https://` token and more than 5 distinct URLs with a ValueError. `main` maps that to stderr plus exit 1 (board.py:416-418) before `update` writes. test_board.py:208-216 covers `add` and `set` with `http://x`, a bare path, a mixed value and six URLs, and checks the board is unchanged. :308-321 checks the CLI's rc 1, stderr, an unchanged file, and that a valid value is accepted. Five distinct URLs are accepted (:203-207).
2. fail (test clause) - The code dedupes in first-seen order on both `add` and `set` (`dict.fromkeys`; both callers use the returned fields at :218 and :244), and empty `links=` deletes the field (:198). But "a test fails if ... the order changes" does not hold: a sorting dedupe passes (Blocking 1).
3. pass - FIELD_ORDER has `links` right after `research` (board.py:55). test_board.py:195 pins the full order kind, research, links, priority, thread.
4. pass - test_render_links.py:62-68.
5. pass - test_render_links.py:70-83. The base's mid-text cut fails :79/:92/:107/:117 per the record's rejected-alternative row.
6. pass - test_render_links.py:98-119. A partial URL fails :108, a lost header fails :109.
7. pass - test_render_links.py:85-96.
8. pass - test_board_links_migration.py covers after research once (:57-64), before thread (:66-71), at the end (:73-78), byte-identical for an existing line, no block, and a shape line inside an item (:80-91), and the inherited BoardLockCases. Items and `next:` are in the compared file (`changed_board` includes ITEM). The migration file does not exist at the base, so every case fails there.
9. pass - templates/REPO.md stateVersion 18 = migrations/018-board-links.sh, the highest. `scripts/migration-check.sh` exits 0 (inside lint). test :100 uses assertGreaterEqual.
10. pass - The diff to bot/tests/test_board.py only adds lines. The implementer lists no pre-existing test as edited.
11. pass - see Invariants.

## Invariants touched

- State upgrades are never skipped: holds. The template line, migration 018 and stateVersion 18 ship together. The migration's FIELD string is byte-equal to templates/QUESTIONS.md:53.
- No owner answer is lost: holds. `check_fields` only validates the fields passed in. `promote` (`{"queued": ""}`), sync's thread and answer writes, and `set_answer` pass no `links`, so no existing write path can newly fail. The migration takes `board.locked`, as 016 does.
- Rules agree across agents, Merging stays gated, Plugin paths stay portable: no agents/commands/pipelines/references or gh calls in the diff.

## Contract and scope

- Names match design M5 "`links=` board field" (field name, `links:` line after `research:`, marker `… (cut; see research)`, drop order).
- spec-checklist: Contracts, Scope and Naming items hold. Engine items: migration plus bump present, no Discord answer path changed, no gh pr calls.
- Out of scope respected: no link.py, filer prose, template rule-list or sync/slash changes.
- No invented constant: `LINKS_MAX = 5` is the design's number.

## Lint

`commands.lint` ran in the scratch: `bash -n`, py_compile, shellcheck -S warning (installed at /usr/bin/shellcheck), test_allow_coverage (19 OK), migration-check. Exit 0, no findings. `commands.unit`: 158 run, OK, 61 skipped (discord.py absent, per Tooling gaps).

## Bot reconciliation

REPO.md has no `reviewBot` block. Skipped.

## UI inspection

Not run: `commands.preview` is empty, because this is a Discord text renderer, not a browser UI. I judged render() from the code and tests.

## Conventions

- migrations/018-board-links.sh matches migrations/016-board-retro.sh line for line, except the `insert_at` helper that the extra research fallback needs.
- test_board_links_migration.py has the shape of tests/acceptance/test_board_retro_migration.py:1-60.
- The new test_board.py tests follow the subTest style of the followup check at bot/tests/test_board.py:175-183.
- test_render_links.py uses a stand-in `discord` module in a subprocess, as the ticket directs.
- No departures found.

## Non-blocking notes

- Design M5 says `board.py add` "exits 2" on a bad links value, but the code exits 1 through the existing ValueError path. The ticket (Scope) and spec-gate 2 chose this on purpose and pin only "non-zero". The design line should be brought in line when a filer starts branching on the code.
- bot/discord_transport.py:59 returns text over TEXT_MAX when the header, research line, options and footer alone exceed it. The ticket forbids cutting those lines. The thread send prepends `<@owner> ` (:103), about 22 characters, so the 100-character margin to Discord's 2000 cap is the only guard. The implementer's report notes the same.
- bot/discord_transport.py:41 `item.body.strip().splitlines()` also splits on `\x0c`, `\x1c`-`\x1e`, `\x85` and ` `, which the base kept inside the body. For a body holding one of these, a fitting message now differs from the base's. Board text is read with universal newlines, so `\r\n` is unaffected. I did not reproduce this from a production filer.
- bot/discord_transport.py:42 calls `options(item)` twice; one call bound to a name would do.
- The record's claim row for "five distinct accepted" (test_board.py:200) fails at :203, the `add` call raising, not at an assertion. The raise is the claim's own action, so I did not count it as a setup error. A rework that touches this test could give it an assertion.

## Coverage

Reviewed:
- bot/board.py, bot/discord_transport.py, migrations/018-board-links.sh, templates/QUESTIONS.md, templates/REPO.md, bot/tests/test_board.py (new tests), tests/acceptance/test_render_links.py, tests/acceptance/test_board_links_migration.py.
- Compared against 016-board-retro.sh, test_board_retro_migration.py, bot/sync.py `options`, and the callers of check_fields, FIELD_ORDER and render.
- REPO.md Review checklist: Every diff steps (no REPO.md field changed; migration plus bump present; no plugin paths; no rule in prompts changed), Scripts (018 header against its parsing and exits; it runs in the state dir given; no destructive step beyond an atomic replace under the lock), Bot (no interaction handler, task or answer path changed; the board edit goes through the lock).
- No acceptance suite was run (acceptance-test's job). The LSP tool was not available.

## Required fixes

- [ ] bot/tests/test_board.py:186 - Make the links input unsorted with a repeat, e.g. `urls = "https://c.example/3 https://a.example/1 https://c.example/3 https://b.example/2"` and `want = "https://c.example/3 https://a.example/1 https://b.example/2"`, so :193 (add) and :194 (set) fail when bot/board.py:135 is changed to `sorted(set(fields["links"].split()))` (stored `a b c` instead of `c a b`). Run that break and record it as the "first seen order" claim row.
- [ ] tests/acceptance/test_render_links.py:62 - Complete the mutation record. Add claim rows for the test items test_render_links.py:62, :70, :85, :98, :114 and test_board_links_migration.py:57, :66, :73, :80, :93, :96. Add one row per value of the subTest row at bot/tests/test_board.py:313. Re-record :207 with a break that fails at :207 itself (e.g. bot/board.py:244 not using `check_fields`'s return value). Quote the `mutation-items.sh` hash of the new tip.

## Verdict

verdict: REQUEST_CHANGES
tip: 104604a4ddce7afa1ebbad13639d040a65229133
text-only: no
