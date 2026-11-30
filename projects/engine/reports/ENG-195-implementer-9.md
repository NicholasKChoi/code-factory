# ENG-195 implementer report

- Ticket: ENG-195 (Bug, risk high), Re-spec 3 scope, first implementation pass.
- Branch: `eng-195-retro-due-check`, one commit on `origin/main` 5a52799.
- Tip: `dcc9160e06bd00286c75188971f829c7046fd607`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-195-retro-due-check`
- Dependency ENG-180 is integrated and on main (migration 015-board-followup.sh). So the new migration is **016** and `stateVersion` is 16.
- Own-commit check: skipped. The checkout did not exist before the call.

## Files touched

- `scripts/retro-gather.sh`: adds the `due`, `trigger` and `handoff` subcommands with header and USAGE contracts. Adds `load_checkpoint` and the `Undecided` exception. `checkpoint_window` accepts `stateSha` as an alias of `sha` (`sha` wins when both are present). `record` removes `stateSha`.
- `migrations/016-board-retro.sh`: new migration (`required: no`, `unattended: yes`). It inserts the template's `retro:` line before `thread:` in each board's item-shape block, or at the block's end when there is no `thread:` line. It is idempotent and leaves a board byte-identical when the board has no block or already has the line.
- `templates/REPO.md`: `stateVersion: 16`.
- `templates/QUESTIONS.md`: adds the `retro: <milestone id>` item-shape line (before `thread:`). The Handoffs rule now names the field and `retro-gather.sh handoff`.
- `commands/manage.md` (Mode `next` step 2):
  - new Retro trigger call, with its line forms and its non-zero-exit stop;
  - both `retro` branches now act on the trigger line.
- `commands/manage.md` (Mode `drive`):
  - the table row, the paragraph after the table, and Open-PR pass step 7 are rewritten;
  - Handoffs: the retro handoff is filed with `blocks=<m>` and `retro=<m>`, and the `handoff` call has its line forms;
  - the delete rule no longer names "the retro ran".
- `commands/manage.md` (Final summary step 4): the `handoff` calls run first, then the filing.
- `commands/manage.md` (Mode `status`): "retro due" reports the trigger line, or says the answer is unknown.
- `pipelines/milestone.md`, `pipelines/discovery.md`, `pipelines/retro.md` step 4: rewritten to the script's rule.
- `docs/guide.md`: Pipelines, Answering questions from Discord, and the `NEXT` row of Files behind the boxes.
- `tests/acceptance/test_retro_gather.py`: new `DueCase` helpers, plus `DueTest`, `StateShaAliasTest`, `TriggerTest`, `HandoffTest` and `SubcommandUsageTest`. No pre-existing test was edited.
- `tests/acceptance/test_board_retro_migration.py`: new, on the pattern of `test_board_followup_migration.py`.

## Tests

### Acceptance spec files I added or edited

Run as single files with `cd tests/acceptance && timeout 400 python3 -m unittest <module>`. `acceptanceSetup` is empty.

- `test_retro_gather`: 43 tests OK. That is the 24 pre-existing tests plus 19 new ones.
- `test_board_retro_migration`: 5 tests OK.
- These also pass, since they load the template: `test_board_followup_migration` (5) and `test_board_followup_cli` (5). Last combined run: 58 tests OK.

### Unit suite

`commands.unit` (`python3 -m unittest discover -s bot/tests`): 147 tests OK, 56 skipped (discord.py is not installed locally).

### Invariants the new tests encode

- `due` decides by commit order (equal to, or an ancestor of, `retro.sha`), never by date.
- Every transition must be covered: a later row, and a reopened row, are each a new transition.
- Cells are located by header name, so a reformat is not a transition.
- A row integrated only in the working tree is uncovered, even when `retro.sha` is HEAD.
- History counts, so archived rows still count.
- With no `retro.sha`, the answer is whether a transition exists. An undecided answer exits 1 and prints no `due:` line.
- The `stateSha` alias is used as the window start, `sha` wins over it, and `record` drops it.
- `trigger` checks the previous milestone in the `opening` case and the active one in the `closing` case. `milestone.id` wins over the section rule. An undecided `trigger` exits 1 and never prints `no`.
- `handoff` keys only on the `retro` field and deletes only on `clear`. The board is byte-identical after every `keep` and every exit 1.
- The migration is idempotent and byte-preserving, and `stateVersion` equals its number.

### Pre-existing tests

None edited.

`test_board_followup_migration.py` assumes `answered:` ends the template's item-shape block. So the template places `retro:` before `thread:`, as the 015 migration does for `followup:`, and no pre-existing assertion changes. Rendered items still put `retro` last, because `board.py` orders unlisted fields after `answered`; the template position is documentation only.

## Doc claims

- `scripts/retro-gather.sh` header, `due`/`trigger`/`handoff` sections and the window-start alias text: each sentence checked against `checkpoint_window`, `transitions`, `covered`, `decide_due`, `decide_trigger`, `handoff_decision` and `handoff`. Two notes:
  - "A missing MILESTONES.md or TASK-GRAPH.md has no sections or rows, a missing checkpoint.json no milestone record and no retro" comes from `read_state` and `load_checkpoint` (FileNotFoundError gives empty).
  - "QUESTIONS.md is left unchanged on every `keep` and every non-zero exit" holds because the `keep` path returns before the `board.py delete` call, and a failed `board.py delete` writes nothing (`board.py:update` writes only after `fn` succeeds).
- `commands/manage.md` step 2: "It decides both `retro` branches below, including which milestone each checks, from the state files and the state branch's history, never from dates." Source: `retro-gather.sh:decide_trigger` and `decide_due`. No date is read on either path; `lastRun` is only validated.
- `commands/manage.md` Mode `drive`: "the next milestone does not start while `retro-gather.sh trigger` prints `retro: yes` (it prints `no` once `record` has moved `retro.sha` past every integration of the milestone it checks)". Source: `decide_due`, where every transition must be covered. The Next milestone rule sits after the `closing` branch, and the opening `milestone <id>` branch applies only when the line is not `retro: yes <m> opening`.
- Handoffs: "`handoff: keep ...` leaves it (an item without a `retro` field, any other handoff, always gets `keep`)". Source: `handoff_decision`, which returns `False` when `"retro" not in item.fields`.
- `pipelines/retro.md`: "`retro-gather.sh due` and `trigger` compare by commit order against `retro.sha`: a milestone whose every integration is at or before it is no longer due." Source: `covered` and `decide_due`.
- `pipelines/milestone.md`, `pipelines/discovery.md` and `docs/guide.md` (Pipelines, Answering questions): "`retro-gather.sh trigger` no longer prints `retro: yes` (... `retro.sha` covers every integration of the milestone)". Same source.
- `docs/guide.md` `NEXT` row: "`retro-gather.sh trigger`, which decides the two `retro` picks; and, when the pass files its handoffs, `retro-gather.sh handoff` for each `handoff` item, which keeps or deletes the retro handoff". Source: manage.md Final summary step 4 and Handoffs.
- `templates/QUESTIONS.md`: "`retro: <milestone id>` (manager only, on the milestone-close retro handoff; not glossed)". Source: `board.py:gloss`, which is applied only to `blocks`. The Handoffs rule says the manager "keeps or clears it only by `retro-gather.sh handoff`, which deletes it once every integration of that milestone is covered by the recorded retro". Source: `handoff_decision`, which also needs at least one transition.

## Pinned outputs

None.

## Bug ticket: regression at the base

Base SHA `5a52799734608cb9ae060024c866f7ab71c36823`. I ran this in scratch `regress-ENG-195` (removed afterwards) with the branch's `test_retro_gather.py` copied in:

`cd tests/acceptance && timeout 300 python3 -m unittest test_retro_gather.StateShaAliasTest test_retro_gather.DueTest.test_integration_after_the_retro_on_the_same_day_is_due_until_record_covers_it`

Result: FAILED (failures=4).

- `StateShaAliasTest`, both tests: `ok_gather`'s returncode assertion failed with `AssertionError: 1 != 0 : retro-gather.sh: .../checkpoint.json: retro.stateSha is not a known field`. That is the `{lastRun, stateSha}` bug from the ticket's Cause.
- `test_integration_after_the_retro_on_the_same_day_...`: `answer`'s returncode assertion failed (`2 != 0`, usage). The base has no deterministic due check at all; its rule was prose only. The date comparison itself is quoted below.

### Prose part

Scenario: a drive pass where every criterion is `done`, the last row was integrated after `retro.sha` (same day as the retro), and a retro handoff is open.

Base prose (`commands/manage.md` at 5a52799):

- Step 2, closing branch: "Every criterion is `done`, and `retro.lastRun` predates the last row reaching `integrated`: `retro` (in a drive, after the open-PR pass, Mode: `drive`)."
  - On a same-day integration, `lastRun` does not predate it, so no `retro` is picked and the pass falls through to **Next milestone**.
- Opening branch: "`retro` when the previous milestone has every criterion `done` and `retro.lastRun` predates its last row reaching `integrated`".
- Handoffs: "On an answer, or once its condition clears (the retro ran, `stateVersion` is current), delete it."
  - Any earlier `retro.lastRun` reads as "the retro ran", so the handoff is deleted.

Changed prose (branch tip):

- "**Retro trigger**: call, on its own (Plugin script calls), once per pass: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.sh" trigger "$PROJECT_DIR"` ... A non-zero exit (1 undecided, 2 usage) or a denied call stops the pass like "No active milestone" does, with the script's message (or the denied call, Plugin script calls, Denied call) under Needs you; it never falls through to the rules below or to **Next milestone**."
- Closing branch: "The trigger line is `retro: yes <m> closing`: `retro` (in a drive, after the open-PR pass, Mode: `drive`)."
- Opening branch: "... `retro` when the trigger line is `retro: yes <m> opening` (...); otherwise `milestone <id>` from stage 0."
- Handoffs: "The retro handoff (a terminal `retro` pick) is filed with `blocks=<m>` and `retro=<m>`, `<m>` the milestone token of the trigger's `retro: yes` line. At Final summary step 4, before filing, call for each `handoff` item `$B list` shows ... `retro-gather.sh handoff "$PROJECT_DIR" <item id>` and act on its line and nothing else ... The script is the only deleter of a retro handoff: never `$B delete` it from this paragraph, and never take the retro having run, or a `retro.lastRun` existing, as its condition clearing. ... A non-zero exit or a denied call stops the pass ..."

