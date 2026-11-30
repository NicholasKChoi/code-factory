# ENG-195 review 10

- Branch `eng-195-retro-due-check`, tip `dcc9160e06bd00286c75188971f829c7046fd607`, base `origin/main` (5a52799). Full review (first review of the branch).
- Scratch: `review-eng-195-retro-due-check` (removed after this report).
- UI inspection: not run. `commands.preview` is empty, and the diff changes no browser UI.
- Review bot: `REPO.md` has no `reviewBot` block, so that section was skipped.

## Blocking findings

1. `commands/manage.md:1369-1370` - contract (text) - "On an answer, or once its condition clears (`stateVersion` is current), delete it; the retro handoff is the exception below." makes an *answered* retro handoff an exception to deletion on answer. Line 1384 says "An owner answer on it still routes as any answer does (Question board)", and Question board (manage.md:721-723) deletes every answered item after routing it. Two readers reach different outcomes for an answered retro handoff. One deletes it. The other keeps it on the board, and each later pass then routes the same answer again until the script clears it. This breaks the "Rules agree across agents" invariant. Direction: replace the sentence with this exact text:
   "On an answer, or once its condition clears (`stateVersion` is current), delete it; for a retro handoff the condition is the exception below."
   Facts kept: delete on an answer; delete once the condition clears; `stateVersion` current is a condition; the retro handoff is an exception, pointed to below.
2. `commands/manage.md:1382-1384` - contract (text) - "The script is the only deleter of a retro handoff" is absolute. In the same paragraph, "An owner answer on it still routes as any answer does" brings in Question board's `$B delete` of the answered item (manage.md:721-723). The two contradict each other. The ticket's Scope keeps the answer route "as before", and before this change that route included the delete. Direction: replace "The script is the only deleter of a retro handoff: never `$B delete` it from this paragraph, and never take the retro having run, or a `retro.lastRun` existing, as its condition clearing. An owner answer on it still routes as any answer does (Question board)." with this exact text:
   "Until the owner answers it, the script is the only deleter of a retro handoff: never `$B delete` it from this paragraph or as an item that no longer applies (Question board), and never take the retro having run, or a `retro.lastRun` existing, as its condition clearing. An owner answer on it still routes, and the answered item is then deleted, as any answer is (Question board)."
   Facts kept: the script deletes it; never `$B delete` it from this paragraph; never take the retro having run as its condition clearing; never take a `retro.lastRun` existing as its condition clearing; an owner answer routes as any answer does.
3. `tests/acceptance/test_board_retro_migration.py:85` - convention - `assertEqual(<template stateVersion>, number)` pins `templates/REPO.md` to exactly 16. The next migration that bumps `stateVersion` to 17 fails this test, so that ticket must change a pre-existing assertion. The nearest sibling that checks the template uses `assertGreaterEqual(version, number)` for this reason (`tests/acceptance/test_required_checks_migration.py:110`, test `test_listed_pending_one_version_below_and_template_at_least_its_number`). Direction: assert `assertGreaterEqual(<template stateVersion>, number)` and rename the test to `test_template_is_at_least_this_migration_and_it_is_listed_pending_one_below`. The existing break still fails it: with `templates/REPO.md:9` set to `stateVersion: 15`, the value is 15 before and 16 is required (15 < 16). The criterion's "stateVersion equals the migration's number" still holds at this tip (it is 16, checked by reading). Update the Mutation checks row for :85 to the new assertion.

## Acceptance criteria

