# ENG-223: Board items carry a links= field the renderer never cuts

- **Type**: Feature
- **Component**: bot
- **Milestone**: M5
- **Priority**: medium
- **Risk**: standard
- **Invariants**: State upgrades are never skipped (templates and migrations change); No owner answer is lost (bot/** changes, though answer routing is untouched)
- **Unverified assumptions**: Discord accepts a message of up to `TEXT_MAX` characters containing several bare `https://` URLs and renders each one clickable (the unit tests only render text; no Discord call is exercised)
- **LOC estimate**: 120 (bot/board.py field check and order ~30; bot/discord_transport.py render cut rule ~60; migration ~30; template one line)
- **Depends on**: none
- **On merge**: none
- **Source**: M5 design `design/M5.md` "`links=` board field"; plan `plans/M5.md` outline B and Design question 4; milestone criterion M5.2

## Context

Board items today carry only a plain-path `research=`; `render()` in `bot/discord_transport.py` cuts the whole message at `TEXT_MAX`, which can drop the tail of a URL or the options. This ticket adds the `links=` field that later tickets fill with PR, preview, code, and state URLs, and makes the renderer keep it whole.

## Scope

- `bot/board.py`: add `links` to `FIELD_ORDER` directly after `research`. `check_fields` (called by both `add` and `set_fields`) rejects a `links` value that has a token not starting with `https://`, or more than 5 distinct URLs; an invalid value fails the write with the existing field-check error path (a `ValueError` the CLI turns into a message on stderr and a non-zero exit, board left unchanged), the same way an invalid `followup` does today. Duplicates are stored once, keeping first-occurrence order, on both `add` and `set`. On `set`, an empty `links=` deletes the field (the existing empty-value rule). Update the module docstring where it lists field rules, if it names field checks.
- `bot/discord_transport.py` `render()`: print the `links` field after the `research:` line, as a `links:` line followed by one URL per line. When the full text exceeds `TEXT_MAX`: drop whole body lines from the end and append a cut marker line `… (cut; see research)`; never cut the header line, the `blocks`/`recommendation`/`research`/`links` lines, the options, or the footer line; never cut a URL midway. When header, links, and options (with the footer) alone exceed `TEXT_MAX`, drop links from the end, whole, until the text fits. An item with no `links` and a short or long body renders as the base does for text that fits, and a long body with no `links` is cut by the same whole-line rule (the base's mid-text `text[:TEXT_MAX - 1]` cut goes away).
- `templates/QUESTIONS.md`: add the item-shape line `links: <url> <url> ...` (marked optional, at most 5 `https://` URLs, filers only) directly after the `research:` line, in the same column style as its neighbours.
- New migration in `migrations/` (number is the next after origin/main's highest at implementation time, and the same number is the `stateVersion` bump in `templates/REPO.md`; shape of `migrations/016-board-retro.sh`, header `required: no`, `unattended: yes`, and a header stating its contract): for each `projects/*/QUESTIONS.md`, under the board lock `bot/board.py` `locked()` takes, insert the template's `links:` line into the preamble's item-shape block after its `research:` line, else before its `thread:` line, else at the block's end. A board whose block already has a `links:` line, or that has no item-shape block, is left byte-identical; items and the `next:` line are never touched; a board whose lock cannot be taken is left unchanged and the exit is non-zero, as 016 does.
- Docs and comments this change makes untrue, found by searching the docs, README, prompts, and `bot/`: `render()` has no doc or header comment naming the whole-message cut, and `docs/guide.md` and `README.md` list no board field set; the search found no other site. `templates/QUESTIONS.md` "Answerable as is" says Discord cuts a message near 1900 characters; it stays true and is left for the filer-rules ticket.
- Tests (examples; the rule is: every existing test that pins the item-shape block or `FIELD_ORDER` keeps its assertions, since the template line is added to both sides of their comparison): `bot/tests/test_board.py` for the field check, dedupe, order, and empty-value delete; `render()` tests that run without discord.py, using the stand-in `discord` module as `tests/acceptance/test_take_request.py` does (an acceptance case in `tests/acceptance/`, since `bot/tests/test_discord.py` skips without discord.py); a migration test in the shape of `tests/acceptance/test_board_retro_migration.py` on `tests/acceptance/board_migration.py` `BoardLockCases`, asserting the template's `stateVersion` is at least the migration's number, never equal to it.

**Out of scope:** `scripts/link.py`; the filer prose in agent, command, and pipeline files; the `links:` rule in the template's rule list; any change to how the bot posts, answers, or syncs items; the sync and slash code.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `board.py add` and `board.py set` each refuse a `links` value with a non-`https://` token (for example `http://x` or a bare path) and a value with 6 distinct URLs: the call fails with a message on stderr and a non-zero exit, and the board file is unchanged; 5 distinct `https://` URLs are accepted. A test fails if either command skips the check.
- [ ] A `links` value with a repeated URL is stored once, in first-occurrence order, by both `add` and `set`; a test fails if duplicates are kept or the order changes. `set` with an empty `links=` removes the field.
- [ ] A stored `links` field sits right after `research` in the item's field order (a test with every field set pins the full order).
- [ ] `render()` of an item whose text fits `TEXT_MAX` shows a `links:` line after the `research:` line and each URL on its own line, and nothing is cut.
- [ ] `render()` of an item with a long body and links: the result is at most `TEXT_MAX` long, every URL of `links` appears whole, the options and footer line appear, whole body lines are dropped from the end, and the result contains the `… (cut; see research)` marker. A test fails if the base's mid-text cut is used (a URL or an option cut) or a body line is cut partway.
- [ ] `render()` where header, links, and options alone exceed `TEXT_MAX`: the last links are dropped whole until it fits, the header and options remain, and no URL appears cut. A test fails if a partial URL appears or the header is lost.
- [ ] `render()` of an item with no `links` and a long body also drops whole lines and never leaves a partial line.
- [ ] The migration adds the `links:` line to a board's item-shape block after the `research:` line once (a second run leaves the file byte-identical), uses the position fallbacks when `research:` or `thread:` is absent, leaves a board with no shape block and a board already holding the line byte-identical, never changes items or `next:`, and keeps a concurrent bot write (the lock cases of `BoardLockCases`). Each case a test covers fails at the base, where the migration does not exist.
- [ ] `templates/REPO.md` `stateVersion` equals the highest migration number and `scripts/migration-check.sh` passes; the migration test asserts the version is at least its own number, not equal.
- [ ] Pre-existing tests keep their assertions except any that pinned the base's whole-message cut of `render()`; the implementer lists every test edited.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-13 (review)

Source: reports/ENG-223-review-4.md; passed tips: none; bounced tip: 104604a

### Required fixes


- [ ] bot/tests/test_board.py:186 - Make the links input unsorted with a repeat, e.g. `urls = "https://c.example/3 https://a.example/1 https://c.example/3 https://b.example/2"` and `want = "https://c.example/3 https://a.example/1 https://b.example/2"`, so :193 (add) and :194 (set) fail when bot/board.py:135 is changed to `sorted(set(fields["links"].split()))` (stored `a b c` instead of `c a b`). Run that break and record it as the "first seen order" claim row.
- [ ] tests/acceptance/test_render_links.py:62 - Complete the mutation record. Add claim rows for the test items test_render_links.py:62, :70, :85, :98, :114 and test_board_links_migration.py:57, :66, :73, :80, :93, :96. Add one row per value of the subTest row at bot/tests/test_board.py:313. Re-record :207 with a break that fails at :207 itself (e.g. bot/board.py:244 not using `check_fields`'s return value). Quote the `mutation-items.sh` hash of the new tip.

