# ENG-222 implementer 7 (rework 1)

- Ticket: ENG-222; branch eng-222-link-py-urls; tip 0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-222-link-py-urls
- `checkout.sh task` reused the checkout (no `origin/<branch>` ref existed, so no own-commit check applies). The branch already held fae26e6, which did Required fixes 1 and 2 (state leg in the REPO.md loop with a pushed file and a pre-loop `self.ok` per leg; preview cases as one named-row table `test_preview_picks_the_newest_qualifying_deployment`). I verified both in the file, and left them unchanged.

## Files touched this pass
- tests/acceptance/test_link.py: in the table row "the newest status is chosen by time, not list position", the statuses are listed pending (01) then success (05). Before, the list order matched time order, so a list-position implementation passed it. No production change.
- projects/engine/tickets/ENG-222-link-py-urls.md: Rework 1 boxes ticked.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_link.py`: 29 run, OK.
- Lint chain from REPO.md (bash -n, py_compile, test_allow_coverage, migration-check): OK. shellcheck was not run separately. No scripts changed.
- `commands.unit`: 155 run, OK (61 skipped, discord not installed).
- Codegen and build: not set.
- Invariants encoded: URL SHA is origin tip not HEAD or branch name; blob-view line count; state only links pushed, equal files inside the state dir; preview picks the newest qualifying deployment by time; exit 0 prints exactly one stdout line, exit 3 prints none and gives a stderr reason; exit 2 usage.
- No acceptance spec was added for a criterion beyond test_link.py, which is the ticket's own spec. It was run as a single file as above. `acceptanceSetup` is empty.

## Doc claims
None added or changed.

## Pre-existing tests edited
None (the file is new in this ticket).

## Pinned outputs
None.

## Mutation checks
`mutation-items.sh` run at `at fae26e6f063498372b0cc842ef0f7fb3d1568c3a 9f43e3e78c60a032`. Final tip `at 0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d b74c3d5b2c4bcd08`. The hash differs only because two data lines moved inside the preview table row (no item line or text changed). I re-ran the breaks that touch that row (M39, M38, M45) after the edit, and the rest ran before it.

Ran in scratch `mutate-ENG-222`. No provisioning was needed (stdlib only). Task checkout `tree-record.sh` before (` M tests/acceptance/test_link.py`, hash 9d278585e68aee6890c7c163956be816212ec82f) and after (same listing, same hash) match. Breaks are in `link.py` unless noted, and the break ids are from my scratch runner. "Fails" lines are `test_link.py` lines; where a helper line (55 `ok` returncode, 62 `no_url` returncode, 63 stdout, 64 stderr) is the assertion, the calling line is given first.

| Item (file:line) | Break | Failing line |
|---|---|---|
| :42 assertion n==1 | test helper called with a key absent from REPO.md | :42 |
| :55 ok returncode 0 | M14 drop fetch (b.txt not found) | :55 |
| :56 stderr empty on success (reviewer-flagged) | M01 print a note to stderr after success | :56 |
| :57 one stdout line | M55 print an extra blank line on success | :57 |
| :62 exit 3 | M18 accept line past count | :62 |
| :63 stdout empty on exit 3 | M53 print "" on stdout in the handler | :63 |
| :64 stderr reason | M54 drop the reason line | :64 |
| :82 executable | M56 `chmod -x` on link.py | :82 |
| :84 usage test, rows :88 `[]`, `["code"]`, `["code",f]`, bogus, 4 args, nodir | U1/U2/U3 `len(argv)` checks that skip one count; M49 no kind check; M50 `<3`; M51 no isdir check | :91 (each row) |
| :92 usage stdout empty | M53 | :92 |
| :93 "usage:" on stderr | M52 usage text renamed | :93 |
| :97 pr test, :98 URL | T3 `/pulls/` | :98 |
| :99 no gh call | M04b pr runs gh and ignores failure | :99 |
| :101 rows 0 / -1 / 1.5 / abc / "" / "4 2" | M03 `<0` ; P1 negative allowed; P2 float truncated; P3 digits scraped (abc, "", "4 2") | :104 (each row's own subTest) |
| :105 preview skips positive_int | M02 `positive_int` applied to pr only | :105 (all rows) |
| :109 rows host "" / repo '' / host empty / unclosed quotes / `acme/widgets#x` | M05, M07, M08; M09b `#` always a comment | :62 per row (`host ""`, `repo ''`, `host`, `"github.com`, `'acme/widgets`, `acme/widgets#x`) |
| :109 reviewer-flagged state leg | M05 state skips host/repo check | :62 rows `host ""`, `repo ''`, `host` |
| :123 claim: missing REPO.md | M06 unreadable REPO.md returns default host and repo | :62 (first half) |
| :123 claim: missing key | M07 defaults for missing keys | :62 |
| :130 claim: comment | M09 | :132 (via 55) |
| :130 claim: quotes | M10 | :132 (via 55) |
| :134 host with port | M11 | :134 (via 55) |
| :138, :142 HEAD differs | T2 drop the local-only commit | :141 (the shifted assertNotEqual) |
| :143 URL from origin tip, not HEAD or branch | M12 use HEAD; M13 branch name | :143 |
| :146, :152 fetch brings newer tip | M14 | :152 (via 55) |
| :154 rows src (dir) / nope / src/nope / ../x / /etc/passwd | M16 dir accepted; Z9 missing blob tolerated; M17b escape resolves to basename | :62 per row |
| :162 rows #L1 #L3 #L1-L3 #L2-L2 | Z1 `a<2`; Z2 `last>=count`; Z4 range from L1 rejected; Z3 `b<=a` | :166 per row |
| :166 suffix kept in URL | M24 range suffix dropped | :166 |
| :168 rows #L4 #L0 #L1-L4 #L3-L2 #L0-L2 huge | M18, M19, M23, M20, M19, Z5 clamp | :62 per row |
| :174 rows final-newline (#L2 in, #L3 and #L1-L3 out) | Z2; M21 count a final newline | :185/:189 |
| :174 rows no-final-newline (#L2, #L1-L2 in; #L3 out) | M22 count only newlines; M18 | :185/:189 |
| :174 rows empty (#L1, #L0 out) | M21; M19 | :189 |
| :174 rows blank-line (#L1 in, #L2 out) | Z6 blank lines not counted; M21 | :185/:189 |
| :191 blob, not working copy | M25 read working copy | :195 (via 62) |
| :197 and :201 space and `#` encoded | M26 no encoding; M27 `#` kept | :201 |
| :202 suffix on an encoded path | M59; M28 any `#` is a suffix | :202 |
| :203 `#L1` inside a name | M29 first `#L` parsed | :203 |
| :205, :209 fetch failure uses old ref | M15 fetch error fatal | :209 (via 55) |
| :205 claim: no ref exits 3 | M60 missing ref falls back to HEAD | :211 (via 62) |
| :215 relative and absolute | M30 absolute rejected | :219 (via 55) |
| :221, :225 symlinked state dir | M31 no realpath | :225 |
| :228 claim: last line accepted | Z2 | :230 (via 55) |
| :228 claim: line after exits 3 | M18 | :232 (via 62) |
| :228 claim: line 0 | M19 | :233 (via 62) |
| :235 rows local / missing / dir / ../ / abs outside / notes/../.. | Z8; Z9; M16; Z7 outside clamps to basename (3 rows) | :62 per row |
| :248 unpushed edit | M33 diff check dropped | :253 (via 62) |
| :255 deleted working copy | Z10 missing working copy tolerated | :258 (via 62) |
| :260 rows false / "" / yes | Z13; Z11; Z12 | :62 per row |
| :267 claims | M15; M61 (missing ref + no diff check) | :270, :273 |
| :290 list order and sha | M38 list order; M46 sha not passed | :295, :297 |
| :299 rows (a) not success skipped | M40 any success counts; M39 | :325 |
| :299 row (b) newest by time, not position | M39 (after reorder; before it passed) | :325 |
| :299 row (c) empty url skipped | M43; M44 | :325 |
| :299 row (d) environment never filters | M45 environment filter; M38 | :325 |
| :327 rows failure / empty url / `[]` / no deployments | M41; M43; M42; M48 | :62 per row (:331 loop, :335) |
| :337 gh failure not swallowed | M47 | :343 (via 62) |
| :347 allow rule | M57 | :349 |

Claim row for :299 "newest status chosen by time, not list position": the break, M39, failed only the first row before the reorder, because the second row's list order matched time order. The reorder in this pass fixes it. M39 now fails both rows at :325.

Note on equivalent mutants: dropping `state_path`'s outside check (M32) and `repo_path`'s escape check each passes alone, because the other check or git rejects the path. The rows are killed by the basename-clamp breaks (Z7, M17b), so the rows are live. The duplicate checks are not removed here.

## Verdict
verdict: needs_review
tip: 0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d
