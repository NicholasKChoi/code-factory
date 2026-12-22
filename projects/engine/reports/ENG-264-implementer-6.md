# ENG-264 implementer report 6 (rework 1)

- Ticket: ENG-264 (Add the state-machine model checker for script ports), risk standard.
- Branch: `eng-264-model-checker`, base `origin/main` (42dbe684f8ce2fb9f6349991b82937d2ef2b260c).
- Tip: `9c451cb4618902d72862d859212feb205b526182` (one commit on `b8b37525e7b18ffc1d66b71efac63e84bf706a94`).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-264-model-checker`.
- `checkout.sh task` reused the checkout at the old tip; the checkout holds no `origin/eng-264-model-checker` ref, so no own-commit check applied.

## Files touched

- `tests/acceptance/test_modelcheck.py`: the seven same-shape tests (raising predicate, raising builder, builder builds nothing, two predicates true, to predicate false, unknown option, wrong exit code) are one table test `test_a_broken_toy_method_fails_its_tests` with rows `(name, overrides, outcome, failing_test, message)` under `subTest`; `boom` moved to module level; `test_every_shipped_model_loads` first asserts `models/toy.json` is among the globbed paths.

Required-fixes checklist: both items done (ticket boxes are ticked by the manager's graph step; the ticket file is not edited here).

## Tests run

- `test_model test_modelcheck test_ci_shard test_fixture` (cwd `tests/acceptance`): 78 OK. `test_modelcheck test_model` in the other order: 46 OK.
- No acceptance spec file added or edited. `scripts/model.py` and `tests/acceptance/test_model.py` unchanged.

Pre-existing tests edited: none (the seven tests are ones this branch adds).

## Doc claims

None added or changed; no docstring or comment touched.

## Pinned outputs

None.

## Mutation checks

`at 9c451cb4618902d72862d859212feb205b526182 01a12b03f3095a37`

Breaks ran in the `mutate-eng-264` scratch (never the task checkout), each reset with `git checkout -- <file>` and `git diff --exit-code` before the next. The scratch was a clone of the committed branch (nothing uncommitted); no provisioning (stdlib only, no codegen). `tree-record.sh` of the task checkout before creating the scratch and after removing it: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match).

This rework changed only `test_modelcheck.py`; production code is unchanged, so the breaks of report 4 still apply. The rows below are report 4's table with every `test_modelcheck.py` line remapped to the new layout (the earlier lines of a test did not change text; +1 after :154, +5 after :285, -7 after :347), the rows of the seven replaced tests dropped, and new rows added for the table test (:319, :335, :338, :340) and the new assertion (:156). The new rows' breaks were run at this tip: the driver printed, per break, the failing subtest row name and the test-file line it failed on, as listed. Report 4's rows for unchanged tests were not re-run (text unchanged, only line numbers moved).

| item | break (file:line, change) | alternative substituted | failing line |
|------|---------------------------|-------------------------|--------------|
| item | break (file:line, change) | alternative substituted | failing line |
|------|---------------------------|-------------------------|--------------|
| `tests/acceptance/modelcheck.py:363` | modelcheck.py:362 a `*` transition iterates only the first state | only one state per star | tests/acceptance/test_modelcheck.py:307 |
| `tests/acceptance/modelcheck.py:371` | modelcheck.py:371 exit-code `assertEqual` replaced by `pass` | | tests/acceptance/test_modelcheck.py:338 |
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
| `tests/acceptance/test_modelcheck.py:154` | modelcheck.py:198 `load_model` raises for `toy.json` on its second load | | tests/acceptance/test_modelcheck.py:159 |
| claim tests/acceptance/test_modelcheck.py:154 every shipped model loads | modelcheck.py:198 same | | tests/acceptance/test_modelcheck.py:159 |
| `tests/acceptance/test_modelcheck.py:158` | modelcheck.py:198 same | | tests/acceptance/test_modelcheck.py:159 |
| `tests/acceptance/test_modelcheck.py:163` | modelcheck.py:249 a line matches when any line matches the pattern | patterns matched against any line, not pairwise in order | tests/acceptance/test_modelcheck.py:178 |
| claim tests/acceptance/test_modelcheck.py:163 lines pair with patterns in order | modelcheck.py:249 any-line matching (row different order) | any line | tests/acceptance/test_modelcheck.py:178 |
| claim tests/acceptance/test_modelcheck.py:163 an extra line fails | modelcheck.py:246 `!=` to `<` (rows extra line, empty pattern list with output) | | tests/acceptance/test_modelcheck.py:178 |
| claim tests/acceptance/test_modelcheck.py:163 fewer lines fail | modelcheck.py:246 `!=` to `>` (row fewer lines) | | tests/acceptance/test_modelcheck.py:178 |
| claim tests/acceptance/test_modelcheck.py:163 `{script}` is the escaped file name | modelcheck.py:245 `re.escape(script)` to `script` (rows escaped, not a regex, dot literal) | unescaped name | tests/acceptance/test_modelcheck.py:178 |
| `tests/acceptance/test_modelcheck.py:177` | modelcheck.py:251 `stream_problem` returns a problem for matching streams (rows match, search, empty stream, escaped) | | tests/acceptance/test_modelcheck.py:178 |
| `tests/acceptance/test_modelcheck.py:178` | modelcheck.py:249 `re.search` to `re.fullmatch` (row search not fullmatch); further rows as in the stream table | whole-line match | tests/acceptance/test_modelcheck.py:178 |
| `tests/acceptance/test_modelcheck.py:182` | modelcheck.py:268 list comprehension over no names | | tests/acceptance/test_modelcheck.py:189 |
| claim tests/acceptance/test_modelcheck.py:182 reports a name whose `.sh` is gone and model is absent | modelcheck.py:268 iterate no names | | tests/acceptance/test_modelcheck.py:189 |
| claim tests/acceptance/test_modelcheck.py:182 does not report one whose `.sh` exists | modelcheck.py:268 `.sh` condition replaced by `True` | | tests/acceptance/test_modelcheck.py:189 |
| claim tests/acceptance/test_modelcheck.py:182 does not report one whose model exists | modelcheck.py:269 model condition replaced by `True` | | tests/acceptance/test_modelcheck.py:189 |
| `tests/acceptance/test_modelcheck.py:189` | modelcheck.py:269 model condition replaced by `True` | | tests/acceptance/test_modelcheck.py:189 |
| `tests/acceptance/test_modelcheck.py:191` | modelcheck.py:269 `and not` to `or not` (reports names whose `.sh` still exists) | | tests/acceptance/test_modelcheck.py:192 |
| claim tests/acceptance/test_modelcheck.py:191 this repo reports nothing | modelcheck.py:269 same | | tests/acceptance/test_modelcheck.py:192 |
| `tests/acceptance/test_modelcheck.py:192` | modelcheck.py:269 same | | tests/acceptance/test_modelcheck.py:192 |
| `tests/acceptance/test_modelcheck.py:194` | modelcheck.py:25 first name removed from `BASE_NAMES` | | tests/acceptance/test_modelcheck.py:199 |
| claim tests/acceptance/test_modelcheck.py:194 there are 42 names | modelcheck.py:25 name removed | | tests/acceptance/test_modelcheck.py:199 |
| claim tests/acceptance/test_modelcheck.py:194 they equal the `.sh` names at the pinned commit | modelcheck.py:30 `stale-body` renamed `stale-bodyx` | | tests/acceptance/test_modelcheck.py:200 |
| `tests/acceptance/test_modelcheck.py:199` | modelcheck.py:25 name removed | | tests/acceptance/test_modelcheck.py:199 |
| `tests/acceptance/test_modelcheck.py:200` | modelcheck.py:30 name renamed | | tests/acceptance/test_modelcheck.py:200 |
| `tests/acceptance/test_modelcheck.py:204` | ci.yml:17 first `fetch-depth: 0` removed | | tests/acceptance/test_modelcheck.py:211 |
| claim tests/acceptance/test_modelcheck.py:204 every checkout step sets full history | ci.yml:17 first `fetch-depth` removed | | tests/acceptance/test_modelcheck.py:211 |
| `tests/acceptance/test_modelcheck.py:208` | ci.yml:16 first checkout step written with `name:` before `uses:` (not matched) | | tests/acceptance/test_modelcheck.py:208 |
| `tests/acceptance/test_modelcheck.py:209` | ci.yml:19 a third checkout step added | | tests/acceptance/test_modelcheck.py:209 |
| `tests/acceptance/test_modelcheck.py:211` | ci.yml:17 `fetch-depth` removed | | tests/acceptance/test_modelcheck.py:211 |
| `tests/acceptance/test_modelcheck.py:291` | modelcheck.py:306 `py` impl never generated | | tests/acceptance/test_modelcheck.py:293 |
| claim tests/acceptance/test_modelcheck.py:291 both impls are generated per transition | modelcheck.py:306 py never generated | | tests/acceptance/test_modelcheck.py:293 |
| claim tests/acceptance/test_modelcheck.py:291 the py test is named for its impl and transition | modelcheck.py:307 impl named `python` | | tests/acceptance/test_modelcheck.py:294 |
| claim tests/acceptance/test_modelcheck.py:291 the sh test is named for its impl and transition | modelcheck.py:304 impl named `shell` | | tests/acceptance/test_modelcheck.py:295 |
| `tests/acceptance/test_modelcheck.py:293` | modelcheck.py:306 py never generated | | tests/acceptance/test_modelcheck.py:293 |
| `tests/acceptance/test_modelcheck.py:294` | modelcheck.py:307 impl named `python` | | tests/acceptance/test_modelcheck.py:294 |
| `tests/acceptance/test_modelcheck.py:295` | modelcheck.py:304 impl named `shell` | | tests/acceptance/test_modelcheck.py:295 |
| `tests/acceptance/test_modelcheck.py:297` | modelcheck.py:327 generate also when `MODEL` is `None` | | tests/acceptance/test_modelcheck.py:298 |
| claim tests/acceptance/test_modelcheck.py:297 a class without `MODEL` generates nothing | modelcheck.py:327 `if True` | | tests/acceptance/test_modelcheck.py:298 |
| `tests/acceptance/test_modelcheck.py:298` | modelcheck.py:327 `if True` | | tests/acceptance/test_modelcheck.py:298 |
| `tests/acceptance/test_modelcheck.py:300` | modelcheck.py:362 star transition runs only the first state | | tests/acceptance/test_modelcheck.py:307 |
| claim tests/acceptance/test_modelcheck.py:300 a `*` transition runs once per state | modelcheck.py:362 first state only (py), and sh only | | tests/acceptance/test_modelcheck.py:307 |
| claim tests/acceptance/test_modelcheck.py:300 a non-star transition runs once | modelcheck.py:365 the `from` builder called twice for non-star transitions | | tests/acceptance/test_modelcheck.py:309 |
| claim tests/acceptance/test_modelcheck.py:300 each run starts from a fresh `Scratch` | modelcheck.py:334 scratch built only when none exists | one scratch shared across states | tests/acceptance/test_modelcheck.py:311 |
| claim tests/acceptance/test_modelcheck.py:300 the generated tests pass on the toy | modelcheck.py:370 `stdin` not passed; modelcheck.py:369 `env` not passed | | tests/acceptance/test_modelcheck.py:303 |
| `tests/acceptance/test_modelcheck.py:303` | modelcheck.py:370 `input=""` always (and, separately, modelcheck.py:369 `env=None`) | | tests/acceptance/test_modelcheck.py:303 |
| `tests/acceptance/test_modelcheck.py:307` | modelcheck.py:362 first state only | | tests/acceptance/test_modelcheck.py:307 |
| `tests/acceptance/test_modelcheck.py:308` | modelcheck.py:362 first state only when the impl is `sh` | | tests/acceptance/test_modelcheck.py:308 |
| `tests/acceptance/test_modelcheck.py:309` | modelcheck.py:365 builder called twice for non-star transitions | | tests/acceptance/test_modelcheck.py:309 |
| `tests/acceptance/test_modelcheck.py:311` | modelcheck.py:334 scratch reused when one exists | | tests/acceptance/test_modelcheck.py:311 |
| `tests/acceptance/test_modelcheck.py:313` | modelcheck.py:297 error message no longer lists the method names | | tests/acceptance/test_modelcheck.py:317 |
| claim tests/acceptance/test_modelcheck.py:313 a missing `state_` fails at class creation | modelcheck.py:293 only `is` methods required | | tests/acceptance/test_modelcheck.py:315 |
| claim tests/acceptance/test_modelcheck.py:313 a missing `is_` fails at class creation | modelcheck.py:293 only `state` methods required | | tests/acceptance/test_modelcheck.py:315 |
| claim tests/acceptance/test_modelcheck.py:313 a missing `input_` fails at class creation | modelcheck.py:294 input methods not required | | tests/acceptance/test_modelcheck.py:315 |
| claim tests/acceptance/test_modelcheck.py:313 the error names the method | modelcheck.py:297 names dropped from the message | | tests/acceptance/test_modelcheck.py:317 |
| `tests/acceptance/test_modelcheck.py:315` | rows `state_on`, `is_off`, `input_put`: breaks at modelcheck.py:293 (drop `state`, drop `is`) and :294 (drop inputs), each failing its own row | | tests/acceptance/test_modelcheck.py:315 |
| `tests/acceptance/test_modelcheck.py:317` | modelcheck.py:297 names dropped | | tests/acceptance/test_modelcheck.py:317 |
| `tests/acceptance/test_modelcheck.py:350` | modelcheck.py:372 stdout stream not checked | | tests/acceptance/test_modelcheck.py:361 |
| claim tests/acceptance/test_modelcheck.py:350 a stream that differs from its patterns fails the transition | modelcheck.py:372 stdout dropped (rows order, extra line, fewer lines, empty stdout), stderr dropped (row empty stderr) | | tests/acceptance/test_modelcheck.py:361 |
| `tests/acceptance/test_modelcheck.py:359` | modelcheck.py:372 stdout dropped (four rows) / stderr dropped (row empty stderr) | | tests/acceptance/test_modelcheck.py:361 |
| `tests/acceptance/test_modelcheck.py:361` | modelcheck.py:372 stdout stream dropped | | tests/acceptance/test_modelcheck.py:361 |
| `tests/acceptance/test_modelcheck.py:363` | modelcheck.py:306 py generated even without the file | | tests/acceptance/test_modelcheck.py:366 |
| claim tests/acceptance/test_modelcheck.py:363 no py test without the file | modelcheck.py:306 `if True` | | tests/acceptance/test_modelcheck.py:366 |
| claim tests/acceptance/test_modelcheck.py:363 a py test with the file | modelcheck.py:306 `if False` | | tests/acceptance/test_modelcheck.py:368 |
| `tests/acceptance/test_modelcheck.py:366` | modelcheck.py:306 `if True` | | tests/acceptance/test_modelcheck.py:366 |
| `tests/acceptance/test_modelcheck.py:368` | modelcheck.py:306 `if False` | | tests/acceptance/test_modelcheck.py:368 |
| `tests/acceptance/test_modelcheck.py:370` | modelcheck.py:305 py name taken from the script, ignoring `RENAMES` | | tests/acceptance/test_modelcheck.py:379 |
| claim tests/acceptance/test_modelcheck.py:370 the py name follows `RENAMES` | modelcheck.py:305 `RENAMES` ignored | | tests/acceptance/test_modelcheck.py:379 |
| claim tests/acceptance/test_modelcheck.py:370 the renamed py impl is run and passes | modelcheck.py:373 `{script}` expands to the model's script name | | tests/acceptance/test_modelcheck.py:381 |
| `tests/acceptance/test_modelcheck.py:376` | modelcheck.py:262 `RENAMES.get(name, name)` to `RENAMES` of the script returned as is (name) | | tests/acceptance/test_modelcheck.py:376 |
| `tests/acceptance/test_modelcheck.py:377` | modelcheck.py:262 `RENAMES[name]` | | tests/acceptance/test_modelcheck.py:377 |
| `tests/acceptance/test_modelcheck.py:379` | modelcheck.py:305 `RENAMES` ignored | | tests/acceptance/test_modelcheck.py:379 |
| `tests/acceptance/test_modelcheck.py:381` | modelcheck.py:373 `{script}` expands to the model name plus the impl's extension | | tests/acceptance/test_modelcheck.py:381 |
| `tests/acceptance/test_modelcheck.py:402` | modelcheck.py:342 the `sh` path returns the live path even when absent | | tests/acceptance/test_modelcheck.py:406 |
| claim tests/acceptance/test_modelcheck.py:402 without a live `.sh` only the history copy runs | modelcheck.py:342 returns the live path (absent) | | tests/acceptance/test_modelcheck.py:406 |
| claim tests/acceptance/test_modelcheck.py:402 no py tests without the py file | modelcheck.py:306 `if True` | | tests/acceptance/test_modelcheck.py:405 |
| `tests/acceptance/test_modelcheck.py:405` | modelcheck.py:306 `if True` | | tests/acceptance/test_modelcheck.py:405 |
| `tests/acceptance/test_modelcheck.py:406` | modelcheck.py:342 returns the absent live path | | tests/acceptance/test_modelcheck.py:406 |
| `tests/acceptance/test_modelcheck.py:408` | modelcheck.py:340 live `.sh` ignored, history copy always used | always the history copy | tests/acceptance/test_modelcheck.py:416 |
| claim tests/acceptance/test_modelcheck.py:408 with a live `.sh` the live file runs, not the history copy | modelcheck.py:340 live ignored | history copy always | tests/acceptance/test_modelcheck.py:416 |
| `tests/acceptance/test_modelcheck.py:416` | modelcheck.py:340 live ignored | | tests/acceptance/test_modelcheck.py:416 |
| `tests/acceptance/test_modelcheck.py:418` | modelcheck.py:285 `skipTest` replaced by `return` | | tests/acceptance/test_modelcheck.py:426 |
| claim tests/acceptance/test_modelcheck.py:418 a commit not in history is skipped | modelcheck.py:285 `return` for `skipTest` | | tests/acceptance/test_modelcheck.py:426 |
| claim tests/acceptance/test_modelcheck.py:418 the skip carries a reason | modelcheck.py:282 message text changed | | tests/acceptance/test_modelcheck.py:427 |
| claim tests/acceptance/test_modelcheck.py:418 it fails under `CI=true` | modelcheck.py:283 CI branch `if False` | | tests/acceptance/test_modelcheck.py:428 |
| claim tests/acceptance/test_modelcheck.py:418 `CI` is read when the test runs | modelcheck.py:32/283 `CI` read once at import | read at import | tests/acceptance/test_modelcheck.py:428 |
| `tests/acceptance/test_modelcheck.py:426` | modelcheck.py:285 `skipTest` replaced by `return` | | tests/acceptance/test_modelcheck.py:426 |
| `tests/acceptance/test_modelcheck.py:427` | modelcheck.py:282 message changed | | tests/acceptance/test_modelcheck.py:427 |
| `tests/acceptance/test_modelcheck.py:428` | modelcheck.py:283 `if False`; also modelcheck.py:32/283 `CI` read at import | read at import | tests/acceptance/test_modelcheck.py:428 |
| `tests/acceptance/test_modelcheck.py:429` | modelcheck.py:284 `test.fail` replaced by `raise RuntimeError` (an error, not a failure) | | tests/acceptance/test_modelcheck.py:429 |
| `tests/acceptance/test_modelcheck.py:156` | test_modelcheck.py:155 the glob pattern `*.json` changed to `*.nojson` (paths empty, standing for a misdirected `MODELS`) | models dir empty or elsewhere | tests/acceptance/test_modelcheck.py:156 |
| `tests/acceptance/test_modelcheck.py:319` | per-row breaks below | | tests/acceptance/test_modelcheck.py:338 |
| `tests/acceptance/test_modelcheck.py:335` | per-row breaks below | | tests/acceptance/test_modelcheck.py:338 |
| `tests/acceptance/test_modelcheck.py:338` | modelcheck.py:350 bare `raise` (rows raising predicate and raising builder), and modelcheck.py:350 `AssertionError` (same rows); modelcheck.py:366, :382, :380, :355, :371 (one each, see rows) | | tests/acceptance/test_modelcheck.py:338 |
| `tests/acceptance/test_modelcheck.py:340` | modelcheck.py:306 `if os.path.isfile(py_path)` replaced by `if False` (no py tests; rows two predicates true, to predicate false, wrong exit code still show their message and fail only the failing-test check) | no py impl | tests/acceptance/test_modelcheck.py:340 |
| claim tests/acceptance/test_modelcheck.py:319 raising predicate errors the test naming the method | modelcheck.py:350 bare `raise`; also `raise AssertionError(...)` (a failure, so `errors_of` is empty) | failure instead of error | tests/acceptance/test_modelcheck.py:338 |
| claim tests/acceptance/test_modelcheck.py:319 raising builder errors the test naming the method | modelcheck.py:350 bare `raise`; also `raise AssertionError(...)` | failure instead of error | tests/acceptance/test_modelcheck.py:338 |
| claim tests/acceptance/test_modelcheck.py:319 a builder that builds nothing fails the from predicate | modelcheck.py:366 from-predicate check `if False` | | tests/acceptance/test_modelcheck.py:338 |
| claim tests/acceptance/test_modelcheck.py:319 two predicates true at once fail `test_py_set_off` as not disjoint | modelcheck.py:382 disjointness check `if False` (message); modelcheck.py:306 no py tests (failing test name) | | tests/acceptance/test_modelcheck.py:338 and tests/acceptance/test_modelcheck.py:340 |
| claim tests/acceptance/test_modelcheck.py:319 a to predicate false after the input fails `test_py_set_off` | modelcheck.py:380 expected-state check `if False` (message); modelcheck.py:306 no py tests (failing test name) | | tests/acceptance/test_modelcheck.py:338 and tests/acceptance/test_modelcheck.py:340 |
| claim tests/acceptance/test_modelcheck.py:319 an input returning an unknown option fails naming the method | modelcheck.py:355 option-key check removed | | tests/acceptance/test_modelcheck.py:338 |
| claim tests/acceptance/test_modelcheck.py:319 a wrong exit code fails `test_py_clear_off` | modelcheck.py:371 exit assertion replaced by `pass` (message); modelcheck.py:306 no py tests (failing test name) | | tests/acceptance/test_modelcheck.py:338 and tests/acceptance/test_modelcheck.py:340 |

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

Other row tables, same method: `test_modelcheck.py:177` (stream rows) each failed at test_modelcheck.py:178 under: match, search, empty stream, escaped row by modelcheck.py:251 (`return "x"`); search-not-fullmatch row by modelcheck.py:249 `re.fullmatch`; empty-stream row by modelcheck.py:246 `or not lines`; different order by modelcheck.py:249 any-line; extra line and empty pattern list by modelcheck.py:246 `<`; fewer lines by `>`; escaped, not-a-regex, and dot-literal rows by modelcheck.py:245 unescaped name. `test_fixture.py:207`: one row per `scripts/` file at the base, failing at test_fixture.py:208 under the two exec-bit breaks. `test_modelcheck.py:343`: rows order, extra line, fewer lines, empty stdout under the stdout-drop break; empty stderr under the stderr-drop break, each at test_modelcheck.py:354.



New-row evidence at this tip: bare `raise` and `AssertionError` at modelcheck.py:350 each failed exactly the rows `raising predicate` and `raising builder` at test_modelcheck.py:338; modelcheck.py:366 `if False` failed only `builder builds nothing`; :382 only `two predicates true`; :380 only `to predicate false`; :355 only `unknown option`; :371 `pass` only `wrong exit code`, all at :338. With modelcheck.py:306 `if False` (no py tests) the rows `two predicates true`, `to predicate false`, `wrong exit code` failed at :340 and no other row failed. With the glob pattern `*.nojson`, `test_every_shipped_model_loads` failed at :156.

## Codegen, build, lint

- `codegen`, `build`: not set in `REPO.md`.
- `commands.lint` pieces run in the task checkout: `py_compile` over `bot/*.py scripts/*.py tests/acceptance/*.py` clean; `shellcheck -S warning` ok; `test_allow_coverage.py` OK; `test_load_budget.py` OK; `migration-check.sh` exit 0. `bash -n` over the scripts is unaffected (no script changed).
- `commands.unit` not re-run: only a test file under `tests/acceptance/` changed since the last green run (report 4: 160 run, OK, 63 skipped).
- `git diff --stat origin/main`: 8 files, the same set as report 4.

## Invariant check

- Merging stays gated: upheld; test-only change.

## Unverified assumptions added to the ticket

None.

## Defects fixed in code this ticket adds or changes

None found.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 9c451cb4618902d72862d859212feb205b526182
