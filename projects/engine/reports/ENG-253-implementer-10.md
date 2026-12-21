# ENG-253 implementer report 10 (Rework 1)

- Ticket: ENG-253, branch `eng-253-backlog-py-match-tag-tally`, tip `170ade8dd2e8a5997005559c4013dbd76f38c110` (parent `b784566ee997fb832f8aeb05d7b659c874d09ce4`), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-253-backlog-py-match-tag-tally`. No `origin/<branch>` ref existed, so no own-commit check applied; the tip was `b784566e` before and after `checkout.sh task`.

## Files touched

- `pipelines/discovery.md`: step 2 now says "the header of `${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py`" (rest of the sentence unchanged). Rework fix 1 done.
- Rework fixes 2 and 3 are mutation-record rows only; no code or test change (rows below, ticked).

## Tests

- `test_backlog.py` OK, `test_allow_coverage.py` OK, `test_load_budget.py` OK. No test file changed, so no new item; the three rows were broken and run at this tip.
- Pre-existing tests edited: none. Pinned outputs: none. Bug regression: not a Bug ticket.

## Doc claims

- `pipelines/discovery.md` step 2: "compare the item with the BACKLOG.md bullets by hand under the match rule in the header of `${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py`": the module docstring of that file states the match rule.

## Mutation checks

Ran in the `mutate-ENG-253` scratch of the task branch (clean tree, so nothing to copy in; stdlib only, no provisioning). Each break reset with `git checkout -- scripts/backlog.py` and `git diff --exit-code`. `tree-record.sh` on the task checkout before: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; after: identical. Scratch removed.

New this pass, run at this tip: the three rows with `claim tests/acceptance/test_backlog.py:114` (two) and `:208` (one), each failing at the named line (:117, :117, :58 via the :213 call). All other rows are carried from report 8; the test file and the production code they hit are unchanged since (only `pipelines/discovery.md` changed).

`at 170ade8dd2e8a5997005559c4013dbd76f38c110 cee7e7c115eac504`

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
| tests/acceptance/test_backlog.py:136 | tickets(): title dropped from the id text | tests/acceptance/test_backlog.py:139 |
| tests/acceptance/test_backlog.py:139 | tickets(): title dropped from the id text | tests/acceptance/test_backlog.py:139 |
| tests/acceptance/test_backlog.py:140 | tickets(): Scope dropped from the id text | tests/acceptance/test_backlog.py:140 |
| tests/acceptance/test_backlog.py:142 | match(): tickets looped before bullets | tests/acceptance/test_backlog.py:147 |
| tests/acceptance/test_backlog.py:145 | tickets(): `scope = ""` | tests/acceptance/test_backlog.py:145 |
| tests/acceptance/test_backlog.py:147 | match(): `reversed(list(bullets(...)))` (last bullet wins); also tickets before bullets | tests/acceptance/test_backlog.py:147 |
| tests/acceptance/test_backlog.py:149 | bullets(): `while False:` (no continuation lines) | tests/acceptance/test_backlog.py:152 |
| tests/acceptance/test_backlog.py:152 | bullets(): `yield n, Facts` (line off by one); also `while False:` | tests/acceptance/test_backlog.py:152 |
| tests/acceptance/test_backlog.py:153 | matches() returns True first | tests/acceptance/test_backlog.py:153 |
| tests/acceptance/test_backlog.py:155 | match(): board looped before tickets | tests/acceptance/test_backlog.py:160 |
| tests/acceptance/test_backlog.py:158 | board_items(): `Facts(body)` (question dropped) | tests/acceptance/test_backlog.py:158 |
| tests/acceptance/test_backlog.py:160 | match(): board looped before tickets | tests/acceptance/test_backlog.py:160 |
| tests/acceptance/test_backlog.py:162 | RETIRED = () (closed tickets compared) | tests/acceptance/test_backlog.py:166 |
| tests/acceptance/test_backlog.py:166 | RETIRED = () and RETIRED = ("integrated",) | tests/acceptance/test_backlog.py:166 |
| tests/acceptance/test_backlog.py:168 | tickets(): glob only project `test` | tests/acceptance/test_backlog.py:168 |
| tests/acceptance/test_backlog.py:170 | board_items(): answered not skipped | tests/acceptance/test_backlog.py:178 |
| tests/acceptance/test_backlog.py:178 | board_items(): answered not skipped | tests/acceptance/test_backlog.py:178 |
| tests/acceptance/test_backlog.py:179 | board_items(): `Facts(body)` | tests/acceptance/test_backlog.py:179 |
| tests/acceptance/test_backlog.py:180 | board_items(): skip every non-open (queued dropped) | tests/acceptance/test_backlog.py:180 |
| tests/acceptance/test_backlog.py:182 | board_items(): `Facts(body)` | tests/acceptance/test_backlog.py:185 |
| tests/acceptance/test_backlog.py:185 | board_items(): `Facts(body)` | tests/acceptance/test_backlog.py:185 |
| tests/acceptance/test_backlog.py:186 | board_items(): `Facts(question)` | tests/acceptance/test_backlog.py:186 |
| tests/acceptance/test_backlog.py:190 | match(): board loop `if False:` | tests/acceptance/test_backlog.py:193 |
| tests/acceptance/test_backlog.py:193 | match(): board loop `if False:` | tests/acceptance/test_backlog.py:193 |
| tests/acceptance/test_backlog.py:195 | board_enabled returns True | tests/acceptance/test_backlog.py:195 |
| tests/acceptance/test_backlog.py:198 | board_items(): drop the stderr print for a missing QUESTIONS.md | tests/acceptance/test_backlog.py:198 |
| tests/acceptance/test_backlog.py:200 | main(): `except OSError` only (TableError escapes) | tests/acceptance/test_backlog.py:205 |
| tests/acceptance/test_backlog.py:205 | main(): `except OSError` only; and error line printed to stdout (two breaks) | tests/acceptance/test_backlog.py:205 |
| tests/acceptance/test_backlog.py:206 | state.py graph(): `where=path` to `where="x"` | tests/acceptance/test_backlog.py:206 |
| tests/acceptance/test_backlog.py:208 | tickets(): drop title from Facts | tests/acceptance/test_backlog.py:214 |
| tests/acceptance/test_backlog.py:214 | tickets(): drop title from Facts | tests/acceptance/test_backlog.py:214 |
| tests/acceptance/test_backlog.py:215 | tickets(): drop the stderr print | tests/acceptance/test_backlog.py:215 |
| tests/acceptance/test_backlog.py:217 | main(): `len(argv) >= 3` for match | tests/acceptance/test_backlog.py:223 |
| tests/acceptance/test_backlog.py:221 | main(): unknown command routed to tally | tests/acceptance/test_backlog.py:223 |
| tests/acceptance/test_backlog.py:223 | main(): `len(argv) >= 3` for match (one break per row listed under claims) | tests/acceptance/test_backlog.py:223 |
| tests/acceptance/test_backlog.py:227 | TAG without milestone | tests/acceptance/test_backlog.py:244 |
| tests/acceptance/test_backlog.py:242 | TAG.match (start only) | tests/acceptance/test_backlog.py:244 |
| tests/acceptance/test_backlog.py:244 | TAG.match (start only); one break per row listed under claims | tests/acceptance/test_backlog.py:244 |
| tests/acceptance/test_backlog.py:248 | tally(): swap found and tagged | tests/acceptance/test_backlog.py:250 |
| tests/acceptance/test_backlog.py:250 | tally(): swap found and tagged; swap filed and asked; swap left and queued | tests/acceptance/test_backlog.py:250 |
| tests/acceptance/test_backlog.py:252 | main(): `return 1` after printing | tests/acceptance/test_backlog.py:252 |
| tests/acceptance/test_backlog.py:254 | tally(): regex dropped, int() only | tests/acceptance/test_backlog.py:261 |
| tests/acceptance/test_backlog.py:259 | tally(): regex dropped, int() only | tests/acceptance/test_backlog.py:261 |
| tests/acceptance/test_backlog.py:261 | tally(): regex dropped, int() only | tests/acceptance/test_backlog.py:261 |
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
| claim tests/acceptance/test_backlog.py:139 | title ids compared: title dropped from the id text | tests/acceptance/test_backlog.py:139 |
| claim tests/acceptance/test_backlog.py:140 | Scope ids compared: Scope dropped from the id text | tests/acceptance/test_backlog.py:140 |
| claim tests/acceptance/test_backlog.py:147 | backlog beats ticket: tickets looped before bullets | tests/acceptance/test_backlog.py:147 |
| claim tests/acceptance/test_backlog.py:147 | first bullet wins: reversed(list(bullets(...))) | tests/acceptance/test_backlog.py:147 |
| claim tests/acceptance/test_backlog.py:152 | first line of a multi-line bullet: yield n, Facts; yield end, Facts | tests/acceptance/test_backlog.py:152 |
| claim tests/acceptance/test_backlog.py:152 | continuation line compared: while False: | tests/acceptance/test_backlog.py:152 |
| claim tests/acceptance/test_backlog.py:160 | ticket beats board: board looped before tickets | tests/acceptance/test_backlog.py:160 |
| claim tests/acceptance/test_backlog.py:166 | closed statuses skipped: RETIRED = () and ("integrated",) | tests/acceptance/test_backlog.py:166 |
| claim tests/acceptance/test_backlog.py:168 | other project's ticket matched: glob only project test | tests/acceptance/test_backlog.py:168 |
| claim tests/acceptance/test_backlog.py:178 | answered board item skipped: answered not skipped | tests/acceptance/test_backlog.py:178 |
| claim tests/acceptance/test_backlog.py:179 | open board item compared: Facts(body) only | tests/acceptance/test_backlog.py:179 |
| claim tests/acceptance/test_backlog.py:180 | queued board item compared: skip every non-open item | tests/acceptance/test_backlog.py:180 |
| claim tests/acceptance/test_backlog.py:185 | board question compared: Facts(body) only | tests/acceptance/test_backlog.py:185 |
| claim tests/acceptance/test_backlog.py:186 | board body compared: Facts(question) only | tests/acceptance/test_backlog.py:186 |
| claim tests/acceptance/test_backlog.py:193 | board matches when on: board loop skipped | tests/acceptance/test_backlog.py:193 |
| claim tests/acceptance/test_backlog.py:195 | board off gives file: board_enabled returns True | tests/acceptance/test_backlog.py:195 |
| claim tests/acceptance/test_backlog.py:198 | missing QUESTIONS.md writes a stderr line: stderr print dropped | tests/acceptance/test_backlog.py:198 |
| claim tests/acceptance/test_backlog.py:205 | malformed row exits 2: except OSError only | tests/acceptance/test_backlog.py:205 |
| claim tests/acceptance/test_backlog.py:205 | malformed row leaves stdout empty: error line printed to stdout | tests/acceptance/test_backlog.py:205 |
| claim tests/acceptance/test_backlog.py:206 | malformed row error names the file: where=path to where="x" in state.py | tests/acceptance/test_backlog.py:206 |
| claim tests/acceptance/test_backlog.py:214 | ticket file missing does not fail: FileNotFoundError catch dropped in tickets() | tests/acceptance/test_backlog.py:58 |
| claim tests/acceptance/test_backlog.py:208 | missing BACKLOG.md does not fail: scripts/backlog.py:145 `except FileNotFoundError` in bullets() dropped (exception class swapped, exit 0 becomes 2) | tests/acceptance/test_backlog.py:58 |
| claim tests/acceptance/test_backlog.py:215 | ticket file missing writes a stderr line: stderr print dropped | tests/acceptance/test_backlog.py:215 |
| claim tests/acceptance/test_backlog.py:223 | usage row (): argv[0] == "match" (IndexError) | tests/acceptance/test_backlog.py:223 |
| claim tests/acceptance/test_backlog.py:223 | usage row match <dir>: len(argv) >= 2 | tests/acceptance/test_backlog.py:223 |
| claim tests/acceptance/test_backlog.py:223 | usage row match <dir> a b: len(argv) >= 3 | tests/acceptance/test_backlog.py:223 |
| claim tests/acceptance/test_backlog.py:223 | usage row missing dir: isdir check dropped | tests/acceptance/test_backlog.py:223 |
| claim tests/acceptance/test_backlog.py:223 | usage row tag: len(argv) >= 1 | tests/acceptance/test_backlog.py:223 |
| claim tests/acceptance/test_backlog.py:223 | usage row tag a b: len(argv) >= 2 | tests/acceptance/test_backlog.py:223 |
| claim tests/acceptance/test_backlog.py:223 | usage row unknown command: unknown command routed to tally | tests/acceptance/test_backlog.py:223 |
| claim tests/acceptance/test_backlog.py:244 | tag milestone: alternative dropped from TAG | tests/acceptance/test_backlog.py:244 |
| claim tests/acceptance/test_backlog.py:244 | tag standalone bug: alternative dropped from TAG | tests/acceptance/test_backlog.py:244 |
| claim tests/acceptance/test_backlog.py:244 | tag standalone chore: alternative dropped from TAG | tests/acceptance/test_backlog.py:244 |
| claim tests/acceptance/test_backlog.py:244 | tag debug: alternative dropped from TAG | tests/acceptance/test_backlog.py:244 |
| claim tests/acceptance/test_backlog.py:244 | tag docs: alternative dropped from TAG | tests/acceptance/test_backlog.py:244 |
| claim tests/acceptance/test_backlog.py:244 | tag non-leading in first line: TAG.match (start only) | tests/acceptance/test_backlog.py:244 |
| claim tests/acceptance/test_backlog.py:244 | unknown parenthesised word is none: TAG = \(([a-z ]+)\) | tests/acceptance/test_backlog.py:244 |
| claim tests/acceptance/test_backlog.py:244 | second line is not read: first = line | tests/acceptance/test_backlog.py:244 |
| claim tests/acceptance/test_backlog.py:244 | leftmost wins: findall()[-1] (rightmost) | tests/acceptance/test_backlog.py:244 |
| claim tests/acceptance/test_backlog.py:244 | no tag is none: else "" | tests/acceptance/test_backlog.py:244 |
| claim tests/acceptance/test_backlog.py:250 | fields in order: swap 1/2, 3/4, 5/6 (three breaks) | tests/acceptance/test_backlog.py:250 |
| claim tests/acceptance/test_backlog.py:261 | 5 arguments: short accepted, padded with zeros | tests/acceptance/test_backlog.py:261 |
| claim tests/acceptance/test_backlog.py:261 | 7 arguments: long accepted, args[:6] | tests/acceptance/test_backlog.py:261 |
| claim tests/acceptance/test_backlog.py:261 | negative: regex dropped, int only | tests/acceptance/test_backlog.py:261 |
| claim tests/acceptance/test_backlog.py:261 | +3 and 1_0: regex dropped, int only | tests/acceptance/test_backlog.py:261 |
| claim tests/acceptance/test_backlog.py:261 | non-number a1 and 1.5: regex re.search and no int() | tests/acceptance/test_backlog.py:261 |
| claim tests/acceptance/test_backlog.py:261 | non-ASCII digit: regex \d+ | tests/acceptance/test_backlog.py:261 |
| tests/acceptance/test_backlog.py:129 | tickets(): `scope = m.group(1)` (no Out of scope cut) | tests/acceptance/test_backlog.py:133 |
| tests/acceptance/test_backlog.py:132 | tickets(): `scope = ""` | tests/acceptance/test_backlog.py:132 |
| tests/acceptance/test_backlog.py:133 | tickets(): `scope = m.group(1)` (whole Scope compared, the rejected alternative) | tests/acceptance/test_backlog.py:133 |
| tests/acceptance/test_backlog.py:134 | tickets(): id text built from the uncut Scope | tests/acceptance/test_backlog.py:134 |
| tests/acceptance/test_backlog.py:177 | bot/board.py promote loop: `room = len(queued)` (nothing stays queued) | tests/acceptance/test_backlog.py:177 |
| claim tests/acceptance/test_backlog.py:133 | a file named only in Out of scope does not match: no cut | tests/acceptance/test_backlog.py:133 |
| claim tests/acceptance/test_backlog.py:132 | the file above the paragraph still matches: `scope = ""` | tests/acceptance/test_backlog.py:132 |
| claim tests/acceptance/test_backlog.py:134 | an id named only in Out of scope does not match: uncut id text | tests/acceptance/test_backlog.py:134 |
| claim tests/acceptance/test_backlog.py:177 | queued precondition read through board `list`: promote loop opens all queued | tests/acceptance/test_backlog.py:177 |
| claim tests/acceptance/test_backlog.py:114 | Source read for ids: scripts/backlog.py:177 `Facts(...)` id text without `source` (`match ticket T-1` becomes `file`) | tests/acceptance/test_backlog.py:117 |
| claim tests/acceptance/test_backlog.py:114 | by number, not whole URL: scripts/backlog.py:122 run id is the whole URL token `.../runs/\S+` (`.../runs/777/job/3` and `.../runs/777` differ, `match ticket T-1` becomes `file`) | tests/acceptance/test_backlog.py:117 |

## Required fixes status

- [x] pipelines/discovery.md:54 - path made `${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py`.
- [x] tests/acceptance/test_backlog.py:114 - two claim rows recorded (Source read for ids; by number).
- [x] tests/acceptance/test_backlog.py:208 - claim row "missing BACKLOG.md does not fail" recorded.

## Clean

- codegen, build: not set. lint parts run: `test_allow_coverage.py`, `test_load_budget.py` pass; py_compile unaffected (no Python change).
- Invariant check: rules agree across agents and plugin paths stay portable (this fix); merging stays gated (no change).
- Unverified assumptions added: none. Defects fixed: none beyond the path text. Out-of-scope findings: none.

## Verdict

verdict: needs_review
tip: 170ade8dd2e8a5997005559c4013dbd76f38c110
