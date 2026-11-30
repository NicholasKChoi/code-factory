# ENG-195 review 12

- Branch `eng-195-retro-due-check`, tip `dbe2dc5c0259470819cf15ac6d24f548e2575d47`. Diff base `origin/main` (f86c3a5); the merge-base is 5a52799. f86c3a5 touches only `agents/` and `references/common.md`, none of this branch's files, and adds no migration, so `016` is still the next number.
- This is a full review after Rework 1, not a delta review. Scratch: `review-eng-195-retro-due-check`, removed after this report.
- UI inspection did not run. `commands.preview` is empty, and the diff changes no browser UI.
- Review bot: skipped, because `REPO.md` has no `reviewBot` block.

## Rework 1 fixes

All three Required fixes from review 10 landed.

- `commands/manage.md:1369-1370`: the replacement text is verbatim.
- `commands/manage.md:1382-1385`: the replacement text is verbatim. Every fact the old text stated survives: the script deletes the item; never `$B delete` it from this paragraph; neither the retro having run nor `retro.lastRun` counts as its condition clearing; an answer routes as any answer does.
- `tests/acceptance/test_board_retro_migration.py:81,85`: the test is renamed, and the check is now `assertGreaterEqual`. The `stateVersion: 15` break is recorded as failing at :85.

## Blocking findings

1. `templates/QUESTIONS.md:31-34` - contract (text).
   - What: "the manager keeps or clears it only by `retro-gather.sh handoff`" leaves no other way to delete the retro handoff, including after an owner answer.
   - The contradiction: the same file says the manager deletes every answered item after routing it (lines 3-5). Rework 1 made `commands/manage.md:1382-1385` say the same thing for this item: "Until the owner answers it, the script is the only deleter ... the answered item is then deleted, as any answer is".
   - Why it matters: this is the review-10 finding 1-2 defect, still present in the template's Handoffs rule (Scope "Docs made untrue", criterion 17). A reader who loads the template keeps an answered retro handoff and routes its answer again on every pass.
   - Direction: replace "The handoff that asks for the milestone-close retro also carries `retro: <milestone id>`; the manager keeps or clears it only by `retro-gather.sh handoff`, which deletes it once every integration of that milestone is covered by the recorded retro." with:
     "The handoff that asks for the milestone-close retro also carries `retro: <milestone id>`; until the owner answers it, the manager keeps or clears it only by `retro-gather.sh handoff`, which deletes it once every integration of that milestone is covered by the recorded retro. An answer on it is routed and the item then deleted, as any answered item is."
   - Facts kept: the milestone-close retro handoff carries `retro: <milestone id>`; the manager keeps or clears it only by `retro-gather.sh handoff`; the script deletes it once every integration of that milestone is covered by the recorded retro.

## Acceptance criteria

1. Same-day integration gives `due: yes`, with no dependence on today's date: pass. `test_retro_gather.py:672`; the date-comparison break fails at :676.
2. `due: no` after `record`, and when `retro.sha` equals the integration commit: pass (:677, :680; the strict-before and `setdefault` breaks are recorded).
3. Several rows, and a reopened row: pass (:688, both rows).
4. A reformat-only commit is not a transition: pass (:708; the column-index and added-diff-line breaks are recorded).
5. A row integrated only in the working tree is due at HEAD: pass (:716).
6. Archived rows count, and a never-integrated milestone gives `no`: pass (:723).
7. With no `retro.sha` the answer is yes or no by whether a transition exists, and the line says no retro was recorded; `lastRun` alone exits 1: pass (:730, :743).
8. `stateSha` alias; `sha` wins; another unknown key exits 1; `record` drops `stateSha` and keeps the other keys: pass (:764, :775; the unchanged reader rows cover the unknown key).
9. An unresolvable `retro.sha` exits 1 with no `due:` line: pass (:743, row 2).
10. `trigger` checks the previous milestone for `opening` and the active one for `closing`: pass (:809, :816).
11. `milestone.id` wins over the section rule; a previous milestone not done, or no previous section, gives `no`: pass (:823, :832).
12. An undecided `trigger` exits 1 and never prints `retro: no`: pass (:848).
13. `handoff` keys on the `retro` field, covering the gloss, no-transition, and undecided cases: pass (:890, :907, :922).
14. `handoff` deletes only on `clear`, and the board is byte-identical on every `keep` and every exit 1: pass (:888, :904, :929, :946).
15. `trigger` exits non-zero when undecided, and the prose adds only "a non-zero exit stops the pass": pass.
16. Prose scenario: pass on the record in implementer report 9 (base prose quoted at 5a52799 next to the changed prose). The changed prose calls `trigger` and `handoff`, acts on their lines, and has no delete rule for the retro handoff before an answer.
17. Every "Docs made untrue" statement gives the script's rule: **fail**. `templates/QUESTIONS.md` Handoffs rule (finding 1). Every other listed site passes: `manage.md` step 2 (both branches), the drive table row, the paragraph after it, Open-PR step 7, Handoffs, and status; `milestone.md`; `discovery.md`; `retro.md` step 4; `guide.md` Pipelines, Answering questions, and the `NEXT` row; the template's item-shape line.
18. Board migration (insert, already present, no shape block, idempotent; `stateVersion` = 16): pass (`test_board_retro_migration.py`; `templates/REPO.md:9` is 16).
19. Pre-existing retro-gather and bot unit tests keep their assertions: pass. The diff removes no line under `tests/`. `commands.unit` gives 147 OK, 56 skipped.
20. No INVARIANTS.md regressions: pass. The template is outside the "Rules agree" `Paths:`, so finding 1 counts under criterion 17.