In the scenario:

1. `trigger` prints `retro: yes M<n> closing`, so the pass picks `retro`. This is covered by `DueTest`'s same-day case and `TriggerTest.test_closing_checks_the_active_milestone`.
2. The handoff is filed with `retro=M<n>`, and `handoff` prints `keep`.
3. After `record` moves `retro.sha` past the integration, `handoff` prints `clear ... deleted`. `trigger` then no longer picks `retro`, because `due` answers `no`.

## Mutation checks

```
at dcc9160e06bd00286c75188971f829c7046fd607 c57d21d0decea3db
```

The table was built from this run, and a rerun at the final tip gives the same line.

### Scratch and tree record

- The checks ran in scratch `mutate-ENG-195`, created with `checkout.sh scratch ... mutate-ENG-195 eng-195-retro-due-check eng-195-retro-due-check` at dcc9160. It was removed afterwards.
- No provisioning was needed: stdlib Python and git only, `codegen` and `acceptanceSetup` are empty, and there is no lockfile.
- Each break was a single text replacement applied by a driver kept outside the task checkout (`/tmp/implementer-ENG-195/`). After each test run the file was reset with `git checkout -- <file>`, then `git diff --exit-code` and a clean `status` were checked. Every one of the 93 breaks failed.
- `tree-record.sh` on the task checkout, before the scratch was created and after it was removed: empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. They match.
- An earlier round in a previous `mutate-ENG-195` scratch found two problems:
  - The `.match` break of "retro value not one id" did not fail. It was replaced by the realistic "take the first id" alternative.
  - The unreadable-board subtest left a directory behind when it failed. It now removes it in a `finally`.
  - I fixed both, amended the commit, and reran every break from scratch at dcc9160 (the table below).