1. Same-day integration gives `due: yes`, with no dependence on today's date: pass. `test_retro_gather.py:672`. The date-comparison mutation fails at 676.
2. `due: no` after `record`, or when `retro.sha` equals the integration commit: pass (:677, :680; strict-before and setdefault breaks recorded).
3. Several rows, and a reopened row: pass (:688, both rows).
4. A reformat-only commit is not a transition: pass (:708; column-index and added-diff-line breaks recorded).
5. A row integrated only in the working tree is `yes` at HEAD: pass (:716).
6. Archived rows count, and a milestone never integrated is `no`: pass (:723). Also checked against the real engine state repo: `due M3` answers `yes` from commit 533308b (ENG-136 `in_review` to `integrated`, after the retro pin ea11c29, which is an ancestor of HEAD). That is the correct answer under the rule.
7. No `retro.sha`, and `lastRun` alone: pass (:730, :743).
8. `stateSha` alias, `sha` wins, `record` drops `stateSha` and keeps the other keys: pass (:764, :775). The unknown-key rejection is covered by the unchanged pre-existing reader rows.
9. An unresolvable `retro.sha` exits 1 with no `due:` line: pass (:743 row 2).
10. `trigger` checks the previous milestone for `opening` and the active one for `closing`: pass (:809, :816, each with a control `due` assertion).
11. `milestone.id` wins over the section rule; previous not done, or no previous, gives `no`: pass (:823, :832).
12. An undecided `trigger` exits 1 and never says `no`: pass (:848).
13. `handoff` keys on the `retro` field, including the gloss and no-transition cases: pass (:890, :907, :922).
14. `handoff` deletes only on `clear`, and the board is byte-identical on every `keep` and every exit 1: pass (:888, :904, :929, :946).
15. `trigger` exits non-zero when undecided, and the prose adds no stop rule beyond that: pass.
16. Prose scenario: pass on the record. The implementer's report quotes the base prose (`commands/manage.md` at 5a52799) and the changed prose. The changed prose calls `trigger` and `handoff`, acts only on their lines, and has no delete rule for the retro handoff. Findings 1-2 concern the answered case, which is outside this scenario.
17. Every listed "Docs made untrue" statement gives the script's rule: pass. Checked: manage.md step 2 (both branches), the drive table row, the paragraph after it, Open-PR pass step 7, Handoffs, status; milestone.md; discovery.md; retro.md step 4; guide.md Pipelines, Answering questions, and the `NEXT` row; templates/QUESTIONS.md shape and Handoffs rule. Findings 1-2 sit beside these statements, in how an answered item is handled.
18. Board migration (insert, already has it, no shape block, idempotent; `stateVersion` = 16): pass (`test_board_retro_migration.py`; `templates/REPO.md:9` is 16). See finding 3.
19. Pre-existing retro-gather and bot unit tests keep their assertions: pass. The diff of `tests/` and `bot/` removes no lines, and `commands.unit` passes: 147 OK, 56 skipped.
20. No INVARIANTS.md regressions: fail, from findings 1-2 (Rules agree).

### Bug record

- `StateShaAliasTest` fails at the base on `ok_gather`'s returncode assertion, with "retro.stateSha is not a known field". That assertion names the `stateSha` bug.
- The base's date rule was prose only. It is reproduced by the recorded date-comparison mutation (fails at :676), and the prose part has its base and changed quotes with the base SHA. Accepted.

## Invariants touched

- Rules agree across agents: does not hold. Findings 1-2: Handoffs and Question board disagree on deleting an answered retro handoff. Everything else agrees. I grepped agents/, commands/, pipelines/, references/, docs/, and templates/ for `lastRun`, "retro ran" / "retro has run", "before the retro", `retro.sha`, `stateSha`, "retro handoff", and "retro due". No stale statement remains.
- State upgrades are never skipped: holds. The new board field ships with `migrations/016-board-retro.sh` and `stateVersion: 16`. The `stateSha` alias is reader-only, so it needs no migration.
- Merging stays gated: holds. No `gh pr` call was added.
- Plugin paths stay portable: holds. Every new call uses `${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.sh`. The existing allow rule `Bash(bash $scripts/retro-gather.sh *)` (scripts/allow.sh:77) covers the new subcommands.
- No owner answer is lost: holds for `bot/`, which is unchanged. See note 1 for the read-then-delete window in `handoff`.

## Mutation record

