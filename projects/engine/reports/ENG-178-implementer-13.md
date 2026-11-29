# ENG-178 implementer report 13 (Rework 1, review)

- Ticket: ENG-178, "Resume the drive after an interactive manager releases the lock" (Bug, risk high)
- Branch: `eng-178-drive-resume-after-interactive` (local only, not pushed)
- Tip: `f0b868748277c25202642c313cac1d9ff5e579c2`. It is one new commit on 73a1daf. Base `origin/main` a15e37b.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-178-drive-resume-after-interactive`
- `checkout.sh task` printed `reused ... 73a1daf`. The checkout has no `origin/<branch>` ref, so the pre-call record and the own-commit check were skipped, as common.md allows. The tip was unchanged after the call.
- Both Required-fixes boxes in Rework 1 are ticked in the ticket.

## Files touched (this commit)

- `bot/run.py` `take_request`: the request is now `os.rename`d to `f"{path}.{os.getpid()}.taken"`, then read from `taken`, then `taken` is removed. `FileNotFoundError` still returns. There is one new comment line naming the race.
- `bot/tests/test_discord.py`: new `RequestLoopTest.test_a_full_request_landing_during_the_take_of_a_lean_one_is_kept`.
- `docs/guide.md:493-495`: the review's replacement sentence, verbatim. The following sentence is unchanged.

## Tests run

- `RequestLoopTest`, with discord.py on PYTHONPATH (`/tmp/claude-implementer-ENG-178/pylib`): 14 pass.
- `commands.unit`:
  - With discord.py: 118 run, OK.
  - Without it: 118 run, OK, skipped=41.
- I added or edited no acceptance spec in this rework. `scripts/drive-loop.sh` and `tests/acceptance/test_drive_loop.py` are unchanged since 73a1daf, where implementer-11 recorded all 61 tests passing.
- What the new test encodes:
  - A full request that lands by `os.replace` on the request path after the bot has read a `lean=yes` request is not removed. That sweep still starts the lean drive it read, `("--from-answer", "--lean")`. Afterwards, exactly one request file remains (no `.taken` left), and it holds the full content.
  - The next take starts `("--from-answer",)` and leaves no file.
- One deviation from the fix's wording: the test calls `run.take_request(project, covered=False)` twice instead of running `request_loop` sweeps. A running loop could take the landed request before the "after the first sweep" assertions, so those checks would be timing-dependent. `take_request` is the function each sweep calls; the real `lock.sh` reads still run against the test's temp state dir.

## Pre-existing tests edited

None. `test_a_request_that_vanishes_before_the_remove_starts_nothing` still patches `os.remove` to raise `FileNotFoundError`. It passes unchanged, because that error is caught in the same `try` that now holds the rename.

## Doc claims (added or changed)

- `bot/run.py:213` comment: "Renamed before the read: a request replaced by name after a read would be removed unread." This is true for the read-then-remove-by-name alternative: break L1 below restores it, and the new test then fails at td:799.
- `docs/guide.md:493-495`: "A lean drive that stops for an interactive session waiting for the lock, or that the bot starts while an interactive manager holds the project, resumes lean: its drive request carries `lean=yes`, and the bot starts it with `--lean`." This is the review's text. Evidence:
  - The yield stops call `leave_request` with `lean` set (`drive-loop.sh` yield block).
  - The held-interactive branch handles only a `--from-answer` start, which only the bot makes; the bot adds `--lean` for a `lean=yes` request (`run.py:226`).

## Pinned outputs

None.

## Bug regression

- The flagged behavior is 73a1daf's read-then-remove-by-name (`open(path)`, `f.read()`, `os.remove(path)`). Break L1 puts exactly that code back in the mutate scratch at f0b8687. The new test then fails at td:799 (`requests() == [name]`): after the first take no request file remains, the 0-files case the review predicted. Before that, td:798 passes, because the lean start comes from the old content.
- I did not run the new test at base a15e37b; this is a corrective pass on the bot take. The base regression records for the ticket's own criteria stand in implementer-11.

## Mutation checks

- The checks ran in scratch `mutate-ENG-178`, a clone of the branch at f0b8687. The task tree was clean after the commit, so there was nothing to copy in.
- Provisioning: the repo has no lockfile install. discord.py came from the scratch-dir install `/tmp/claude-implementer-ENG-178/pylib` through PYTHONPATH. `commands.codegen` and `commands.acceptanceSetup` are empty.
- Unbroken baseline in the scratch: `RequestLoopTest` OK.
- Driver: `/tmp/claude-implementer-ENG-178/mut13.py`, with the breaks in `muts13.py`. Each break is applied, one test runs, then `git checkout -- <file>` and `git diff --exit-code`. Every break reported `clean=True`, and every one failed.
- `tree-record.sh` on the task checkout:
  - before the scratch: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing;
  - after the scratch was removed: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty listing.
  - The two match.
- What was re-run and what was carried:
  - All `bot/tests/test_discord.py` items were re-run at f0b8687, because `take_request` changed.
  - The `tests/acceptance/test_drive_loop.py` items cover `scripts/drive-loop.sh`. Neither file changed since 73a1daf, and the line numbers are the same. Their rows are carried from implementer-11, which ran them at 73a1daf.
- Line 595 in the failure traces is the `quiescent` wrapper frame; the line given is the test body's own.

Line numbers are at tip f0b8687. Abbreviations: run = `bot/run.py`, dl = `scripts/drive-loop.sh`, lock = `scripts/lock.sh`, td = `bot/tests/test_discord.py`, ta = `tests/acceptance/test_drive_loop.py`.

### Re-run at f0b8687

| Item | Break | Failed at |
|---|---|---|
| td:761 test (claim: a full request landing during the take of a lean one is kept); the reviewed behavior | run:215-218 read `path` and `os.remove(path)` (the 73a1daf code) | td:799 |
| td:772 assertion (precondition: the request is lean) | fixture: td:769 writes `full` in place of `lean` (the assertion guards the data, so the break is the data) | td:772 |
| td:773 assertion (precondition: one request file before) | fixture: a stray `<request>.stray` file added after td:769 | td:774 (td:773 shifted by the inserted line) |
| td:798 assertion (lean start) | run:226 `--lean` never added | td:798 |
| td:799 assertion (one file after) | run:215-218 read then remove by name; also run:218 `os.remove(taken)` dropped (the `.taken` file stays) | td:799 (both breaks) |
| td:801 assertion (full content kept) | run:218 `os.replace(taken, path)` (the taken lean request is put back over the full one) | td:801 |
| td:803 assertion (second start full) | run:221 a `source == "Discord"` request returns without a start | td:803 |
| td:804 assertion (no file after the second take) | run:218 `taken` removed only when `request_lean(text)` | td:804 |
| td:743 test (claim: lean request starts lean, any other full) | run:226 `--lean` never added (the base) | td:757, row lean=yes |
| td:752 row lean=yes | run:226 `--lean` never added | td:757, that row only |
| td:752 row plain drive-loop request | run:152 lean whenever `source=drive-loop` | td:757, rows plain and lean=no |
| td:752 row lean=no | run:152 any `lean` key counts (alternative: key present, not value yes) | td:757, that row only |
| td:752 row garbage | run:152 `"lean" in text and "yes" in text` | td:757, rows garbage and binary |
| td:752 row binary | run:152 `"lean=yes" in text` (alternative: substring, not the parsed field) | td:757, that row only |
| td:757 assertion | run:226 `--lean` never added | td:757 |
| td:836 assertion (lock helper rc) | lock release exits 1 | td:836 (via :879, :844), row "interactive holder that releases" |
| td:856 test (claim: waits while held or waited for) | run:184 `kind == "nope"` | td:877, rows 1-2 |
| td:865 row interactive holder that releases | lock release exits 1 | td:836, that row only |
| td:865 row lease lapses | run:178 the record file is read, ignoring the lease (alternative) | td:881, that row only |
| td:865 row yield with the lock free | run:192 yield ignored (`if False`) | td:877, rows 3-4 |
| td:865 row yield with a drive-loop holder | run:189 yield checked only when free | td:877, that row only |
| td:865 row drive-loop holder, no yield | run:184 any holder blocks (alternative) | td:881, rows 4-5 |
| td:874 assertNoLogs | run:194 `if True:` warn | td:874, all rows |
| td:877 assertion | run:184 `kind == "nope"` | td:877 |
| td:878 assertion | run:208-219 lock checked after the take (alternative) | td:878, rows 1-4 |
| td:881 assertion | run:184 any holder blocks | td:881 |
| td:882 assertion | run:215-218 dedupe by content in place of the take | td:882, all rows |
| td:884 test (claim: a failed read does not hold back) | run:187 status failure drops the request | td:903, rows 1-3 |
| td:892 row status exits 1 | run:179 nonzero status blocks | td:903, that row only |
| td:892 row not JSON | run:181 JSON error blocks | td:903, that row only |
| td:892 row not a record | run:182 record check `if False` | td:903, that row only |
| td:892 row yield-requested exits 2 | run:196 non-0/3 exit blocks | td:903, that row only |
| td:900 assertLogs | run:187 warning replaced by `pass` | td:900, rows 1-3 |
| td:903 assertion | run:187 status failure drops the request | td:903 |
| td:904 assertion | run:215-218 content dedupe | td:904, all rows |
| td:906 test (claim: resumes once the holder releases) | run:221 requests with source=drive-loop ignored | td:927 |
| td:922 assertion | run:184 `kind == "nope"` | td:922 |
| td:923 assertion | run:208-219 lock checked after the take | td:923 |
| td:927 assertion | run:221 drive-loop requests ignored | td:927 |
| td:928 assertion | run:215-218 content dedupe | td:928 |

### Carried from implementer-11 (dl and ta unchanged since 73a1daf)

| Item | Break | Failed at |
|---|---|---|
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
| ta:666 test (claim: lean loop leaves a lean request) | dl:143 lean line never written | ta:674, lean rows |
| ta:669 rows `--lean` (3 exits) | dl:143 lean line never written | ta:674, each lean row |
| ta:669 rows without `--lean` (3 exits) | dl:143 lean line always written | ta:674, each full row |
| ta:672 assertion rc | dl:685 `status=1` after the write | ta:672, yield rows |
| ta:673 assertion passes | dl:537 in-loop yield check `if false` | ta:673, "yield before pass 2" rows |
| ta:674 assertion content | dl:143 lean line never written | ta:674 |
| ta:676 test (claim: never downgraded) | dl:148 `ln` replaced by `mv -f` (alternative: plain replace) | ta:699, lean rows |
| ta:689 rows lean over a present full request (held, yield 1) | dl:148 `mv -f` | ta:699, those rows |
| ta:689 row lean, full lands before the create (yield 2) | dl:148 `[[ -e $request ]] \|\| mv -f` (alternative: check, then replace) | ta:699, that row only |
| ta:689 rows full over lean (present at held and yield 1; landing at yield 2) | dl:144 full write is no-clobber `ln` (alternative: keep the lean one) | ta:701, those three rows |
| ta:696 assertion rc 0 | dl:148 path taken counts as a failure | ta:696, lean rows |
| ta:697 assertion one write | dl:148 lean skips the create when the path exists | ta:697, lean rows 1-2 |
| ta:699 assertion content kept | dl:148 `mv -f` | ta:699 |
| ta:701 assertion content replaced | dl:144 no-clobber full write | ta:701 |
| ta:703 test (claim: failed write reported) | dl:154 stderr line removed (silent) | ta:711, all 6 rows |
| ta:706 rows (3 exits x lean/full) | dl:154 line removed; for the lean rows also dl:148 `ln ... \|\| true` | ta:711, all rows; ta:710, lean rows |
| ta:709 assertion write attempted | dl:142 `&& false` before the write | ta:709, all rows |
| ta:710 assertion rc 1 | dl:155 `exit 0` in place of `return 1`; dl:148 `\|\| true` | ta:710 |
| ta:711 assertion stderr line | dl:154 line removed | ta:711 |
| ta:713 assertion nothing left | dl:153 temp-file cleanup removed | ta:713, all rows |

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (`commands.lint`, with shellcheck present): passed.
- `git diff --stat 73a1daf` names only `bot/run.py`, `bot/tests/test_discord.py`, and `docs/guide.md`. No tool-made changes.
- No stage was skipped. I did not run the acceptance suite (acceptance-test owns it), and I edited no acceptance spec.

## Invariant check

- No owner answer is lost (`bot/**`): upheld, and strengthened. A request that lands during a take is no longer deleted unread, so a full request is never consumed as a lean one. The QUESTIONS.md paths are untouched.
- Rules agree across agents: no `agents/`, `commands/`, `pipelines/`, or `references/` file states the take or the lean resume.
- Merging stays gated: no PR step was added.
- Plugin paths stay portable: no `commands/` edit.
- State upgrades: the change adds no state file format; `.taken` is a transient private name that only `take_request` creates and removes.

## Unverified assumptions added

None. The test uses the real `os.rename` and `os.replace` on a temp state dir. It wraps only `open`, to land a request at a set moment.

## Out-of-scope findings

- A `<request>.<pid>.taken` file is left behind if the bot dies between the rename and the remove. Its request is then lost. Before this change, the same crash between the read and the remove would have left the request at the path. The window is one small file read; I noted it and did not handle it. The bot sees no such file, because it reads only the exact request path.

## Verdict
verdict: needs_review
tip: f0b868748277c25202642c313cac1d9ff5e579c2