### Bug record

- `StateShaAliasTest` fails at the base on `ok_gather`'s returncode, with "retro.stateSha is not a known field" (report 9).
- The base's date rule was prose only. It is reproduced by the recorded date-comparison break, and the prose has base and changed quotes with the base SHA. Accepted.

## Invariants touched

- **Rules agree across agents**: holds within `agents/`, `commands/`, `pipelines/`, and `references/`.
  - The Handoffs text now agrees with Question board (manage.md:703, :722, :725).
  - A grep for `lastRun`, "retro ran" / "retro has run", "before the retro", `stateSha`, "retro handoff", and "retro due" finds no stale statement.
  - The template contradiction is finding 1.
- **State upgrades are never skipped**: holds. `migrations/016-board-retro.sh` and `stateVersion: 16` ship together. The `stateSha` alias only changes how the script reads the checkpoint, not the format, so it needs no migration.
- **Merging stays gated**: holds. No `gh pr` call was added.
- **Plugin paths stay portable**: holds. Every new call uses `${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.sh`, and the existing rule at `scripts/allow.sh:77` covers it.
- **No owner answer is lost**: holds. `bot/` is unchanged. See note 1.

## Mutation record

- `mutation-items.sh <scratch> origin/main` prints `at dbe2dc5c0259470819cf15ac6d24f548e2575d47 02e7b5a7802fddbf`. This equals the hash in `ENG-195-implementer-11.md`. No acceptance-test report exists for this ticket.
- Every printed item has a row whose break fails at the item's own line, or through the `answer`, `assert_due`, or `assert_keep` helper frame the item calls. The script prints 20 items in the migration test and 89 in `test_retro_gather.py`.
- The rows for :81 and :85 were re-run at dbe2dc5 and fail at :85 (`15 not greater than or equal to 16`).

## Linter

`commands.lint` exits 0, with shellcheck present. No findings.

## Bot reconciliation

No review bot is configured.

## Non-blocking notes

1. `scripts/retro-gather.sh` `handoff` reads the item without the board lock, then deletes it with a separate locked `board.py delete`. An answer that lands in between is deleted with the item. The base prose had the same window, and closing it needs a conditional delete in `bot/board.py`, which is out of scope.
2. `commands/manage.md:1385-1388`: "stops the pass" sits next to "the Final summary order goes on with the filing". "stops the `handoff` calls" would say what actually happens.
3. `scripts/retro-gather.sh` `handoff` catches only `ImportError` and `OSError` around `board.parse`. A board that `parse_item` rejects (a `ValueError`, for example a bad `followup`, or a decode error) exits 1 with a traceback instead of the "cannot read the board" line. The exit code and the unchanged board still meet the contract.
4. `due` and `trigger` rely on `retro.sha` staying an ancestor of HEAD, as `gather` already does. A rewritten state history exits 1, which fails safe.

## Coverage

- Files reviewed:
  - `scripts/retro-gather.sh` (full diff, plus `main`'s dispatch)
  - `migrations/016-board-retro.sh`
  - `templates/QUESTIONS.md`, `templates/REPO.md`
  - `commands/manage.md`: Final summary step 4, step 2, the drive table and paragraph, Handoffs, Open-PR step 7, status, Question board
  - `pipelines/{milestone,discovery,retro}.md`
  - `docs/guide.md`
  - both test files
- Checked for callers or readers:
  - `bot/board.py`: `parse`, `FIELD_ORDER` (unknown fields are kept), `add`
  - `scripts/next.sh` and `scripts/run-pass.py`: they make no retro decision
- Review checklist: Every diff, Engine prompts, Scripts, and Shared code were applied. Bot and Hook do not apply.
- Not run, as this role requires: acceptance tests and mutations. They were judged from the implementer's record and by reading the tests.

## Required fixes

- [ ] templates/QUESTIONS.md:31 - (text) replace "The handoff that asks for the milestone-close retro also carries `retro: <milestone id>`; the manager keeps or clears it only by `retro-gather.sh handoff`, which deletes it once every integration of that milestone is covered by the recorded retro." with:
  "The handoff that asks for the milestone-close retro also carries `retro: <milestone id>`; until the owner answers it, the manager keeps or clears it only by `retro-gather.sh handoff`, which deletes it once every integration of that milestone is covered by the recorded retro. An answer on it is routed and the item then deleted, as any answered item is."

## Verdict
verdict: REQUEST_CHANGES
tip: dbe2dc5c0259470819cf15ac6d24f548e2575d47
text-only: yes