- `mutation-items.sh <checkout> origin/main` prints `at dcc9160e06bd00286c75188971f829c7046fd607 c57d21d0decea3db`. That equals the hash quoted in `ENG-195-implementer-9.md`.
- Every item the script prints (20 in the migration test, 89 in test_retro_gather.py) has a row with a break that fails at the item's own line. Some fail through the `answer`, `assert_due`, or `assert_keep` helper frame the item calls.

## Linter

`commands.lint` exits 0, with shellcheck present (`/usr/bin/shellcheck`). No findings.

## Bot reconciliation

There is no review bot configured.

## Non-blocking notes

1. `scripts/retro-gather.sh:868-881` (`handoff`) reads the item without the board lock, then runs `board.py delete` as a separate locked call. An owner answer that lands on that item in between is deleted with it. The base prose had the same list-then-delete window, and a fix needs a conditional delete in `bot/board.py`, which is out of scope. The implementer also reported this.
2. `commands/manage.md:1385-1386`: "A non-zero exit or a denied call stops the pass: ... and the Final summary order goes on with the filing". "Stops the pass" reads oddly next to "goes on". "Stops the `handoff` calls" would say what happens.
3. `due` and `trigger` rely on `retro.sha` staying an ancestor of HEAD. If a state-branch history rewrite replaced the pin, transitions would never be covered, or `retro.sha` would stop resolving (exit 1, which fails safe). `gather` already relies on the same ancestry, so this is not new here.
4. Performance on the real engine state repo (177 graph commits): `due` takes about 0.15 s and `trigger` about 0.04 s.

## Coverage

- Files reviewed in full: `scripts/retro-gather.sh` (diff, plus `run`, `Failed`, `last_line`, `record`, `gather`'s use of the reader), `migrations/016-board-retro.sh` (against `015-board-followup.sh`), `templates/QUESTIONS.md`, `templates/REPO.md`, `commands/manage.md` (step 1, step 2, Final summary step 4, Handoffs, the drive table and paragraph, Open-PR step 7, status, Question board routing), `pipelines/{milestone,discovery,retro}.md`, `docs/guide.md`, both test files.
- Siblings compared: `scripts/next.sh:252-258` (graph table split), `bot/board.py` (parse, add, delete, load_names regex, lock), `tests/acceptance/test_board_followup_migration.py`, `tests/acceptance/test_required_checks_migration.py:97-110`.
- Review checklist: Every diff, Engine prompts, Scripts, and Shared code were applied. The Bot and Hook sections do not apply.
- Not run: acceptance tests and mutations, as this role requires. Judged from the implementer's record.

## Required fixes

- [ ] commands/manage.md:1369 - (text) replace "On an answer, or once its condition clears (`stateVersion` is current), delete it; the retro handoff is the exception below." with:
  "On an answer, or once its condition clears (`stateVersion` is current), delete it; for a retro handoff the condition is the exception below."
- [ ] commands/manage.md:1382 - (text) replace "The script is the only deleter of a retro handoff: never `$B delete` it from this paragraph, and never take the retro having run, or a `retro.lastRun` existing, as its condition clearing. An owner answer on it still routes as any answer does (Question board)." with:
  "Until the owner answers it, the script is the only deleter of a retro handoff: never `$B delete` it from this paragraph or as an item that no longer applies (Question board), and never take the retro having run, or a `retro.lastRun` existing, as its condition clearing. An owner answer on it still routes, and the answered item is then deleted, as any answer is (Question board)."
- [ ] tests/acceptance/test_board_retro_migration.py:85 - assert `assertGreaterEqual(<template stateVersion>, number)` as test_required_checks_migration.py:110 does, rename the test to `test_template_is_at_least_this_migration_and_it_is_listed_pending_one_below`, and update the Mutation checks row for :85. The `templates/REPO.md:9` `stateVersion: 15` break must still fail it (15 < 16).

## Verdict
verdict: REQUEST_CHANGES
tip: dcc9160e06bd00286c75188971f829c7046fd607
text-only: no
