# ENG-253 implementer report 8 (Re-spec 2)

- Ticket: ENG-253, branch `eng-253-backlog-py-match-tag-tally`, tip `b784566ee997fb832f8aeb05d7b659c874d09ce4` (on top of `fd7fc647`), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-253-backlog-py-match-tag-tally`. No `origin/<branch>` ref existed, so no own-commit check applied; the tip was `fd7fc647` before and after `checkout.sh task`.

## Files touched

- `scripts/backlog.py`: `tickets()` cuts the `## Scope` text before `**Out of scope:**` (new `OUT_OF_SCOPE` constant) for files, symbols, and ids; header's ticket-candidate text states the cut.
- `pipelines/discovery.md`: step 2 covers both callers (`PROJECT_DIR`: call `match`, skip on `match`, file and log `issue:` on exit 2; none: compare by hand against BACKLOG.md under the script header's rule, in order, never calling the script).
- `agents/discovery.md`: the open-ticket text list says Scope above its `**Out of scope:**` paragraph.
- `tests/acceptance/test_backlog.py`: new `test_ticket_out_of_scope_paragraph_is_not_compared`; the queued-board case first asserts through board `list` that Q1 reads answered and Q3 queued.

Already present at `fd7fc647` and unchanged (checked against the Re-spec 2 criteria): the `name()` vs different symbol row, the run-URL-in-Source job-URL case, Source-only file/symbol never matching, the missing-BACKLOG.md case (asserts exit 0 through `match`), the missing-ticket-file stderr line.

## Tests

- `test_backlog.py`: 19 pass. `test_next.py` 58 pass. `test_run_pass.py` OK. `test_allow_coverage.py`, `test_load_budget.py` OK. `commands.unit` (`bot/tests`): 160 run, OK (63 skipped, discord.py absent locally).
- Single-file acceptance command: `python3 -m unittest discover -s tests/acceptance -p test_backlog.py` (no `acceptanceSetup`), result OK, 19 tests.
- Invariants encoded: Scope above the Out of scope paragraph is compared, the paragraph is not (files, symbols, ids); the queued board item is proven queued before it is matched.
- Pre-existing tests edited: none (`test_backlog.py` is new on this branch).
- Pinned outputs: none.

## Doc claims

- `scripts/backlog.py` header: "cut before the section's `**Out of scope:**` paragraph (a file named only as excluded never matches). A Scope with no such paragraph is compared whole." True by `tickets()`: `m.group(1).split(OUT_OF_SCOPE)[0]`; a Scope without the marker yields the whole text from `split`.
- `pipelines/discovery.md` step 2 and `agents/discovery.md`: behavior described is that of `backlog.py match`/exit 2 and the header rule; step 2 never passes an empty path because the no-`PROJECT_DIR` branch does not call it.

## Mutation checks

Ran in the `mutate-ENG-253` scratch (task branch plus the working files committed there), no provisioning needed (stdlib only). Each break reset with `git checkout -- <file>` and `git diff --exit-code`. `tree-record.sh` on the task checkout before (status: M agents/discovery.md, pipelines/discovery.md, scripts/backlog.py, tests/acceptance/test_backlog.py; hash `e449422dfb3332475b9766a1a40e68920a2a6ee0`) and after (identical listing and hash): match. Scratch removed.

Rows for the five new or changed items (129, 132, 133, 134, 177 and their claims) were broken and run in this pass at the working tree before commit. Rows for unchanged items carry the breaks recorded in report 4 at `fd7fc647`, with test line numbers moved to this tip; the production code those breaks hit is unchanged except `tickets()`, whose scope line changed and whose breaks were rerun above.

`at b784566ee997fb832f8aeb05d7b659c874d09ce4 cee7e7c115eac504`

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

## Clean

- codegen, build: not set. lint (`commands.lint` parts): `py_compile` of scripts and tests, `test_allow_coverage.py`, `test_load_budget.py` pass; shellcheck and the migration check not rerun (no shell or migration change).
- Invariant check: rules agree across agents (discovery.md step 2 and agents/discovery.md point at the script header); merging stays gated (no PR path); plugin paths portable (`${CLAUDE_PLUGIN_ROOT}`).
- Unverified assumptions added: none.
- Defects fixed: `tickets()` compared a ticket's excluded file (test above).
- Out-of-scope findings: none.

## Verdict

verdict: needs_review
tip: b784566ee997fb832f8aeb05d7b659c874d09ce4
