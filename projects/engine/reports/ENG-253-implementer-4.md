# ENG-253 implementer report 4

- Ticket: ENG-253. Branch: `eng-253-backlog-py-match-tag-tally`. Tip: `fd7fc6472fc7b797c360cc36e26d4604e802ba30` (one commit on `origin/main` 3ddccee5).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-253-backlog-py-match-tag-tally`

## Files touched

- `scripts/backlog.py` (new): `match`, `tag`, `tally`; header states the contract; `tag()` importable.
- `scripts/next.py`: `TAG` deleted; `read_state` uses `backlog.tag`.
- `scripts/run-pass.py`: `TAG` deleted; the prescan backlog check uses `backlog.tag`. It puts its own directory on `sys.path` before `import backlog`, because `test_run_pass.py` loads the file by path and a bare import failed there (6 tests).
- `tests/acceptance/test_backlog.py` (new): 18 tests on `ScratchCase`; a real `board.py` builds QUESTIONS.md.
- `commands/manage.md`: Backlog intake calls `backlog.py match`, `tag`, `tally`; the section shrank about 1.1 KB (169049 to 167998 bytes), well short of the ~4 KB aim, which is not a gate. Tag meanings, Triage, Follow-ups, Intake placement, the evidence-merge sentence, and the per-item `triage:` lines are kept.
- `pipelines/discovery.md`, `pipelines/retro.md`, `pipelines/standalone.md`: call or point to `backlog.py match`.
- `agents/discovery.md`: points at the `scripts/backlog.py` header.

## Tests

- `test_backlog.py`: 18 pass. Invariants: the match table row by row; flat symbol comparison once a file is shared; Source line read for ids only; first-match order (bullet, ticket, board); closed tickets skipped and other projects read; answered board items skipped and queued ones compared; board off or missing; exit 2 with empty stdout on a malformed graph row and on usage errors; tag leftmost on the first line only; tally exact line and bad arguments.
- Acceptance spec file added: `tests/acceptance/test_backlog.py`. Command: `python3 -m unittest discover -s tests/acceptance -p test_backlog.py` (no `acceptanceSetup` set). Result: 18 OK.
- Also run: `test_next.py` 58 OK; `test_run_pass.py` 112 OK; `test_allow_coverage.py` 19 OK; `test_load_budget.py` 4 OK; `bot/tests` 160 OK (63 skipped, discord.py absent); `migration-check.sh` clean; `py_compile` of `bot scripts tests` clean. `test_next.py:66` (`test_tag_off_the_first_line_or_bullet_is_not_an_item`) already covers the multi-line bullet whose second line holds a tag. `run-pass.py` scans only `- ` lines, so that half of criterion 8 cannot be observed differently.
- Pre-existing tests edited: none.

## Doc claims

- `scripts/backlog.py` header: every sentence was reread against `matches`, `Facts`, `bullets`, `tickets`, `board_items`, `tag`, `tally`, and `main`.
- `commands/manage.md` Backlog intake: "Exit 2: the state is unreadable; log an `issue:` line and file the finding." The exit-2 half is `backlog.py main`. The "log an `issue:` line and file" action is my choice for a case the ticket leaves open; it follows the manager's existing `issue:` convention.
- `agents/discovery.md`: "the match rule in the header of `${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py`" is true; the header has a "Match rule" section.

## Pinned outputs

None.

## Mutation checks

Breaks ran in the `mutate-ENG-253` scratch, with a driver script outside the checkout. No provisioning commands were needed (stdlib only; no install or codegen). Each break was reset with `git checkout -- <file>` and `git diff --exit-code`. `tree-record.sh` on the task checkout before and after: an empty status listing and hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, so they match. The scratch was removed afterward.

`at fd7fc6472fc7b797c360cc36e26d4604e802ba30 71b759384b2b2adf`

One row per item the run lists, then claim rows for what each test name or table row claims. The break column names the change in `scripts/backlog.py` unless it says otherwise. The failing-line cell is the assertion that failed on that break in its own subtest or test.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_backlog.py:58 | backlog.py main: `return 0` to `return 1` | tests/acceptance/test_backlog.py:58 |
| tests/acceptance/test_backlog.py:63 | matches() returns False first; every `match` row fails | tests/acceptance/test_backlog.py:98 |
| tests/acceptance/test_backlog.py:95 | matches() returns True first; every `file` row fails | tests/acceptance/test_backlog.py:98 |
| tests/acceptance/test_backlog.py:98 | matches() returns True first (rows: nothing shared, no file and no id, different issue, ...) | tests/acceptance/test_backlog.py:98 |
| tests/acceptance/test_backlog.py:102 | tickets(): drop Source from the id text | tests/acceptance/test_backlog.py:112 |
| tests/acceptance/test_backlog.py:111 | tickets(): read files from Source too | tests/acceptance/test_backlog.py:112 |
| tests/acceptance/test_backlog.py:112 | tickets(): drop Source from the id text | tests/acceptance/test_backlog.py:112 |
| tests/acceptance/test_backlog.py:114 | Facts._read_ids: drop run-URL ids | tests/acceptance/test_backlog.py:117 |
| tests/acceptance/test_backlog.py:117 | Facts._read_ids: drop run-URL ids | tests/acceptance/test_backlog.py:117 |
| tests/acceptance/test_backlog.py:119 | tickets(): `Facts(scope, ...)`, title dropped from files and symbols | tests/acceptance/test_backlog.py:125 |
| tests/acceptance/test_backlog.py:125 | tickets(): `Facts(scope, ...)`, title dropped | tests/acceptance/test_backlog.py:125 |
| tests/acceptance/test_backlog.py:126 | tickets(): `scope = ""` | tests/acceptance/test_backlog.py:126 |
| tests/acceptance/test_backlog.py:127 | tickets(): `scope = body` (whole file compared) | tests/acceptance/test_backlog.py:127 |
| tests/acceptance/test_backlog.py:129 | tickets(): title dropped from the id text | tests/acceptance/test_backlog.py:132 |
| tests/acceptance/test_backlog.py:132 | tickets(): title dropped from the id text | tests/acceptance/test_backlog.py:132 |
| tests/acceptance/test_backlog.py:133 | tickets(): Scope dropped from the id text | tests/acceptance/test_backlog.py:133 |
| tests/acceptance/test_backlog.py:135 | match(): tickets looped before bullets | tests/acceptance/test_backlog.py:140 |
| tests/acceptance/test_backlog.py:138 | tickets(): `scope = ""` | tests/acceptance/test_backlog.py:138 |
| tests/acceptance/test_backlog.py:140 | match(): `reversed(list(bullets(...)))` (last bullet wins); also tickets before bullets | tests/acceptance/test_backlog.py:140 |
| tests/acceptance/test_backlog.py:142 | bullets(): `while False:` (no continuation lines) | tests/acceptance/test_backlog.py:145 |
| tests/acceptance/test_backlog.py:145 | bullets(): `yield n, Facts` (line off by one); also `while False:` | tests/acceptance/test_backlog.py:145 |
| tests/acceptance/test_backlog.py:146 | matches() returns True first | tests/acceptance/test_backlog.py:146 |
| tests/acceptance/test_backlog.py:148 | match(): board looped before tickets | tests/acceptance/test_backlog.py:153 |
| tests/acceptance/test_backlog.py:151 | board_items(): `Facts(body)` (question dropped) | tests/acceptance/test_backlog.py:151 |
| tests/acceptance/test_backlog.py:153 | match(): board looped before tickets | tests/acceptance/test_backlog.py:153 |
| tests/acceptance/test_backlog.py:155 | RETIRED = () (closed tickets compared) | tests/acceptance/test_backlog.py:159 |
| tests/acceptance/test_backlog.py:159 | RETIRED = () and RETIRED = ("integrated",) | tests/acceptance/test_backlog.py:159 |
| tests/acceptance/test_backlog.py:161 | tickets(): glob only project `test` | tests/acceptance/test_backlog.py:161 |
| tests/acceptance/test_backlog.py:163 | board_items(): answered not skipped | tests/acceptance/test_backlog.py:167 |
| tests/acceptance/test_backlog.py:167 | board_items(): answered not skipped | tests/acceptance/test_backlog.py:167 |
| tests/acceptance/test_backlog.py:168 | board_items(): `Facts(body)` | tests/acceptance/test_backlog.py:168 |
| tests/acceptance/test_backlog.py:169 | board_items(): skip every non-open (queued dropped) | tests/acceptance/test_backlog.py:169 |
| tests/acceptance/test_backlog.py:171 | board_items(): `Facts(body)` | tests/acceptance/test_backlog.py:174 |
| tests/acceptance/test_backlog.py:174 | board_items(): `Facts(body)` | tests/acceptance/test_backlog.py:174 |
| tests/acceptance/test_backlog.py:175 | board_items(): `Facts(question)` | tests/acceptance/test_backlog.py:175 |
| tests/acceptance/test_backlog.py:179 | match(): board loop `if False:` | tests/acceptance/test_backlog.py:182 |
| tests/acceptance/test_backlog.py:182 | match(): board loop `if False:` | tests/acceptance/test_backlog.py:182 |
| tests/acceptance/test_backlog.py:184 | board_enabled returns True | tests/acceptance/test_backlog.py:184 |
| tests/acceptance/test_backlog.py:187 | board_items(): drop the stderr print for a missing QUESTIONS.md | tests/acceptance/test_backlog.py:187 |
| tests/acceptance/test_backlog.py:189 | main(): `except OSError` only (TableError escapes) | tests/acceptance/test_backlog.py:194 |
| tests/acceptance/test_backlog.py:194 | main(): `except OSError` only; and error line printed to stdout (two breaks) | tests/acceptance/test_backlog.py:194 |
| tests/acceptance/test_backlog.py:195 | state.py graph(): `where=path` to `where="x"` | tests/acceptance/test_backlog.py:195 |
| tests/acceptance/test_backlog.py:197 | tickets(): drop title from Facts | tests/acceptance/test_backlog.py:203 |
| tests/acceptance/test_backlog.py:203 | tickets(): drop title from Facts | tests/acceptance/test_backlog.py:203 |
| tests/acceptance/test_backlog.py:204 | tickets(): drop the stderr print | tests/acceptance/test_backlog.py:204 |
| tests/acceptance/test_backlog.py:206 | main(): `len(argv) >= 3` for match | tests/acceptance/test_backlog.py:212 |
| tests/acceptance/test_backlog.py:210 | main(): unknown command routed to tally | tests/acceptance/test_backlog.py:212 |
| tests/acceptance/test_backlog.py:212 | main(): `len(argv) >= 3` for match (one break per row listed under claims) | tests/acceptance/test_backlog.py:212 |
| tests/acceptance/test_backlog.py:216 | TAG without milestone | tests/acceptance/test_backlog.py:233 |
| tests/acceptance/test_backlog.py:231 | TAG.match (start only) | tests/acceptance/test_backlog.py:233 |
| tests/acceptance/test_backlog.py:233 | TAG.match (start only); one break per row listed under claims | tests/acceptance/test_backlog.py:233 |
| tests/acceptance/test_backlog.py:237 | tally(): swap found and tagged | tests/acceptance/test_backlog.py:239 |
| tests/acceptance/test_backlog.py:239 | tally(): swap found and tagged; swap filed and asked; swap left and queued | tests/acceptance/test_backlog.py:239 |
| tests/acceptance/test_backlog.py:241 | main(): `return 1` after printing | tests/acceptance/test_backlog.py:241 |
| tests/acceptance/test_backlog.py:243 | tally(): regex dropped, int() only | tests/acceptance/test_backlog.py:250 |
| tests/acceptance/test_backlog.py:248 | tally(): regex dropped, int() only | tests/acceptance/test_backlog.py:250 |
| tests/acceptance/test_backlog.py:250 | tally(): regex dropped, int() only | tests/acceptance/test_backlog.py:250 |
| claim tests/acceptance/test_backlog.py:98 | row same file, shared symbol: matches(): shared-symbol return False | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row same file, no shared symbol: matches(): shared-symbol return True | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row finding symbol, item file only: matches(): last line `return not item.symbols` | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row finding file only, item symbol: matches(): last line `return not finding.symbols` | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row both file only: matches(): last line `return False` | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row shared symbol, no shared file: matches(): guard also passes on a shared symbol | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row same issue number, other files or no files: matches(): id check dropped | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row different issue or GHSA number: matches(): ids compared by kind only (rejected alternative) | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row same run by number: run-URL ids dropped | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row run number is not an issue number: issue kind set to run | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row GHSA either letter case: m.lower() to m | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row any shared file of several: guard `finding.files <= item.files` | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row symbols compared flat across files: per-file symbol pairing (working rejected alternative) | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row file with line and backticks: LINE_SUFFIX strip dropped | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row sentence-final period: TRAILING = "" | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row name() is the symbol name: keep () on ticked symbols | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row bare name(): CALL extraction dropped | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row a URL is not a file: URLs not removed before file extraction | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row known extension: extension test False | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:98 | row files compare by exact string: basename matching (rejected alternative) | tests/acceptance/test_backlog.py:98 |
| claim tests/acceptance/test_backlog.py:112 | ticket Source matches by id: Source dropped from the id text | tests/acceptance/test_backlog.py:112 |
| claim tests/acceptance/test_backlog.py:112 | ticket Source never gives a file or symbol: files read from Source too | tests/acceptance/test_backlog.py:112 |
| claim tests/acceptance/test_backlog.py:112 | ticket Scope is read: scope = "" | tests/acceptance/test_backlog.py:112 |
| claim tests/acceptance/test_backlog.py:125 | title compared: title dropped | tests/acceptance/test_backlog.py:125 |
| claim tests/acceptance/test_backlog.py:126 | Scope compared: scope = "" | tests/acceptance/test_backlog.py:126 |
| claim tests/acceptance/test_backlog.py:127 | not the rest of the ticket file: scope = body | tests/acceptance/test_backlog.py:127 |
| claim tests/acceptance/test_backlog.py:132 | title ids compared: title dropped from the id text | tests/acceptance/test_backlog.py:132 |
| claim tests/acceptance/test_backlog.py:133 | Scope ids compared: Scope dropped from the id text | tests/acceptance/test_backlog.py:133 |
| claim tests/acceptance/test_backlog.py:140 | backlog beats ticket: tickets looped before bullets | tests/acceptance/test_backlog.py:140 |
| claim tests/acceptance/test_backlog.py:140 | first bullet wins: reversed(list(bullets(...))) | tests/acceptance/test_backlog.py:140 |
| claim tests/acceptance/test_backlog.py:145 | first line of a multi-line bullet: yield n, Facts; yield end, Facts | tests/acceptance/test_backlog.py:145 |
| claim tests/acceptance/test_backlog.py:145 | continuation line compared: while False: | tests/acceptance/test_backlog.py:145 |
| claim tests/acceptance/test_backlog.py:153 | ticket beats board: board looped before tickets | tests/acceptance/test_backlog.py:153 |
| claim tests/acceptance/test_backlog.py:159 | closed statuses skipped: RETIRED = () and ("integrated",) | tests/acceptance/test_backlog.py:159 |
| claim tests/acceptance/test_backlog.py:161 | other project's ticket matched: glob only project test | tests/acceptance/test_backlog.py:161 |
| claim tests/acceptance/test_backlog.py:167 | answered board item skipped: answered not skipped | tests/acceptance/test_backlog.py:167 |
| claim tests/acceptance/test_backlog.py:168 | open board item compared: Facts(body) only | tests/acceptance/test_backlog.py:168 |
| claim tests/acceptance/test_backlog.py:169 | queued board item compared: skip every non-open item | tests/acceptance/test_backlog.py:169 |
| claim tests/acceptance/test_backlog.py:174 | board question compared: Facts(body) only | tests/acceptance/test_backlog.py:174 |
| claim tests/acceptance/test_backlog.py:175 | board body compared: Facts(question) only | tests/acceptance/test_backlog.py:175 |
| claim tests/acceptance/test_backlog.py:182 | board matches when on: board loop skipped | tests/acceptance/test_backlog.py:182 |
| claim tests/acceptance/test_backlog.py:184 | board off gives file: board_enabled returns True | tests/acceptance/test_backlog.py:184 |
| claim tests/acceptance/test_backlog.py:187 | missing QUESTIONS.md writes a stderr line: stderr print dropped | tests/acceptance/test_backlog.py:187 |
| claim tests/acceptance/test_backlog.py:194 | malformed row exits 2: except OSError only | tests/acceptance/test_backlog.py:194 |
| claim tests/acceptance/test_backlog.py:194 | malformed row leaves stdout empty: error line printed to stdout | tests/acceptance/test_backlog.py:194 |
| claim tests/acceptance/test_backlog.py:195 | malformed row error names the file: where=path to where="x" in state.py | tests/acceptance/test_backlog.py:195 |
| claim tests/acceptance/test_backlog.py:203 | ticket file missing does not fail: FileNotFoundError catch dropped in tickets() | tests/acceptance/test_backlog.py:58 |
| claim tests/acceptance/test_backlog.py:204 | ticket file missing writes a stderr line: stderr print dropped | tests/acceptance/test_backlog.py:204 |
| claim tests/acceptance/test_backlog.py:212 | usage row (): argv[0] == "match" (IndexError) | tests/acceptance/test_backlog.py:212 |
| claim tests/acceptance/test_backlog.py:212 | usage row match <dir>: len(argv) >= 2 | tests/acceptance/test_backlog.py:212 |
| claim tests/acceptance/test_backlog.py:212 | usage row match <dir> a b: len(argv) >= 3 | tests/acceptance/test_backlog.py:212 |
| claim tests/acceptance/test_backlog.py:212 | usage row missing dir: isdir check dropped | tests/acceptance/test_backlog.py:212 |
| claim tests/acceptance/test_backlog.py:212 | usage row tag: len(argv) >= 1 | tests/acceptance/test_backlog.py:212 |
| claim tests/acceptance/test_backlog.py:212 | usage row tag a b: len(argv) >= 2 | tests/acceptance/test_backlog.py:212 |
| claim tests/acceptance/test_backlog.py:212 | usage row unknown command: unknown command routed to tally | tests/acceptance/test_backlog.py:212 |
| claim tests/acceptance/test_backlog.py:233 | tag milestone: alternative dropped from TAG | tests/acceptance/test_backlog.py:233 |
| claim tests/acceptance/test_backlog.py:233 | tag standalone bug: alternative dropped from TAG | tests/acceptance/test_backlog.py:233 |
| claim tests/acceptance/test_backlog.py:233 | tag standalone chore: alternative dropped from TAG | tests/acceptance/test_backlog.py:233 |
| claim tests/acceptance/test_backlog.py:233 | tag debug: alternative dropped from TAG | tests/acceptance/test_backlog.py:233 |
| claim tests/acceptance/test_backlog.py:233 | tag docs: alternative dropped from TAG | tests/acceptance/test_backlog.py:233 |
| claim tests/acceptance/test_backlog.py:233 | tag non-leading in first line: TAG.match (start only) | tests/acceptance/test_backlog.py:233 |
| claim tests/acceptance/test_backlog.py:233 | unknown parenthesised word is none: TAG = \(([a-z ]+)\) | tests/acceptance/test_backlog.py:233 |
| claim tests/acceptance/test_backlog.py:233 | second line is not read: first = line | tests/acceptance/test_backlog.py:233 |
| claim tests/acceptance/test_backlog.py:233 | leftmost wins: findall()[-1] (rightmost) | tests/acceptance/test_backlog.py:233 |
| claim tests/acceptance/test_backlog.py:233 | no tag is none: else "" | tests/acceptance/test_backlog.py:233 |
| claim tests/acceptance/test_backlog.py:239 | fields in order: swap 1/2, 3/4, 5/6 (three breaks) | tests/acceptance/test_backlog.py:239 |
| claim tests/acceptance/test_backlog.py:250 | 5 arguments: short accepted, padded with zeros | tests/acceptance/test_backlog.py:250 |
| claim tests/acceptance/test_backlog.py:250 | 7 arguments: long accepted, args[:6] | tests/acceptance/test_backlog.py:250 |
| claim tests/acceptance/test_backlog.py:250 | negative: regex dropped, int only | tests/acceptance/test_backlog.py:250 |
| claim tests/acceptance/test_backlog.py:250 | +3 and 1_0: regex dropped, int only | tests/acceptance/test_backlog.py:250 |
| claim tests/acceptance/test_backlog.py:250 | non-number a1 and 1.5: regex re.search and no int() | tests/acceptance/test_backlog.py:250 |
| claim tests/acceptance/test_backlog.py:250 | non-ASCII digit: regex \d+ | tests/acceptance/test_backlog.py:250 |

Every break's own failing line was read from the traceback; none failed on a setup error or timeout. Last full re-run of the breaks at the final tip covered the lines from 182 down. Lines 58 to 175 were run at the preceding tip; the later commit changed only lines from 174 on, and the breaks that touch 174 and 175 were re-run.

## Codegen, build, lint

- Codegen and build: not set.
- Lint (`commands.lint`) components run: `py_compile` of `bot scripts tests`, `test_allow_coverage.py`, `test_load_budget.py`, `migration-check.sh`: all clean. `bash -n` and `shellcheck` were not run: no `.sh` file changed.
- Unit (`commands.unit`): `bot/tests` OK.

## Invariant check

- Rules agree across agents: the match rule and the `triage:` line now live in `scripts/backlog.py`. `commands/manage.md`, the three pipelines, and `agents/discovery.md` each point at the script or its header. `pipelines/docs.md`, `debug.md`, and `milestone.md` are unchanged, as the ticket says.
- Merging stays gated: no PR path added.
- Plugin paths stay portable: every new call uses `${CLAUDE_PLUGIN_ROOT}`. `test_allow_coverage.py` passes.

## Unverified assumptions added

None. The board's `list` and `get` output is read from the real `bot/board.py` in tests. The classifier assumption was already on the ticket.

## Defects fixed in code this ticket adds

- `run-pass.py` import: a bare `import backlog` failed when `test_run_pass.py` loads the file by path; fixed by putting its directory on `sys.path`, covered by the 112 passing run-pass tests.
- Board comparison: `question=` from `board.py get` was read as part of a file token and broke the question match; fixed by dropping the `question=` prefix, covered by `test_board_compares_question_and_body`.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: fd7fc6472fc7b797c360cc36e26d4604e802ba30