### Table

`rg` = `scripts/retro-gather.sh`, `mig` = `migrations/016-board-retro.sh`. "Failed at" is the `tests/acceptance/...` line; `>` shows the helper frame it reached.

| Item | Break (file:line, change) | Rejected alternative | Failed at |
|---|---|---|---|
| test_retro_gather.py:658 assertion (`answer` rc 0) | rg:745 `due` exits 3 after printing | | test_retro_gather.py:719 > 658 |
| test_retro_gather.py:659 assertion (one line) | rg:745 `due` prints an extra line | | 719 > 659 |
| test_retro_gather.py:667 assertion (`due: <word>`) | rg:745 words `true`/`false` | | 719 > 667 |
| :672 test, :676 assertion (same-day integration is due) | rg:729-730 due iff `lastRun` < commit date of a transition | date comparison | 676 > 667 |
| :677 row (retro.sha equal to integration commit), :679 | rg:704-708 drop equality; is-ancestor against `sha^` | strict-before | 679 > 667 |
| :680 row (record pins a later commit), :686 | rg `record` keeps an existing sha (`setdefault`) | | 686 > 667 |
| :685 assertion (record rc 0) | rg `record` exits 1 after writing | | 685 |
| :688 test, :698 row 1 (later row) | rg:664-666 milestone-level transition (count of integrated rows 0 to >0) | milestone-level instead of per row | 703 > 667 |
| :698 row 2 (reopen and re-integrate) | rg:729-730 compare HEAD snapshot with the retro.sha snapshot | snapshot diff | 703 > 667 |
| :703 assertion | (the two row breaks above) | | 703 |
| :705 assertion | rg:712 `covered` returns False (no ancestor check) | | 705 > 667 (both rows) |
| :708 test, :712 assertion | rg:732 every-covered returns `True` | | 712 > 667 |
| :714 assertion (reformat is no transition) | rg:641-642 cells by fixed column index 0/2/3 | column index | 714 > 667 |
| :714 assertion, second break | rg:688-690 a transition is any added line holding the milestone and `integrated` | added diff lines | 714 > 667 |
| :716 test, :719 assertion | rg:728 no transition answers `yes` | | 719 > 667 |
| :721 assertion (working tree) | rg:699 working-tree transition dropped | working file ignored | 721 > 667 |
| :723 test, :727 assertion (archived rows count) | rg:685 `commits = []` (working file vs HEAD only) | working file only | 727 > 667 |
| :728 assertion (never integrated is not due) | rg:665 any status change of a milestone row counts | | 728 > 667 |
| :730 test, :734 row [no checkpoint] M1, M2 | rg `load_checkpoint` missing file raises Undecided | | 741 > 658 (both) |
| :734 row [empty retro] M1, M2 | rg `checkpoint_window` treats only an absent `retro` key as unset | | 741 > 658 (both) |
| :734 rows M1 (transition) | rg:721 no-sha with transition answers `no` | | 741 > 667 (both) |
| :734 rows M2 (no transition) | rg:722 no-sha without transition answers `yes` | | 741 > 667 (both) |
| :741 assertion ("no retro was recorded") | rg text replaced with "unrecorded" | | 741 (4 rows) |
| :743 test, :749 row [lastRun alone], :752 | rg `checkpoint_window` returns `(lastRun, None)` when sha is missing | | 752 |
| :749 row [sha does not resolve], :752 | rg:725-726 unresolvable sha answers `yes` | | 752 |
| :753 assertion | rg:726 message "is unknown" | | 753 |
| :754 assertion (no `due:` on error) | rg:743 prints `due: undecided` before exit 1 | | 754 (both rows) |
| :764 test, :769 row [stateSha alone], :772 | rg `checkpoint_window` returns `retro.get("sha")` (stateSha accepted, ignored) | | 772 |
| :769 row [both], :772 | rg `key` prefers `stateSha` | stateSha wins | 772 |
| :773 assertion | rg:717 `decide_due` prefers stateSha | | 773 > 667 |
| :775 test, :780 assertion | rg `record` exits 1 after writing | | 780 |
| :782 assertion (no stateSha after record) | rg `record` keeps `stateSha` (pop removed) | | 782 |
| :775 claimed case "keeps other keys" | rg `record` rebuilds data as `{"retro": ...}` only | | 782 |
| :809 test, :813 assertion | rg:728 no transition answers `yes` | | 813 |
| :814 assertion (opening checks previous) | rg:811 opening checks the active milestone | checks active | 814 |
| :816 test, :820 assertion | rg:732 every-covered returns `True` | | 820 |
| :821 assertion (closing checks active) | rg:807 closing checks the previous section | checks previous | 821 |
| :823 test, :827 assertion | rg:804 active is always the last section | | 827 |
| :830 assertion (milestone.id wins) | rg:799 `if False:` (section rule wins) | section rule wins | 830 |
| :832 test, :837 row [previous has a criterion not done] | rg:812 prev-done check skipped | | 843 |
| :837 row [no previous section] | rg:809 `at == 0` guard removed (`sections[-1]`) | | 843 |
| :841 assertion | rg:665 `became_integrated` always False | | 841 (both rows) |
| :843 assertion | (the two row breaks above) | | 843 |
| :844 assertion (reason names the active M2) | rg:810 / rg:813 reasons without the active id | | 844 (each row) |
| :846 assertion (reason names the checked M1) | rg:813 reason without the previous id | | 846 |
| :848 test, :853 assertion | rg:831-832 Undecided becomes `retro: no`, exit 0 | says `no` when undecided | 853 |
| :854 assertion | rg:726 message "is unknown" | | 854 |
| :855 assertion | rg:832 prints `retro: undecided` before exit 1 | | 855 |
| :886 assertion (keep rc 0) | rg:876-877 keep exits 3 | | 917/920 > 886 (5 rows) |
| :887 assertion (`handoff: keep`) | rg:876 `handoff: hold` | | 917/920 > 887 |
| :888 assertion (board identical on keep) | rg:876 keep path also runs `board.py delete` | | 917/920 > 888 |
| :890 test, :893 assertion (keep while due) | rg:852 `if not found:` (clears while due) | | 893 > 887 |
| :897 row [gloss with a comma] | rg:845 id read from `blocks`, refused when it holds a comma | parse `blocks` | 900 |
| :897 row [gloss naming another id] | rg:845 id from `blocks` only when it holds exactly one `M<n>` | parse `blocks` | 900 |
| :899 assertion | rg:882 clear exits 3 | | 899 (both rows) |
| :900 assertion | rg:882 `handoff: cleared` | | 900 (both rows) |
| :901 assertion ("deleted") | rg:882 `; deleted` dropped | | 901 (both rows) |
| :903 assertion (item absent) | rg:878 delete call replaced by `true` | | 903 (both rows) |
| :904 assertion (rest unchanged) | rg:882 also deletes Q7 | | 904 (both rows) |
| :907 test, :916 row [no retro field, blocks names M1] | rg:843-845 falls back to `blocks` | parse `blocks` | 917 > 887 |
| :916 row [kind other than handoff] | rg:841 `if False:` | | 917 > 887 |
| :916 row [retro value not one id] | rg:846 takes the first `M<n>` of the value | first id | 917 > 887 |
| :916 row [milestone with no transition] | rg:852 `if answer:` | none-due clears | 917 > 887 |
| :917 assertion | (the four row breaks above) | | 917 |
| :918 row [retro.sha does not resolve], :920 | rg:851 Undecided returns clear | undecided clears | 920 > 887 |
| :922 test, :925 row [item not on board], :927 | rg:872-873 missing item prints keep, exit 0 | | 927 |
| :928 assertion | rg:873 message without the qid | | 928 |
| :929 assertion | rg:872 appends a newline to the board before exit 1 | | 929 |
| :930 row [unreadable board], :937 | rg:871 read error prints keep, exit 0 | | 937 |
| :938 assertion | rg:871 message "board unreadable" | | 938 |
| :939 row [board.py delete fails], :944 | rg:880 delete rc ignored | | 944 |
| :945 assertion | rg:881 message "delete of %s failed" | | 945 |
| :946 assertion (board unchanged) | rg:880 appends to the board before exit 1 | fallback write | 946 |
| :950 test, :954 row [due n=2] | rg:736 `len(args) < 1` | | 956 |
| :954 row [due n=3] | rg:739 isdir check off | | 956 |
| :954 row [trigger n=1] | rg:824 `len(args) > 1` | | 956 |
| :954 row [trigger n=2] | rg:827 isdir check off | | 956 |
| :954 row [handoff n=2] | rg:858 `len(args) < 1` | | 956 |
| :954 row [handoff n=3] | rg:861 isdir check off | | 956 |
| :956 assertion | (the six row breaks above) | | 956 |
| :957 assertion | rg `die` prefix "error:" | | 957 (isdir rows) |
| test_board_retro_migration.py:44 assertion | mig:60 `sys.exit(1)` at the end | | mig test 79 > 44 |
| :47 test, :52 assertion | mig:51 inserts after `thread:` | | 52 |
| :53 assertion | mig:52 "ahead of thread" | | 53 |
| :55 assertion | mig:49 "retro present" | | 55 |
| :56 assertion (once) | mig:50 `continue` dropped (inserts again) | | 56 |
| :58 test, :63 assertion | mig:54 fallback at `start + 1` | | 63 |
| :65 test, :74 assertion | mig:50 `continue` dropped | | 74 |
| :75 assertion | mig:49 "retro present" | | 75 |
| :76 assertion | mig:45 "lacks the shape" | | 76 |
| :78 test, :79 assertion | mig:39 "nothing to change" | | 79 |
| :81 test, :85 assertion | templates/REPO.md:9 `stateVersion: 15` | | 85 |
| :90 assertion | mig renamed to `015-board-retro.sh` (not pending above 15) | | 90 |
| :91 assertion | mig:2 `required: yes` | | 91 |
| :94 assertion | mig:2 `required:  no` | | 94 |
| :95 assertion | mig:3 `unattended: yes` line removed | | 95 |

