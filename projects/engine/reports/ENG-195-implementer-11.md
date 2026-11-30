# ENG-195 implementer report 11 (Rework 1, review)

- Ticket: ENG-195 (`$PROJECT_DIR/tickets/ENG-195-retro-due-check.md`), Rework 1 Required fixes, all three ticked.
- Branch: `eng-195-retro-due-check`, tip `dbe2dc5c0259470819cf15ac6d24f548e2575d47` (one new commit on top of dcc9160).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-195-retro-due-check`.
- Base: `origin/main` at f86c3a5a8e54744ea273f847d744658a364e1eda.
- Own-commit check: skipped. Before the call, the checkout had no `origin/eng-195-retro-due-check` ref (common.md Checkouts, Skips). `checkout.sh task` printed `reused ... dcc9160`, so the tip did not move.

## Files touched (this pass)

- `commands/manage.md`: replaced the two Handoffs sentences word for word with the review's text (lines 1369-1370 and 1382-1385).
- `tests/acceptance/test_board_retro_migration.py`: the test at :81 is renamed to `test_template_is_at_least_this_migration_and_it_is_listed_pending_one_below`, and :85 now uses `assertGreaterEqual(<template stateVersion>, number)`.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_board_retro_migration.py` (single-file run, `acceptanceSetup` empty): 5 tests, OK.
  - The renamed test encodes this rule: the template's `stateVersion` is at least the migration's number, so a later bump does not break it. It also checks that the migration is listed as pending one version below.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 147 tests, OK, 56 skipped (discord.py is not installed locally, as REPO.md notes).

## Pre-existing tests edited

None. `test_board_retro_migration.py` is new on this branch. The rename and the assertion change are Rework 1 Required fix 3.

## Doc claims (this pass)

- manage.md:1370 "for a retro handoff the condition is the exception below": the following paragraph (manage.md:1372-1388) gives the retro handoff's clearing condition as the `retro-gather.sh handoff` line.
- manage.md:1382-1383 "Until the owner answers it, the script is the only deleter of a retro handoff: never `$B delete` it from this paragraph or as an item that no longer applies (Question board)": the deleter is `scripts/retro-gather.sh` `handoff`, which calls `board.py delete` only on `clear`. The "no longer applies" delete rule is at manage.md:725.
- manage.md:1384-1385 "An owner answer on it still routes, and the answered item is then deleted, as any answer is (Question board)": manage.md:703 and :722 say to `$B delete` the answered item after routing it.
- Both sentences are the review's replacement text, applied verbatim.

## Pinned outputs

None.

## Bug regression record

The Bug regression at base is unchanged from report 9 (`ENG-195-implementer-9.md`): the base SHA, the command, the failing assertion, and the prose-scenario quotes. This pass changes no script or test logic that the regression covers.

## Mutation checks

```
at dbe2dc5c0259470819cf15ac6d24f548e2575d47 02e7b5a7802fddbf
```

The hash differs from report 9's `c57d21d0decea3db` because `test_board_retro_migration.py` changed. That run prints the same item list at the same lines as report 9's. Only two items changed text: `test_board_retro_migration.py:81` (test rename) and `:85` (the assertion). I re-ran the break for those two in a new `mutate-ENG-195` scratch.

Every other row was checked in report 9 at dcc9160, and its item line and text are unchanged. Those rows are carried over below.

### Scratch and tree record

- Scratch: `checkout.sh scratch ... mutate-ENG-195 eng-195-retro-due-check eng-195-retro-due-check`, created at dbe2dc5. It was removed afterwards with `removed ...mutate-ENG-195`.
- The task checkout had no uncommitted files, so nothing was copied into the scratch.
- Provisioning: none needed. The tests use stdlib Python and git only; `codegen` and `acceptanceSetup` are empty, and there is no lockfile.
- Baseline in the scratch: the file passes, OK.
- Break: `templates/REPO.md:9` `stateVersion: 16` changed to `stateVersion: 15`. Result: `FAIL ... line 85 ... AssertionError: 15 not greater than or equal to 16`. After the break I ran `git checkout -- templates/REPO.md` and `git diff --exit-code`, which was clean.
- `tree-record.sh` on the task checkout gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, both before the scratch was created and after it was removed. They match.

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
| :81 test (renamed: template is at least this migration), :85 assertion (`assertGreaterEqual`), re-run this pass | templates/REPO.md:9 `stateVersion: 16` to `stateVersion: 15` | | 85 (`15 not greater than or equal to 16`) |
| :90 assertion | mig renamed to `015-board-retro.sh` (not pending above 15) | | 90 |
| :91 assertion | mig:2 `required: yes` | | 91 |
| :94 assertion | mig:2 `required:  no` | | 94 |
| :95 assertion | mig:3 `unattended: yes` line removed | | 95 |

I re-ran `mutation-items.sh` at the final tip dbe2dc5. It printed the same `at` line quoted above. The ticket edit (ticking the boxes) is in the state dir, not the checkout.

## Codegen, build, lint

- `codegen` and `build` are empty in REPO.md.
- `lint` (bash -n, py_compile, shellcheck -S warning): passes with zero issues.
- `git diff --stat origin/main`: 15 files. This pass added only the two files above, and no tool made changes on its own.
- No spec file was left unrun.

## Invariant check

- **Rules agree across agents:** the Handoffs paragraph now agrees with the Question board rules.
  - An answered retro handoff is deleted after routing, as manage.md:703 and :722 say for any answer.
  - Before an answer, only the script deletes it. The "no longer applies" rule (manage.md:725) is excluded for it.
- **Merging stays gated:** upheld; no PR commands were added.
- **Plugin paths stay portable:** upheld; nothing changed here.
- **State upgrades are never skipped:** upheld. The test now accepts any template `stateVersion` at or above 16 and still fails below it.
- **No owner answer is lost:** upheld. The answer still routes before it is deleted.

## Unverified assumptions added

None.

## Out-of-scope findings

None new. Report 9's handoff read-then-delete race and its `promote`-on-delete note still stand.

## Verdict
verdict: needs_review
tip: dbe2dc5c0259470819cf15ac6d24f548e2575d47
