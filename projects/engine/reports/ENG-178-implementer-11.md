# ENG-178 implementer report 11 (after Re-spec 3)

- Ticket: ENG-178, "Resume the drive after an interactive manager releases the lock" (Bug, risk high)
- Branch: `eng-178-drive-resume-after-interactive` (local only, not pushed)
- Tip: `73a1dafc581cc21e75a59de5a0ad0f9664336495`. It is one new commit on 8183806, which stands as Re-spec 3 says. Base `origin/main` a15e37b.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-178-drive-resume-after-interactive`
- `checkout.sh task` printed `reused ... 8183806`. There is no `origin/<branch>`, so the pre-call record and the own-commit check were skipped, as common.md allows. The tip was unchanged after the call.

## Files touched (this commit)

- `scripts/drive-loop.sh`: changes to `leave_request`:
  - A `--lean` loop writes a `lean=yes` line.
  - A loop without `--lean` still replaces the request with `mv -f`, as before.
  - A `--lean` loop creates the request with `ln` (a hard link of the temp file). If the link fails and the path exists, the write counts as success and the existing request is left as it is.
  - Any other failure prints `drive-loop.sh: could not write the drive request <path>; the drive will not resume from it` on stderr and returns 1.
  - Both call sites are now `leave_request || exit 1`.
  - The header Drive request paragraph is updated.
- `bot/run.py`: new `request_lean`. `take_request` reads the content once and starts with `--from-answer --lean` when the content has `lean=yes`, otherwise with `--from-answer` alone. Updated: the module docstring sentence, the `take_request` docstring, and the `request_source` docstring.
- `bot/tests/test_discord.py`: new `RequestLoopTest.test_a_lean_request_starts_a_lean_drive_and_any_other_a_full_one`.
- `tests/acceptance/test_drive_loop.py`:
  - The `MV_SHIM` became `WRITE_SHIM`, installed as both `mv` and `ln`. It adds `LAND_FIRST`, a request that lands just before the real command, and `FAIL_REQUEST`, a command that fails without touching the request.
  - New helpers: `end_at`, `own_request`, `read_request`.
  - New tests: `test_a_lean_loop_leaves_a_lean_request`, `test_a_full_request_is_never_downgraded`, `test_a_failed_request_write_is_reported`.
- `docs/guide.md`: the Manager locks yield sentence, plus two sentences added to the `--lean` paragraph.

## Tests run

- `RequestLoopTest`, with discord.py on PYTHONPATH from `/tmp/claude-implementer-ENG-178/pylib`: 13 pass.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`):
  - With discord.py: 117 run, OK.
  - Without it: 117 run, OK, skipped=40.
- Acceptance spec `tests/acceptance/test_drive_loop.py`, which I edited:
  - `commands.acceptanceSetup` is empty.
  - Single-file command: `cd tests/acceptance && timeout 590 python3 -m unittest test_drive_loop`. 61 tests pass (171 s), on the committed tree. That includes the pre-existing case where a held flock makes `--from-answer` touch `.rerun`.
  - `DeferredDriveTest` alone: 7 pass.
- `tests/acceptance/test_control.py`: not edited. I ran it single-file to confirm the `control.py` content pin still holds: OK.
- Invariants the new tests encode:
  - A `--lean` loop's request, at the held-interactive exit and at each yield stop, carries `lean=yes`. A loop without `--lean` writes exactly `at=`/`source=drive-loop`.
  - The bot starts `lean=yes` with `--lean`. Anything else, including `lean=no`, garbage, or binary content holding the bytes `lean=yes`, starts with `--from-answer` alone.
  - A lean write never changes a full request that is present, or one that lands just before the create. It exits 0, and no temp file is left.
  - A full write replaces a lean request, whether present or landing.
  - A failed write, of either kind, at any of the three exits: exit 1, the stderr line naming the request path, no request and no temp file left. For a lean create, a real failure (the path is absent) is told apart from the path being taken.

## Pre-existing tests edited

None that exist at base. On this branch's own earlier tests, `DeferredDriveTest.scratch` and `env` now install the shim as `ln` too and pass `REAL_LN`. Scope's test rule asks for this: "a test that observes the request write through a shim ... also observes the lean create". No assertion changed.

## Doc claims (added or changed in this commit)

