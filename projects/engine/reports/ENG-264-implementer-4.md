# ENG-264 implementer report 4

- Ticket: ENG-264 (Add the state-machine model checker for script ports), risk standard.
- Branch: `eng-264-model-checker`, base `origin/main` (42dbe684f8ce2fb9f6349991b82937d2ef2b260c).
- Tip: `b8b37525e7b18ffc1d66b71efac63e84bf706a94` (6 commits on the base).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-264-model-checker`.

## Files touched

- `tests/acceptance/modelcheck.py` (new): `load_model`, `ModelError`, `Model`/`Transition`/`Impossible`, `stream_problem`, `py_name`, `missing_models`, `BASE_NAMES`/`BASE_COMMIT`, `in_history`/`require_history`, `ModelCase`.
- `tests/acceptance/fixture.py`: `Scratch.run(..., impl=None, input=None)` dispatch by extension; `Scratch.old_scripts(commit, repo=PLUGIN_ROOT)` (cached per repo and commit, `atexit` cleanup, outside every Scratch root).
- `.github/workflows/ci.yml`: `fetch-depth: 0` on both `actions/checkout` steps.
- `tests/acceptance/test_modelcheck.py` (new): loader rules, stream matching, missing-model check, ci.yml check, generated tests on the toy.
- `tests/acceptance/test_fixture.py`: `RunDispatchTest`, `OldScriptsTest` added; no existing test touched.
- `tests/acceptance/models/toy.json`, `toy.sh`, `toy.py` (new): the toy model and its two impls.

Deviations to confirm: `Scratch.run` gained a keyword `input=None` beyond the ticket's signature, because the `stdin` option of `input_<id>` needs a way to reach the subprocess (existing callers are unchanged: `None` inherits stdin as before). `ModelCase` has class attributes `SCRIPTS_DIR`, `MODELS_DIR`, `HISTORY_REPO` (the ticket's "may override script paths and the history repo"); `impossible` is optional in a model (default none). The model JSON keys follow the design table; `origin.commit` must be 7 to 40 lowercase hex digits (it reaches `git archive`).

## Tests run

- `python3 -m unittest test_model test_modelcheck test_ci_shard test_fixture` (cwd `tests/acceptance`): 84 tests OK; `test_modelcheck test_model` in the other order: 52 OK. `scripts/model.py` and `tests/acceptance/test_model.py` are unchanged (`git diff --stat origin/main` lists neither).
- `test_modelcheck test_fixture` at the final tip: 65 OK. Bot unit suite (`commands.unit`): 160 run, OK, 63 skipped (discord.py absent locally, as `REPO.md` says).
- No acceptance spec file in the ticket's sense was added (`acceptanceHarness` specs named by a criterion: none); the new tests are unit-style files under `tests/acceptance/` and ran as above, not the whole suite.
- Invariants encoded: totality (every pair covered exactly once, `*` plus a specific state counts twice), reachability with `*` edges, ordered line-by-line stream matching, one fresh `Scratch` per generated run and per state of a `*` transition, disjoint state predicates, live `.sh` wins over the history copy, history absence skips and fails under `CI=true` read at run time, `py` tests only when the file exists, `RENAMES` honored.

Pre-existing tests edited: none.

## Doc claims

- `modelcheck.py` docstring: "rejects any key it does not know, any missing required key, and any model that is not total: every (state, input) pair is covered by exactly one transition or one `impossible` entry, and every state is reachable from `initial`." (`modelcheck._object`, `_check_total`, `_check_reachable`).
- "`py` runs `<SCRIPTS_DIR>/<py name>.py` and exists only when that file does; `sh` runs the live `<SCRIPTS_DIR>/<name>.sh` while it exists, else the copy at the model's `origin.commit` in `HISTORY_REPO`." (`_generate`, `ModelCase._sh_path`).
- "One test per transition and impl is generated" (`_generate`).
- `stream_problem`: "None when the lines of `text` match `patterns` pairwise in order; else what differs. `{script}` in a pattern stands for the escaped file name `script`." (`modelcheck.stream_problem`).
- `py_name`: "The base name of the `.py` port of `name`: `RENAMES` of `<scripts_dir>/plugin.py` when it exists." (`modelcheck.py_name`).
- `missing_models`: "The names whose `scripts/<name>.sh` is gone from `plugin_root` and that have no model file." (`modelcheck.missing_models`).
- `require_history`: "Skips `test` when `commit` is not in the history of `repo`; fails it under CI=true." (`modelcheck.require_history`).
- `fixture.Scratch.run`: "Runs `path` (relative to the plugin root, or absolute) under `sys.executable` when it ends in `.py`, else under bash. `impl` ("py" or "sh") forces the interpreter whatever the extension." (`fixture.Scratch.run`).
- `fixture.Scratch.old_scripts`: "The directory holding `scripts/` as at `commit` in `repo`. Extracted once per repo and commit in a process, outside every Scratch root, and removed at process exit." (`fixture._extract_scripts`, `_old_scripts`, `atexit.register`).
- `toy.sh`/`toy.py` header lines describe the flag file `toy-flag` in the working directory (the scripts' bodies).

## Pinned outputs

None; no test pins an engine output the ticket said to pin.

## Mutation checks

`at b8b37525e7b18ffc1d66b71efac63e84bf706a94 1fe54957e55e086c`

Breaks ran in the `mutate-eng-264` scratch (never the task checkout), each reset with `git checkout -- <file>` and `git diff --exit-code` before the next, driven by a script that applies the edit, runs the named test class or method with `python3 -m unittest` from `tests/acceptance` with `PYTHONDONTWRITEBYTECODE=1`, and prints each failing test with its first frame in a test file. The scratch was a clone of the branch (committed state, nothing uncommitted to copy); no provisioning was needed (stdlib only, no codegen). `tree-record.sh` of the task checkout before creating the scratch and after removing it: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match). The breaks ran at tips e627691 and 478d177; the last three commits changed only a test name (line 340, re-run as break 68), and two docstrings (no item line moved), so every `file:line` below is at the final tip.

Where the failing line is a body line of a `with ... assertRaises` row (the exception escapes the row's own check), that line is given.

| item | break (file:line, change) | alternative substituted | failing line |
|------|---------------------------|-------------------------|--------------|
| `tests/acceptance/modelcheck.py:363` | modelcheck.py:362 a `*` transition iterates only the first state | only one state per star | tests/acceptance/test_modelcheck.py:302 |
| `tests/acceptance/modelcheck.py:371` | modelcheck.py:371 exit-code `assertEqual` replaced by `pass` | | tests/acceptance/test_modelcheck.py:347 |
| `tests/acceptance/test_fixture.py:162` | fixture.py:95 interpreter always `bash` | | tests/acceptance/test_fixture.py:165 |
| claim tests/acceptance/test_fixture.py:162 a `.py` path runs under `sys.executable` | fixture.py:95 interpreter always `bash` | | tests/acceptance/test_fixture.py:165 |
| claim tests/acceptance/test_fixture.py:162 a `.sh` path runs under bash | fixture.py:95 an absolute `.sh` path runs under `sys.executable` | | tests/acceptance/test_fixture.py:166 |
| `tests/acceptance/test_fixture.py:165` | fixture.py:95 interpreter always `bash` | | tests/acceptance/test_fixture.py:165 |
| `tests/acceptance/test_fixture.py:166` | fixture.py:95 absolute `.sh` run under `sys.executable` | | tests/acceptance/test_fixture.py:166 |
| `tests/acceptance/test_fixture.py:168` | fixture.py:95 `impl` ignored | | tests/acceptance/test_fixture.py:172 |
| claim tests/acceptance/test_fixture.py:168 impl `sh` forces bash on a `.py` path | fixture.py:95 `impl` ignored | | tests/acceptance/test_fixture.py:172 |
| claim tests/acceptance/test_fixture.py:168 impl `py` forces python on a `.sh` path | fixture.py:95 `impl="py"` ignored (only `"sh"` honored) | | tests/acceptance/test_fixture.py:174 |
| `tests/acceptance/test_fixture.py:171` | fixture.py:95 a `.py` path defaults to `sh` | | tests/acceptance/test_fixture.py:171 |
| `tests/acceptance/test_fixture.py:172` | fixture.py:95 `impl` ignored | | tests/acceptance/test_fixture.py:172 |
| `tests/acceptance/test_fixture.py:173` | fixture.py:95 an absolute `.sh` path defaults to python | | tests/acceptance/test_fixture.py:173 |
| `tests/acceptance/test_fixture.py:174` | fixture.py:95 `impl="py"` ignored | | tests/acceptance/test_fixture.py:174 |
| `tests/acceptance/test_fixture.py:176` | fixture.py:93 unknown-`impl` check removed | | tests/acceptance/test_fixture.py:177 |
| claim tests/acceptance/test_fixture.py:176 an unknown impl is rejected | fixture.py:93 check removed | | tests/acceptance/test_fixture.py:177 |
| `tests/acceptance/test_fixture.py:177` | fixture.py:93 check removed | | tests/acceptance/test_fixture.py:177 |
| `tests/acceptance/test_fixture.py:180` | fixture.py:102 `input=input` dropped | | tests/acceptance/test_fixture.py:182 |
| claim tests/acceptance/test_fixture.py:180 input is the script's stdin | fixture.py:102 `input=input` dropped | | tests/acceptance/test_fixture.py:182 |
| `tests/acceptance/test_fixture.py:182` | fixture.py:102 `input=input` dropped | | tests/acceptance/test_fixture.py:182 |
| `tests/acceptance/test_fixture.py:186` | fixture.py:193 (extraction) appends `#` to the extracted `lock.sh` | | tests/acceptance/test_fixture.py:195 |
| claim tests/acceptance/test_fixture.py:186 scripts as at the commit | fixture.py:193 appends `#` to `lock.sh` | | tests/acceptance/test_fixture.py:195 |
| claim tests/acceptance/test_fixture.py:186 extracted once | fixture.py:112 cache bypassed (`if True`) | extract per call | tests/acceptance/test_fixture.py:198 |
| claim tests/acceptance/test_fixture.py:186 survives a scratch cleanup | fixture.py:156 `Scratch.cleanup` also removes the cached directories | one scratch's cleanup removes it | tests/acceptance/test_fixture.py:191 |
| `tests/acceptance/test_fixture.py:191` | fixture.py:156 `cleanup` removes the cached directories | | tests/acceptance/test_fixture.py:191 |
| `tests/acceptance/test_fixture.py:195` | fixture.py:193 appends `#` to `lock.sh` | | tests/acceptance/test_fixture.py:195 |
| `tests/acceptance/test_fixture.py:198` | fixture.py:112 cache bypassed | | tests/acceptance/test_fixture.py:198 |
| `tests/acceptance/test_fixture.py:200` | fixture.py:193 every extracted file loses its exec bit | | tests/acceptance/test_fixture.py:208 |
| claim tests/acceptance/test_fixture.py:200 file modes of the commit kept | fixture.py:193 every file loses its exec bit | | tests/acceptance/test_fixture.py:208 |
| `tests/acceptance/test_fixture.py:207` | fixture.py:193 every extracted file made executable (the 30 non-executable files' rows fail) | | tests/acceptance/test_fixture.py:208 |
| `tests/acceptance/test_fixture.py:208` | fixture.py:193 every file loses its exec bit (the 41 executable files' rows fail) | | tests/acceptance/test_fixture.py:208 |
| `tests/acceptance/test_fixture.py:210` | fixture.py:109 hex regex allows zero digits | | tests/acceptance/test_fixture.py:213 |
| claim tests/acceptance/test_fixture.py:210 an empty commit is rejected | fixture.py:109 `{7,40}` to `{0,40}` | | tests/acceptance/test_fixture.py:213 |
| claim tests/acceptance/test_fixture.py:210 a non-hex word is rejected | fixture.py:109 class `[0-9a-f]` to `[0-9a-z]` | any lowercase word | tests/acceptance/test_fixture.py:213 |
| claim tests/acceptance/test_fixture.py:210 an option-like commit is rejected | fixture.py:109 class gains `-` | leading dash allowed | tests/acceptance/test_fixture.py:213 |
| `tests/acceptance/test_fixture.py:212` | row `""`: `{0,40}`; row `feature1`: `[0-9a-z]`; row `-0000000`: class with `-` (three separate breaks, each fails its own row) | | tests/acceptance/test_fixture.py:213 |
| `tests/acceptance/test_modelcheck.py:124` | modelcheck.py:237 `Model.script` built from `kind` | | tests/acceptance/test_modelcheck.py:126 |
| claim tests/acceptance/test_modelcheck.py:124 a valid model loads with its script, initial, and transitions | modelcheck.py:237 script from `kind`; modelcheck.py:237 initial from `tuple(states)`; modelcheck.py:238 transitions reversed | | tests/acceptance/test_modelcheck.py:126 |
| `tests/acceptance/test_modelcheck.py:126` | modelcheck.py:237 script from `kind`, and separately initial from `tuple(states)` | | tests/acceptance/test_modelcheck.py:126 |
| `tests/acceptance/test_modelcheck.py:127` | modelcheck.py:238 transitions reversed | | tests/acceptance/test_modelcheck.py:127 |
| `tests/acceptance/test_modelcheck.py:129` | modelcheck.py:187 reachability follows only edges from the state itself, not `*` | edge only from named `from` | tests/acceptance/test_modelcheck.py:132 |
| claim tests/acceptance/test_modelcheck.py:129 a state reached only through a `*` edge is accepted | modelcheck.py:187 same | | tests/acceptance/test_modelcheck.py:132 |
| `tests/acceptance/test_modelcheck.py:132` | modelcheck.py:187 same | | tests/acceptance/test_modelcheck.py:132 |
| `tests/acceptance/test_modelcheck.py:134` | modelcheck.py:75 error message drops the file path | | tests/acceptance/test_modelcheck.py:142 |
| claim tests/acceptance/test_modelcheck.py:134 each rule raises `ModelError` | modelcheck.py:86 unknown-key check removed | | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:134 naming the file | modelcheck.py:75 path dropped | | tests/acceptance/test_modelcheck.py:142 |
| claim tests/acceptance/test_modelcheck.py:134 naming the key | modelcheck.py:95 list-type check removed (the `exits` row then fails on the key text) | | tests/acceptance/test_modelcheck.py:143 |
| `tests/acceptance/test_modelcheck.py:136` | per-row breaks in the next table | | tests/acceptance/test_modelcheck.py:140 |
| `tests/acceptance/test_modelcheck.py:140` | modelcheck.py:86 unknown-key check removed (rows unknown key, origin key, transition key) | | tests/acceptance/test_modelcheck.py:140 |
| `tests/acceptance/test_modelcheck.py:142` | modelcheck.py:75 path dropped from the message | | tests/acceptance/test_modelcheck.py:142 |
| `tests/acceptance/test_modelcheck.py:143` | modelcheck.py:113 bool accepted as an int (row bool exit) | | tests/acceptance/test_modelcheck.py:143 |
| `tests/acceptance/test_modelcheck.py:145` | modelcheck.py:203 error message drops the path | | tests/acceptance/test_modelcheck.py:152 |
| claim tests/acceptance/test_modelcheck.py:145 a file with invalid JSON raises `ModelError` | modelcheck.py:202 catch only `OSError` | | tests/acceptance/test_modelcheck.py:151 |
| claim tests/acceptance/test_modelcheck.py:145 a missing file raises `ModelError` | modelcheck.py:202 catch only `ValueError` | | tests/acceptance/test_modelcheck.py:151 |
| claim tests/acceptance/test_modelcheck.py:145 naming the file | modelcheck.py:203 path dropped | | tests/acceptance/test_modelcheck.py:152 |
| `tests/acceptance/test_modelcheck.py:150` | modelcheck.py:202 catch only `OSError` (row bad.json) / only `ValueError` (row absent.json) | | tests/acceptance/test_modelcheck.py:151 |
| `tests/acceptance/test_modelcheck.py:152` | modelcheck.py:203 path dropped | | tests/acceptance/test_modelcheck.py:152 |
| `tests/acceptance/test_modelcheck.py:154` | modelcheck.py:198 `load_model` raises for `toy.json` on its second load | | tests/acceptance/test_modelcheck.py:158 |
| claim tests/acceptance/test_modelcheck.py:154 every shipped model loads | modelcheck.py:198 same | | tests/acceptance/test_modelcheck.py:158 |
| `tests/acceptance/test_modelcheck.py:157` | modelcheck.py:198 same | | tests/acceptance/test_modelcheck.py:158 |
| `tests/acceptance/test_modelcheck.py:162` | modelcheck.py:249 a line matches when any line matches the pattern | patterns matched against any line, not pairwise in order | tests/acceptance/test_modelcheck.py:177 |
| claim tests/acceptance/test_modelcheck.py:162 lines pair with patterns in order | modelcheck.py:249 any-line matching (row different order) | any line | tests/acceptance/test_modelcheck.py:177 |
| claim tests/acceptance/test_modelcheck.py:162 an extra line fails | modelcheck.py:246 `!=` to `<` (rows extra line, empty pattern list with output) | | tests/acceptance/test_modelcheck.py:177 |
| claim tests/acceptance/test_modelcheck.py:162 fewer lines fail | modelcheck.py:246 `!=` to `>` (row fewer lines) | | tests/acceptance/test_modelcheck.py:177 |
| claim tests/acceptance/test_modelcheck.py:162 `{script}` is the escaped file name | modelcheck.py:245 `re.escape(script)` to `script` (rows escaped, not a regex, dot literal) | unescaped name | tests/acceptance/test_modelcheck.py:177 |
| `tests/acceptance/test_modelcheck.py:176` | modelcheck.py:251 `stream_problem` returns a problem for matching streams (rows match, search, empty stream, escaped) | | tests/acceptance/test_modelcheck.py:177 |
| `tests/acceptance/test_modelcheck.py:177` | modelcheck.py:249 `re.search` to `re.fullmatch` (row search not fullmatch); further rows as in the stream table | whole-line match | tests/acceptance/test_modelcheck.py:177 |
| `tests/acceptance/test_modelcheck.py:181` | modelcheck.py:268 list comprehension over no names | | tests/acceptance/test_modelcheck.py:188 |
| claim tests/acceptance/test_modelcheck.py:181 reports a name whose `.sh` is gone and model is absent | modelcheck.py:268 iterate no names | | tests/acceptance/test_modelcheck.py:188 |
| claim tests/acceptance/test_modelcheck.py:181 does not report one whose `.sh` exists | modelcheck.py:268 `.sh` condition replaced by `True` | | tests/acceptance/test_modelcheck.py:188 |
| claim tests/acceptance/test_modelcheck.py:181 does not report one whose model exists | modelcheck.py:269 model condition replaced by `True` | | tests/acceptance/test_modelcheck.py:188 |
| `tests/acceptance/test_modelcheck.py:188` | modelcheck.py:269 model condition replaced by `True` | | tests/acceptance/test_modelcheck.py:188 |
| `tests/acceptance/test_modelcheck.py:190` | modelcheck.py:269 `and not` to `or not` (reports names whose `.sh` still exists) | | tests/acceptance/test_modelcheck.py:191 |
| claim tests/acceptance/test_modelcheck.py:190 this repo reports nothing | modelcheck.py:269 same | | tests/acceptance/test_modelcheck.py:191 |
| `tests/acceptance/test_modelcheck.py:191` | modelcheck.py:269 same | | tests/acceptance/test_modelcheck.py:191 |
| `tests/acceptance/test_modelcheck.py:193` | modelcheck.py:25 first name removed from `BASE_NAMES` | | tests/acceptance/test_modelcheck.py:198 |
| claim tests/acceptance/test_modelcheck.py:193 there are 42 names | modelcheck.py:25 name removed | | tests/acceptance/test_modelcheck.py:198 |
| claim tests/acceptance/test_modelcheck.py:193 they equal the `.sh` names at the pinned commit | modelcheck.py:30 `stale-body` renamed `stale-bodyx` | | tests/acceptance/test_modelcheck.py:199 |
| `tests/acceptance/test_modelcheck.py:198` | modelcheck.py:25 name removed | | tests/acceptance/test_modelcheck.py:198 |
| `tests/acceptance/test_modelcheck.py:199` | modelcheck.py:30 name renamed | | tests/acceptance/test_modelcheck.py:199 |
| `tests/acceptance/test_modelcheck.py:203` | ci.yml:17 first `fetch-depth: 0` removed | | tests/acceptance/test_modelcheck.py:210 |
| claim tests/acceptance/test_modelcheck.py:203 every checkout step sets full history | ci.yml:17 first `fetch-depth` removed | | tests/acceptance/test_modelcheck.py:210 |
| `tests/acceptance/test_modelcheck.py:207` | ci.yml:16 first checkout step written with `name:` before `uses:` (not matched) | | tests/acceptance/test_modelcheck.py:207 |
| `tests/acceptance/test_modelcheck.py:208` | ci.yml:19 a third checkout step added | | tests/acceptance/test_modelcheck.py:208 |
| `tests/acceptance/test_modelcheck.py:210` | ci.yml:17 `fetch-depth` removed | | tests/acceptance/test_modelcheck.py:210 |
| `tests/acceptance/test_modelcheck.py:286` | modelcheck.py:306 `py` impl never generated | | tests/acceptance/test_modelcheck.py:288 |
| claim tests/acceptance/test_modelcheck.py:286 both impls are generated per transition | modelcheck.py:306 py never generated | | tests/acceptance/test_modelcheck.py:288 |
| claim tests/acceptance/test_modelcheck.py:286 the py test is named for its impl and transition | modelcheck.py:307 impl named `python` | | tests/acceptance/test_modelcheck.py:289 |
| claim tests/acceptance/test_modelcheck.py:286 the sh test is named for its impl and transition | modelcheck.py:304 impl named `shell` | | tests/acceptance/test_modelcheck.py:290 |
| `tests/acceptance/test_modelcheck.py:288` | modelcheck.py:306 py never generated | | tests/acceptance/test_modelcheck.py:288 |
| `tests/acceptance/test_modelcheck.py:289` | modelcheck.py:307 impl named `python` | | tests/acceptance/test_modelcheck.py:289 |
| `tests/acceptance/test_modelcheck.py:290` | modelcheck.py:304 impl named `shell` | | tests/acceptance/test_modelcheck.py:290 |
| `tests/acceptance/test_modelcheck.py:292` | modelcheck.py:327 generate also when `MODEL` is `None` | | tests/acceptance/test_modelcheck.py:293 |
| claim tests/acceptance/test_modelcheck.py:292 a class without `MODEL` generates nothing | modelcheck.py:327 `if True` | | tests/acceptance/test_modelcheck.py:293 |
| `tests/acceptance/test_modelcheck.py:293` | modelcheck.py:327 `if True` | | tests/acceptance/test_modelcheck.py:293 |
| `tests/acceptance/test_modelcheck.py:295` | modelcheck.py:362 star transition runs only the first state | | tests/acceptance/test_modelcheck.py:302 |
| claim tests/acceptance/test_modelcheck.py:295 a `*` transition runs once per state | modelcheck.py:362 first state only (py), and sh only | | tests/acceptance/test_modelcheck.py:302 |
| claim tests/acceptance/test_modelcheck.py:295 a non-star transition runs once | modelcheck.py:365 the `from` builder called twice for non-star transitions | | tests/acceptance/test_modelcheck.py:304 |
| claim tests/acceptance/test_modelcheck.py:295 each run starts from a fresh `Scratch` | modelcheck.py:334 scratch built only when none exists | one scratch shared across states | tests/acceptance/test_modelcheck.py:306 |
| claim tests/acceptance/test_modelcheck.py:295 the generated tests pass on the toy | modelcheck.py:370 `stdin` not passed; modelcheck.py:369 `env` not passed | | tests/acceptance/test_modelcheck.py:298 |
| `tests/acceptance/test_modelcheck.py:298` | modelcheck.py:370 `input=""` always (and, separately, modelcheck.py:369 `env=None`) | | tests/acceptance/test_modelcheck.py:298 |
| `tests/acceptance/test_modelcheck.py:302` | modelcheck.py:362 first state only | | tests/acceptance/test_modelcheck.py:302 |
| `tests/acceptance/test_modelcheck.py:303` | modelcheck.py:362 first state only when the impl is `sh` | | tests/acceptance/test_modelcheck.py:303 |
| `tests/acceptance/test_modelcheck.py:304` | modelcheck.py:365 builder called twice for non-star transitions | | tests/acceptance/test_modelcheck.py:304 |
| `tests/acceptance/test_modelcheck.py:306` | modelcheck.py:334 scratch reused when one exists | | tests/acceptance/test_modelcheck.py:306 |
| `tests/acceptance/test_modelcheck.py:308` | modelcheck.py:297 error message no longer lists the method names | | tests/acceptance/test_modelcheck.py:312 |
| claim tests/acceptance/test_modelcheck.py:308 a missing `state_` fails at class creation | modelcheck.py:293 only `is` methods required | | tests/acceptance/test_modelcheck.py:310 |
| claim tests/acceptance/test_modelcheck.py:308 a missing `is_` fails at class creation | modelcheck.py:293 only `state` methods required | | tests/acceptance/test_modelcheck.py:310 |
| claim tests/acceptance/test_modelcheck.py:308 a missing `input_` fails at class creation | modelcheck.py:294 input methods not required | | tests/acceptance/test_modelcheck.py:310 |
| claim tests/acceptance/test_modelcheck.py:308 the error names the method | modelcheck.py:297 names dropped from the message | | tests/acceptance/test_modelcheck.py:312 |
| `tests/acceptance/test_modelcheck.py:310` | rows `state_on`, `is_off`, `input_put`: breaks at modelcheck.py:293 (drop `state`, drop `is`) and :294 (drop inputs), each failing its own row | | tests/acceptance/test_modelcheck.py:310 |
| `tests/acceptance/test_modelcheck.py:312` | modelcheck.py:297 names dropped | | tests/acceptance/test_modelcheck.py:312 |
| `tests/acceptance/test_modelcheck.py:314` | modelcheck.py:350 `_call` re-raises the original exception | | tests/acceptance/test_modelcheck.py:318 |
| claim tests/acceptance/test_modelcheck.py:314 a raising predicate errors the test | modelcheck.py:350 raises `AssertionError` (a failure, not an error) | | tests/acceptance/test_modelcheck.py:318 |
| claim tests/acceptance/test_modelcheck.py:314 the error names the method | modelcheck.py:350 bare `raise` | | tests/acceptance/test_modelcheck.py:318 |
| `tests/acceptance/test_modelcheck.py:318` | modelcheck.py:350 bare `raise` | | tests/acceptance/test_modelcheck.py:318 |
| `tests/acceptance/test_modelcheck.py:320` | modelcheck.py:350 bare `raise` | | tests/acceptance/test_modelcheck.py:324 |
| claim tests/acceptance/test_modelcheck.py:320 a raising builder errors the test | modelcheck.py:350 raises `AssertionError` | | tests/acceptance/test_modelcheck.py:324 |
| claim tests/acceptance/test_modelcheck.py:320 the error names the method | modelcheck.py:350 bare `raise` | | tests/acceptance/test_modelcheck.py:324 |
| `tests/acceptance/test_modelcheck.py:324` | modelcheck.py:350 bare `raise` | | tests/acceptance/test_modelcheck.py:324 |
| `tests/acceptance/test_modelcheck.py:326` | modelcheck.py:366 from-predicate check removed | | tests/acceptance/test_modelcheck.py:328 |
| claim tests/acceptance/test_modelcheck.py:326 the from predicate is asserted after the builder | modelcheck.py:366 check removed | | tests/acceptance/test_modelcheck.py:328 |
| `tests/acceptance/test_modelcheck.py:328` | modelcheck.py:366 check removed | | tests/acceptance/test_modelcheck.py:328 |
| `tests/acceptance/test_modelcheck.py:330` | modelcheck.py:382 disjointness check removed | | tests/acceptance/test_modelcheck.py:332 |
| claim tests/acceptance/test_modelcheck.py:330 two predicates true at once fail the test | modelcheck.py:382 `if False` | | tests/acceptance/test_modelcheck.py:332 |
| `tests/acceptance/test_modelcheck.py:332` | modelcheck.py:382 `if False` | | tests/acceptance/test_modelcheck.py:332 |
| `tests/acceptance/test_modelcheck.py:333` | modelcheck.py:383 message text changed | | tests/acceptance/test_modelcheck.py:333 |
| `tests/acceptance/test_modelcheck.py:335` | modelcheck.py:376 the after-state check skipped | | tests/acceptance/test_modelcheck.py:337 |
| claim tests/acceptance/test_modelcheck.py:335 a to-predicate false after the input fails the test | modelcheck.py:376 check skipped | | tests/acceptance/test_modelcheck.py:337 |
| claim tests/acceptance/test_modelcheck.py:335 the failure names the predicate | modelcheck.py:380 expected-state check removed | | tests/acceptance/test_modelcheck.py:338 |
| `tests/acceptance/test_modelcheck.py:337` | modelcheck.py:376 after-state check skipped | | tests/acceptance/test_modelcheck.py:337 |
| `tests/acceptance/test_modelcheck.py:338` | modelcheck.py:380 `if False` | | tests/acceptance/test_modelcheck.py:338 |
| `tests/acceptance/test_modelcheck.py:340` | modelcheck.py:355 option-key check removed | | tests/acceptance/test_modelcheck.py:342 |
| claim tests/acceptance/test_modelcheck.py:340 an input returning an unknown option fails | modelcheck.py:355 check removed | | tests/acceptance/test_modelcheck.py:342 |
| claim tests/acceptance/test_modelcheck.py:340 the failure names the method | modelcheck.py:355 check removed | | tests/acceptance/test_modelcheck.py:342 |
| `tests/acceptance/test_modelcheck.py:342` | modelcheck.py:355 check removed | | tests/acceptance/test_modelcheck.py:342 |
| `tests/acceptance/test_modelcheck.py:344` | modelcheck.py:371 exit assertion and stream checks removed | | tests/acceptance/test_modelcheck.py:346 |
| claim tests/acceptance/test_modelcheck.py:344 a wrong exit code fails the test | modelcheck.py:371 exit assertion and stream checks both removed | | tests/acceptance/test_modelcheck.py:346 |
| `tests/acceptance/test_modelcheck.py:346` | modelcheck.py:371 exit assertion and stream checks both removed | | tests/acceptance/test_modelcheck.py:346 |
| `tests/acceptance/test_modelcheck.py:347` | modelcheck.py:371 exit assertion removed | | tests/acceptance/test_modelcheck.py:347 |
| `tests/acceptance/test_modelcheck.py:357` | modelcheck.py:372 stdout stream not checked | | tests/acceptance/test_modelcheck.py:368 |
| claim tests/acceptance/test_modelcheck.py:357 a stream that differs from its patterns fails the transition | modelcheck.py:372 stdout dropped (rows order, extra line, fewer lines, empty stdout), stderr dropped (row empty stderr) | | tests/acceptance/test_modelcheck.py:368 |
| `tests/acceptance/test_modelcheck.py:366` | modelcheck.py:372 stdout dropped (four rows) / stderr dropped (row empty stderr) | | tests/acceptance/test_modelcheck.py:368 |
| `tests/acceptance/test_modelcheck.py:368` | modelcheck.py:372 stdout stream dropped | | tests/acceptance/test_modelcheck.py:368 |
| `tests/acceptance/test_modelcheck.py:370` | modelcheck.py:306 py generated even without the file | | tests/acceptance/test_modelcheck.py:373 |
| claim tests/acceptance/test_modelcheck.py:370 no py test without the file | modelcheck.py:306 `if True` | | tests/acceptance/test_modelcheck.py:373 |
| claim tests/acceptance/test_modelcheck.py:370 a py test with the file | modelcheck.py:306 `if False` | | tests/acceptance/test_modelcheck.py:375 |
| `tests/acceptance/test_modelcheck.py:373` | modelcheck.py:306 `if True` | | tests/acceptance/test_modelcheck.py:373 |
| `tests/acceptance/test_modelcheck.py:375` | modelcheck.py:306 `if False` | | tests/acceptance/test_modelcheck.py:375 |
| `tests/acceptance/test_modelcheck.py:377` | modelcheck.py:305 py name taken from the script, ignoring `RENAMES` | | tests/acceptance/test_modelcheck.py:386 |
| claim tests/acceptance/test_modelcheck.py:377 the py name follows `RENAMES` | modelcheck.py:305 `RENAMES` ignored | | tests/acceptance/test_modelcheck.py:386 |
| claim tests/acceptance/test_modelcheck.py:377 the renamed py impl is run and passes | modelcheck.py:373 `{script}` expands to the model's script name | | tests/acceptance/test_modelcheck.py:388 |
| `tests/acceptance/test_modelcheck.py:383` | modelcheck.py:262 `RENAMES.get(name, name)` to `RENAMES` of the script returned as is (name) | | tests/acceptance/test_modelcheck.py:383 |
| `tests/acceptance/test_modelcheck.py:384` | modelcheck.py:262 `RENAMES[name]` | | tests/acceptance/test_modelcheck.py:384 |
| `tests/acceptance/test_modelcheck.py:386` | modelcheck.py:305 `RENAMES` ignored | | tests/acceptance/test_modelcheck.py:386 |
| `tests/acceptance/test_modelcheck.py:388` | modelcheck.py:373 `{script}` expands to the model name plus the impl's extension | | tests/acceptance/test_modelcheck.py:388 |
| `tests/acceptance/test_modelcheck.py:409` | modelcheck.py:342 the `sh` path returns the live path even when absent | | tests/acceptance/test_modelcheck.py:413 |
| claim tests/acceptance/test_modelcheck.py:409 without a live `.sh` only the history copy runs | modelcheck.py:342 returns the live path (absent) | | tests/acceptance/test_modelcheck.py:413 |
| claim tests/acceptance/test_modelcheck.py:409 no py tests without the py file | modelcheck.py:306 `if True` | | tests/acceptance/test_modelcheck.py:412 |
| `tests/acceptance/test_modelcheck.py:412` | modelcheck.py:306 `if True` | | tests/acceptance/test_modelcheck.py:412 |
| `tests/acceptance/test_modelcheck.py:413` | modelcheck.py:342 returns the absent live path | | tests/acceptance/test_modelcheck.py:413 |
| `tests/acceptance/test_modelcheck.py:415` | modelcheck.py:340 live `.sh` ignored, history copy always used | always the history copy | tests/acceptance/test_modelcheck.py:423 |
| claim tests/acceptance/test_modelcheck.py:415 with a live `.sh` the live file runs, not the history copy | modelcheck.py:340 live ignored | history copy always | tests/acceptance/test_modelcheck.py:423 |
| `tests/acceptance/test_modelcheck.py:423` | modelcheck.py:340 live ignored | | tests/acceptance/test_modelcheck.py:423 |
| `tests/acceptance/test_modelcheck.py:425` | modelcheck.py:285 `skipTest` replaced by `return` | | tests/acceptance/test_modelcheck.py:433 |
| claim tests/acceptance/test_modelcheck.py:425 a commit not in history is skipped | modelcheck.py:285 `return` for `skipTest` | | tests/acceptance/test_modelcheck.py:433 |
| claim tests/acceptance/test_modelcheck.py:425 the skip carries a reason | modelcheck.py:282 message text changed | | tests/acceptance/test_modelcheck.py:434 |
| claim tests/acceptance/test_modelcheck.py:425 it fails under `CI=true` | modelcheck.py:283 CI branch `if False` | | tests/acceptance/test_modelcheck.py:435 |
| claim tests/acceptance/test_modelcheck.py:425 `CI` is read when the test runs | modelcheck.py:32/283 `CI` read once at import | read at import | tests/acceptance/test_modelcheck.py:435 |
| `tests/acceptance/test_modelcheck.py:433` | modelcheck.py:285 `skipTest` replaced by `return` | | tests/acceptance/test_modelcheck.py:433 |
| `tests/acceptance/test_modelcheck.py:434` | modelcheck.py:282 message changed | | tests/acceptance/test_modelcheck.py:434 |
| `tests/acceptance/test_modelcheck.py:435` | modelcheck.py:283 `if False`; also modelcheck.py:32/283 `CI` read at import | read at import | tests/acceptance/test_modelcheck.py:435 |
| `tests/acceptance/test_modelcheck.py:436` | modelcheck.py:284 `test.fail` replaced by `raise RuntimeError` (an error, not a failure) | | tests/acceptance/test_modelcheck.py:436 |

Per-row breaks for the model rules (`test_modelcheck.py:136`, run on `test_each_rule_raises_model_error_naming_the_file_and_the_key`; each break removes the named rule; the row failed at the given line and no other row failed unless listed):

| row | break | failing line |
|-----|-------|--------------|
| claim tests/acceptance/test_modelcheck.py:136 unknown key, origin key, transition key | modelcheck.py:86 unknown-key check removed | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 missing key, missing transition key | modelcheck.py:89 missing-key check removed (a `KeyError` escapes the row's `assertRaises`) | tests/acceptance/test_modelcheck.py:141 |
| claim tests/acceptance/test_modelcheck.py:136 wrong type (exits `"0"`), stdout not a list | modelcheck.py:95 list check removed | tests/acceptance/test_modelcheck.py:143 and :140 |
| claim tests/acceptance/test_modelcheck.py:136 bool exit | modelcheck.py:113 bool accepted as int | tests/acceptance/test_modelcheck.py:143 |
| claim tests/acceptance/test_modelcheck.py:136 kind outside the enum | modelcheck.py:213 kind check removed | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 bad state id, bad input id | modelcheck.py:122 id check in the id map removed | tests/acceptance/test_modelcheck.py:143 |
| claim tests/acceptance/test_modelcheck.py:136 bad transition id | modelcheck.py:139 transition id uses a plain string check | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 bad script id | modelcheck.py:206 script uses a plain string check | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 bad commit | modelcheck.py:210 commit pattern check removed | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 empty states, empty inputs | modelcheck.py:119 emptiness check removed | tests/acceptance/test_modelcheck.py:143 |
| claim tests/acceptance/test_modelcheck.py:136 empty initial | modelcheck.py:219 check removed | tests/acceptance/test_modelcheck.py:143 |
| claim tests/acceptance/test_modelcheck.py:136 initial not in states | modelcheck.py:221 membership check removed | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 duplicate transition id | modelcheck.py:227 check removed | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 from, to, input naming nothing | modelcheck.py:141, :147, :144 each check removed (each fails only its own row) | tests/acceptance/test_modelcheck.py:143 |
| claim tests/acceptance/test_modelcheck.py:136 exit outside exits | modelcheck.py:150 check removed | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 exit no transition uses | modelcheck.py:231 check removed | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 regex does not compile | modelcheck.py:131 `re.compile` removed | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 empty why | modelcheck.py:164 non-empty check removed | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 pair covered by a state and a `*` | modelcheck.py:176 doubles counted only for the same `from` (rejected alternative); fails only this row | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 pair covered by two states, by a transition and an impossible entry, and the state-and-star row | modelcheck.py:176 double-cover check removed | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 pair not covered | modelcheck.py:174 check removed | tests/acceptance/test_modelcheck.py:140 |
| claim tests/acceptance/test_modelcheck.py:136 state with no inbound edge | modelcheck.py:193 reachability check removed | tests/acceptance/test_modelcheck.py:140 |

Other row tables, same method: `test_modelcheck.py:176` (stream rows) each failed at test_modelcheck.py:177 under: match, search, empty stream, escaped row by modelcheck.py:251 (`return "x"`); search-not-fullmatch row by modelcheck.py:249 `re.fullmatch`; empty-stream row by modelcheck.py:246 `or not lines`; different order by modelcheck.py:249 any-line; extra line and empty pattern list by modelcheck.py:246 `<`; fewer lines by `>`; escaped, not-a-regex, and dot-literal rows by modelcheck.py:245 unescaped name. `test_fixture.py:207`: one row per `scripts/` file at the base, failing at test_fixture.py:208 under the two exec-bit breaks. `test_modelcheck.py:366`: rows order, extra line, fewer lines, empty stdout under the stdout-drop break; empty stderr under the stderr-drop break, each at test_modelcheck.py:368.


## Codegen, build, lint

- `codegen`, `build`: not set in `REPO.md`.
- `commands.lint` run in the task checkout: `bash -n` over `scripts/*.sh migrations/*.sh`, `py_compile` over `bot/*.py scripts/*.py tests/acceptance/*.py`, `shellcheck -S warning` (present), `test_allow_coverage.py` (19 tests OK), `test_load_budget.py` (8 OK), `migration-check.sh` (exit 0): all clean. After the final two commits (a test rename and two docstring edits) `py_compile` over the same set and `test_modelcheck test_fixture` (65 OK) were re-run; the two prompt-budget tests and the shell steps are unaffected by those edits.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 160 run, OK, 63 skipped (discord.py absent locally).
- `git diff --stat origin/main`: eight files, all named above; no lockfile or editor file, no reformatting of untouched files. `scripts/model.py` and `tests/acceptance/test_model.py` untouched.
- `mutation-items.sh check` at the final tip (checkout, `origin/main`, this report): printed no problem line, exit 0.
- Not run: the whole `commands.acceptance` suite (acceptance-test's), and a CI run of the `fetch-depth: 0` change (only the file is tested).

## Invariant check

- Merging stays gated: upheld. The checker only reads and runs scripts under test (`git archive`, `bash`, `sys.executable`) and calls no `gh`, `git push`, or PR command; `ci.yml` only gains `fetch-depth: 0`.
- Other invariants (Rules agree across agents, State upgrades, No owner answer lost, Plugin paths): not touched; no prompt, template, migration, or bot file changed.

## Unverified assumptions added to the ticket

None added to the ticket file; the ticket's own list covers `git archive` modes, `actions/checkout@v7` with `fetch-depth: 0`, and a sibling lookup by `$here`. This work additionally relies on `tar -x -C <dir>` reading a `git archive` stream on stdin and keeping file modes; the test `test_the_file_modes_of_the_commit_are_kept` runs the real `tar`, so there is no fake for it.

## Defects fixed in code this ticket adds

- `modelcheck.py:_call`: a builder or predicate raising an `AssertionError` would be reported as a failure without the method name; it is wrapped as a `RuntimeError` naming the method (tests at `test_modelcheck.py:314` and `:320`).
- Existing-behavior check: `Scratch.run` keeps `bash` for any path not ending in `.py`, so the setup path (`scripts/init-state.sh`, `graph.sh`) is unchanged.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: b8b37525e7b18ffc1d66b71efac63e84bf706a94