## Codegen, build, lint

- `codegen` and `build` are empty in REPO.md; there was nothing to run.
- `lint` (bash -n, py_compile, shellcheck -S warning; shellcheck is present): passes with zero issues.
- No stage was skipped, and every spec file I added or edited was run.
- `git diff --stat origin/main` lists only the ticket's files. Nothing was changed by a tool on its own.

## Invariant check

- **Rules agree across agents:** every Scope "Docs made untrue" statement is rewritten to call the script. I grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/` and `templates/` for `lastRun`, "retro has run", "retro ran", "before the retro", `retro.sha` and `stateSha`. No stale statement remains, and `stateSha` is named only in the script header.
- **Merging stays gated:** no PR command was added.
- **Plugin paths stay portable:** every new call uses `${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.sh`.
- **State upgrades are never skipped:** the new board field ships with migration 016 and `stateVersion` 16. The `stateSha` alias is a reader alias and needs no migration (per Scope).
- **No owner answer is lost:** `bot/` is unchanged. `handoff` deletes only on `clear`, through `board.py delete` under its lock; see the finding below.
- **Allow rules:** the existing `Bash(bash $scripts/retro-gather.sh *)` rule covers the new subcommands; `AllowRuleTest` passes.

## Unverified assumptions added

None. Every git behavior the new code relies on (`log --full-history`, `cat-file --batch`, `merge-base --is-ancestor`, `rev-parse --show-toplevel`) runs for real in the tests' scratch state repo, and `board.py` runs for real. Nothing is faked.

## Out-of-scope findings

- `scripts/retro-gather.sh` `handoff` (rg:868-881) reads the item, decides, then runs `board.py delete` as a separate locked call. An owner answer recorded on that item between the read and the delete is deleted with it.
  - The window is small, and the base prose had the same read-then-delete shape.
  - A fix would be a `board.py` delete that only removes an item still unanswered. That is a `bot/` change, outside this ticket.
- `board.py delete` runs `promote`, so on a capped board a `clear` can also open one queued item. That is board behavior, mentioned so the "every other item unchanged" acceptance case is read as tested on an uncapped board.

## Verdict
verdict: needs_review
tip: dcc9160e06bd00286c75188971f829c7046fd607