- `scripts/drive-loop.sh` header: "Drive request: the file control.py leaves (<state>/drive-<key>.request, here with source=drive-loop, plus lean=yes from a --lean loop), from which the question bot starts the loop again, with --lean for lean=yes, once no interactive manager holds or waits for the lock." True by `leave_request` (line 143 printf), `run.py:take_request` (line 223), and `interactive_wait`.
- Header: "A request without lean=yes is a full drive and wins: a loop without --lean replaces any request atomically, and a --lean loop creates one only where none exists (a hard link), leaving one already there as it is." True by `leave_request` lines 144 and 148, and `run.py:request_lean`.
- Header: "A write that fails prints a stderr line naming the request path and exits 1." True by `leave_request` line 154 and `leave_request || exit 1` at lines 177 and 685.
- `drive-loop.sh:147` comment: "A lean request never replaces one already there: ln fails rather than overwrite." True by `ln` without `-f`.
- `bot/run.py` module docstring: "... and one with a lean=yes line starts a --lean drive." True by `take_request` line 223. The `covered` boot drive is a full drive and swallows the request either way.
- `run.py:request_source`: "The source= value of a drive request, or unknown, for the log line." True: it is used only in the log strings in `take_request`.
- `run.py:request_lean`: "Whether a drive request asks for a --lean drive (a lean=yes line, which drive-loop.sh --lean writes)."
- `run.py:take_request`: "... then starts a drive for it unless covered, lean when it has lean=yes."
- `docs/guide.md:298-300`: "The stopped drive leaves a drive request, from which the question bot starts it again once the lock is released: a `--lean` drive resumes lean unless a full request (an answer or `/drive`) is waiting too." True by `leave_request` and `take_request`.
- `docs/guide.md:493-496`: "A lean drive that stops for, or meets, an interactive manager resumes lean: its drive request carries `lean=yes`, and the bot starts it with `--lean`. A full request (left by an answer or `/drive`) waiting at the same time wins, and the drive resumes in full." True by the same code. "Left by an answer" covers `answered_in`: it starts a full `--from-answer` loop, which leaves a full request at the held-interactive exit, or `control.py`'s request.

## Pinned outputs

None.

## Bug regression at base

- Scratch `regress-ENG-178` at base a15e37b4c77ebbe2f33e98f2541e98126a225aa7, with both test files copied in. Command: `cd tests/acceptance && timeout 400 python3 -m unittest test_drive_loop.DeferredDriveTest.test_a_lean_loop_leaves_a_lean_request test_drive_loop.DeferredDriveTest.test_a_full_request_is_never_downgraded test_drive_loop.DeferredDriveTest.test_a_failed_request_write_is_reported`. Result: FAILED (failures=18), with no request ever written:
  - all 6 lean-loop rows at :674;
  - all 6 precedence rows at :697;
  - all 6 failure rows at :709.
- The same scratch with `scripts/drive-loop.sh` and `bot/run.py` at 8183806 (the behavior the review flagged). Same command: FAILED (failures=12):
  - the three `--lean` rows of the lean test at :674 (no `lean=yes`);
  - the three `--lean` precedence rows at :699 (the full request was replaced);
  - all six failure rows at :711 (no stderr line).
  - The full-loop rows pass there, as expected.
- `cd bot/tests && PYTHONPATH=<pylib> timeout 120 python3 -m unittest discover -s . -p test_discord.py -k test_a_lean_request_starts`: the `lean=yes` row fails at test_discord.py:757 (started without `--lean`). This holds with run.py at both 8183806 and a15e37b.
- The scratch was removed.

## Mutation checks

- The checks ran in scratch `mutate-ENG-178`, a clone of the branch at 73a1daf. The task tree was clean, so there was nothing to copy.
- Provisioning: the repo has no lockfile install. discord.py came from `/tmp/claude-implementer-ENG-178/pylib` through PYTHONPATH, a scratch-dir install. `commands.codegen` and `commands.acceptanceSetup` are empty.
- Unbroken baseline in the scratch: RequestLoopTest OK; DeferredDriveTest OK.
- Driver: `/tmp/claude-implementer-ENG-178/mut11.py`, with the breaks in `muts11.py`. Each break is applied, one test runs, then `git checkout -- <file>` and `git diff --exit-code`. Every break reported `clean=True`, and every one failed.
- `tree-record.sh` on the task checkout:
  - before the scratch: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing;
  - after the scratch was removed: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty listing.
  - The two match.

Line numbers are at tip 73a1daf. Abbreviations: run = `bot/run.py`, dl = `scripts/drive-loop.sh`, lock = `scripts/lock.sh`, td = `bot/tests/test_discord.py`, ta = `tests/acceptance/test_drive_loop.py`.

| Item | Break | Failed at |
|---|---|---|
| td:743 test (claim: lean request starts lean, any other full) | run:223 `--lean` never added (the base) | td:757, lean=yes row |
| td:752 row lean=yes | run:223 `--lean` never added | td:757, that row only |
| td:752 row plain drive-loop request | run:152 lean whenever `source=drive-loop` | td:757, rows plain and lean=no |
| td:752 row lean=no | run:152 any `lean` key counts (alternative: key present, not value yes) | td:757, that row only |
| td:752 row garbage | run:152 `"lean" in text and "yes" in text` | td:757, rows garbage and binary |
| td:752 row binary | run:152 `"lean=yes" in text` (alternative: substring, not the parsed field) | td:757, that row only |
| td:757 assertion | run:223 `--lean` never added | td:757 |
| td:791 assertion (lock helper rc) | lock release exits 1 | td:791 (via :834, :799), row "interactive holder that releases" |
| td:811 test (claim: waits while held or waited for) | run:184 `kind == "nope"` | td:832, rows 1-2 |
| td:820 row interactive holder that releases | lock release exits 1 | td:791, that row only |
| td:820 row lease lapses | run:178 the record file is read, ignoring the lease (alternative) | td:836, that row only |
| td:820 row yield with the lock free | run:192 yield ignored | td:832, rows 3-4 |
| td:820 row yield with a drive-loop holder | run:188 yield checked only when free | td:832, that row only |
| td:820 row drive-loop holder, no yield | run:184 any holder blocks (alternative) | td:836, rows 4-5 |
| td:829 assertNoLogs | run:194 `if True:` warn | td:829, all rows |
| td:832 assertion | run:184 `kind == "nope"` | td:832 |
| td:833 assertion | run:208-217 lock checked after the remove (alternative) | td:833, rows 1-4 |
| td:836 assertion | run:184 any holder blocks | td:836 |
| td:837 assertion | run:215 dedupe by content instead of remove | td:837, all rows |
| td:839 test (claim: a failed read does not hold back) | run:187 status failure drops the request | td:858, rows 1-3 |
| td:847 row status exits 1 | run:179 nonzero status blocks | td:858, that row only |
| td:847 row not JSON | run:181 JSON error blocks | td:858, that row only |
| td:847 row not a record | run:182 record check `if False` | td:858, that row only |
| td:847 row yield-requested exits 2 | run:196 non-0/3 exit blocks | td:858, that row only |
| td:855 assertLogs | run:187 warning replaced by `pass` | td:855, rows 1-3 |
| td:858 assertion | run:187 status failure drops the request | td:858 |
| td:859 assertion | run:215 content dedupe | td:859, all rows |
| td:861 test (claim: resumes once the holder releases) | run:218 requests with source=drive-loop ignored | td:882 |
| td:877 assertion | run:184 `kind == "nope"` | td:877 |
| td:878 assertion | run:208-217 lock checked after the remove | td:878 |
| td:882 assertion | run:218 drive-loop requests ignored | td:882 |
| td:883 assertion | run:215 content dedupe | td:883 |
| ta:570 assertion (hold helper) | lock prints `ACQUIRED!` | ta:570, both rows |
| ta:572 test (claim: held lock under --from-answer); base | dl:175-180 interactive branch deleted (the base) | ta:589, interactive row |
| ta:582 row interactive holder | dl:177 `leave_request` removed | ta:591, that row |
| ta:582 row drive-loop holder | dl:181 `leave_request` added in the non-interactive branch (alternative: any holder defers) | ta:591, that row |
| ta:586 assertion rc | dl:179 `exit 1` | ta:586 |
| ta:587 assertion no session | dl:176 a `"$claude" -p` session added | ta:587 |
| ta:589 assertion line | dl:175-180 branch deleted | ta:589 |
| ta:590 assertion no "routes the answer" | dl:178 line gains "; it routes the answer" | ta:590 |
| ta:591 assertion request exists | dl:177 `leave_request` removed | ta:591 |
| ta:592 assertion locks at write | dl:176-177 write moved before `exec 9>&-` (alternative) | ta:592 |
| ta:595 assertion content | dl:143 `source=bot` | ta:595 |
| ta:597 test (claim: second deferral replaces) | dl:144 `mv -fb` | ta:604 |
| ta:602 assertion rc | dl:141 `[[ -e $request ]] && return 1` | ta:602 |
| ta:603 assertion two writes | dl:141 `[[ -e $request ]] && return 0` (alternative: keep) | ta:603 |
| ta:604 assertion one file | dl:144 `mv -fb` | ta:604 |
| ta:606 test (claim: request after releasing locks) | dl:680-685 write before the release (alternative) | ta:622, rows 1-2 |
| ta:613 row yield before pass 1 | dl:530 `yielded=0` | ta:621, that row |
| ta:613 row yield before pass 2 | dl:540 `yielded=0` | ta:621, that row |
| ta:613 row normal end | dl:684 `if true` | ta:621, that row |
| ta:619 assertion rc | dl:685 `status=1` after the write | ta:619, rows 1-2 |
| ta:620 assertion passes | dl:537 in-loop yield check `if false` | ta:620, row 2 |
| ta:621 assertion request exists | dl:685 replaced by `:` (the base) | ta:621, rows 1-2 |
| ta:622 assertion locks at write | dl write before the release; also a write between `trap - EXIT` and `exec 9>&-` | ta:622, rows 1-2 (both breaks) |
| ta:624 test (claim: loses no request) | dl write moved before the release | ta:635 |
| ta:630 assertion rc | dl:685 `status=1` | ta:630 |
| ta:632 assertion nested start | dl:163 `exit 1` on a held flock | ta:632 |
| ta:634 assertion the sweep ran | dl:685 replaced by `:` (the base) | ta:634 |
| ta:635 assertion request present | dl write moved before the release | ta:635 |
| ta:662 assertion (read_request: one file, no temp) | dl:149 `rm -f "$tmp"` after the link dropped | ta:662 (via :674), lean rows |
| ta:666 test (claim: lean loop leaves a lean request) | dl:143 lean line never written (the 8183806 behavior) | ta:674, lean rows |
| ta:669 rows `--lean` (3 exits) | dl:143 lean line never written | ta:674, each lean row |
| ta:669 rows without `--lean` (3 exits) | dl:143 lean line always written | ta:674, each full row |
| ta:672 assertion rc | dl:685 `status=1` after the write | ta:672, yield rows |
| ta:673 assertion passes | dl:537 in-loop yield check `if false` | ta:673, "yield before pass 2" rows |
| ta:674 assertion content | dl:143 lean line never written | ta:674 |
| ta:676 test (claim: never downgraded) | dl:148 `ln` replaced by `mv -f` (alternative: plain replace) | ta:699, lean rows |
| ta:689 rows lean over a present full request (held, yield 1) | dl:148 `mv -f` (plain replace) | ta:699, those rows |
| ta:689 row lean, full lands before the create (yield 2) | dl:148 `[[ -e $request ]] \|\| mv -f` (alternative: check, then replace) | ta:699, that row only (rows 1-2 fail at :697) |
| ta:689 rows full over lean (present at held and yield 1; landing at yield 2) | dl:144 full write is no-clobber `ln` (alternative: keep the lean one) | ta:701, those three rows |
| ta:696 assertion rc 0 | dl:148 path taken counts as a failure (no `[[ -e ]]`) | ta:696, lean rows |
| ta:697 assertion one write | dl:148 lean skips the create when the path exists | ta:697, lean rows 1-2 |
| ta:699 assertion content kept | dl:148 `mv -f` | ta:699 |
| ta:701 assertion content replaced | dl:144 no-clobber full write | ta:701 |
| ta:703 test (claim: failed write reported); 8183806 behavior | dl:154 stderr line removed (silent) | ta:711, all 6 rows |
| ta:706 rows (3 exits x lean/full) | dl:154 line removed; for the lean rows also dl:148 `ln ... \|\| true` (alternative: any failure is success) | ta:711, all rows; ta:710, lean rows |
| ta:709 assertion write attempted | dl:142 `&& false` before the write | ta:709, all rows |
| ta:710 assertion rc 1 | dl:155 `exit 0` in place of `return 1`; dl:148 `\|\| true` | ta:710 |
| ta:711 assertion stderr line | dl:154 line removed | ta:711 |
| ta:713 assertion nothing left | dl:153 temp-file cleanup removed | ta:713, all rows |

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (`commands.lint`, shellcheck at /usr/bin/shellcheck): passed on the committed tree.
- `git diff --stat 8183806` names only the five files above. No tool-made changes.
- No stage was skipped. I did not run the whole acceptance suite (acceptance-test owns it).

## Invariant check

- No owner answer is lost (`bot/**`): upheld.
  - A request is still never removed while it would be spent at the lock.
  - A lean create never overwrites a full request.
  - A failed write now leaves evidence in `drive-loop.log` (stderr) and a non-zero exit.
- Rules agree across agents: no `agents/`, `commands/`, `pipelines/`, or `references/` file states the request format or the lean resume.
- Merging stays gated: no PR step was added.
- Plugin paths stay portable: no `commands/` edit.
- State upgrades: the change is the additive `lean=yes` key in an existing state file. The design names it as additive, `control.py` is unchanged, and the bot treats a request without it as before. No migration.

## Unverified assumptions added

None. The no-clobber create uses the real `ln`, which fails on an existing target, in every test. The shim fakes only a failing command (`FAIL_REQUEST`) and a request landing mid-write (`LAND_FIRST`).

## Out-of-scope findings

- The `covered` boot-drive rule in `take_request` drops a `lean=yes` request in favor of the boot drive, which is a full drive. That matches the "full wins" rule, so it is noted only for completeness.
- The `RequestLoopTest` dotted-name selection issue from report 7 still stands (use `-k`).

## Verdict
verdict: needs_review
tip: 73a1dafc581cc21e75a59de5a0ad0f9664336495
