# ENG-172 implementer report 7

- Ticket: ENG-172 (Bug, high risk), first implementation pass, resumed from an interrupted run
- Branch: `eng-172-retro-gather-script`, tip `956b531f722f9bebb215e1cfe4f075019cce6b2b`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-172-retro-gather-script`
- Base: `origin/main` at `d28973f` (the branch point). `origin/main` is now 5 commits ahead (`285e2d2`). See "Rebase hazard".

## What this pass did

The earlier implementer committed `de12ce4`, which holds the script, the prose and allow-rule edits, the CHANGELOG entry, and the test file. It also left an uncommitted test edit. I checked that work against Scope and Acceptance and found it complete. This pass then:

1. Committed the leftover edit as `975120a`. It drops two precondition asserts that no change to the script can fail (`assertNotEqual(later, pin)` and `assertTrue(alive(pid))`) and folds three asserts into tuples.
2. `f1ad361`: LabelsTest. The LESSONS comment fixture now has a `- <the rule>` entry line like the real template, so the comment-strip assertion can fail. A missing header is now an assertion (`assertEqual(len(headers), 1)`) instead of a `StopIteration` from `next()`.
3. `956b531`: `RetroCase.cmd` clears the fake `gh-calls` and `cost-argv.json` logs before each run. Before this, one subTest row that ran collectors made every later row fail `assert_no_collector_ran`, so mutation failures spilled into other rows.

## Files touched (branch vs base)

- `scripts/retro-gather.sh`: new. `gather` (pin, window start, 7 concurrent collectors, manifest) and `record`.
- `tests/acceptance/test_retro_gather.py`: new. 23 tests.
- `agents/retro.md`: Window and Gather rewritten around `gather`, with the manifest read first. The heading and report-back give the pin.
- `pipelines/retro.md`: step 1 makes the bundle dir and passes it; step 4 calls `record`, with the failure handling.
- `scripts/allow.sh`: base-group rule `Bash(bash $scripts/retro-gather.sh *)` added, and `retro-gather` added to the header list.
- `commands/init.md`: base-group list names `retro-gather.sh`.
- `commands/upgrade.md`: names `retro-gather.sh` in the "Always look up" list and the no-flag list, and adds a missing-rule cost clause.
- `docs/guide.md`: the `RETRO` row names `retro-gather.sh`.
- `CHANGELOG.md`: Unreleased entry.

## Tests run

- `cd tests/acceptance && timeout 120 python3 -m unittest test_retro_gather`: 23 tests, all OK (final run at `956b531`). This is the one acceptance spec file I added. `commands.acceptanceSetup` is empty.
- `python3 -m unittest test_allow_coverage test_pass_context test_allow` (from `tests/acceptance`): 39 tests, all OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests, OK, 36 skipped (discord.py is not installed).
- I did not run the full `commands.acceptance` suite; that run belongs to acceptance-test.
- Invariants the tests encode:
  - `record` writes the gather's pin, not HEAD, and keeps the other keys; a failed `record` leaves the file byte-identical.
  - The pin is taken before any collector, and every state source reads at the pin, not HEAD or the working tree.
  - Ranges run from since-sha to the pin; a bad since-sha or bad window start exits 1 before any collector.
  - The checkpoint forms are handled as specified, and each flag overrides its own value.
  - PR numbers are the union of graph and merged PRs, each fetched once.
  - Collectors run concurrently, and one failure is isolated.
  - Exit codes 1 to 4 behave as specified; no process survives normal exit, a failed source, or TERM.
  - LESSONS `Retire when:` entries are filtered, and ticket sections are labelled with their project slug.
  - The allow rule is printed and written.

## Pre-existing tests edited

None. All edits are in the new `test_retro_gather.py`.

## Doc claims (in the branch diff, reread against the code)

- Script header, "the checkpoint is not read when both are given": `gather`, `if not ("--since-sha" in flags and "--since-date" in flags)`.
- Header, "A missing checkpoint.json ... means the whole history and no since-date": `checkpoint_window`, `except FileNotFoundError: return None, None`.
- Header, "every merged PR, up to 1000, without one": `collect_pr_comments`, `--limit 1000`, with no `--search` when there is no since-date.
- Header, "No process it started outlives it: each source runs in its own process group, killed after the source exits and on an interrupt": `run_collectors` uses `os.setpgid` and calls `kill_group` after `waitpid` and in `except Interrupted`.
- Header exit codes 0 to 4: `die(1|2|3|4, ...)` sites in `checkpoint_window`, `resolve_since`, `gather`, `take_pin`, `run_collectors`, and `main`.
- `agents/retro.md`, "The script runs every source below at once and writes one file per source and, last, `manifest.txt`": `run_collectors`, then the manifest is written through `os.replace` at the end of `gather`.
- `pipelines/retro.md` step 4, "It sets `checkpoint.json` `retro.lastRun` to today and `retro.sha` to the pin the gather took": `record`.
- CHANGELOG, "(merged on or after the start date, up to 1000)": `merged:>=%s` and `--limit 1000`.

## Pinned outputs

None.

## Bug regression at base

- Regression test: `tests/acceptance/test_retro_gather.py:191` `RecordTest.test_record_writes_the_gather_pin_after_a_later_state_commit`.
- Base: `origin/main` = `285e2d2` (fetched fresh by `checkout.sh scratch regress-ENG-172 origin/main`).
- Command: `timeout 120 python3 -m unittest test_retro_gather.RecordTest.test_record_writes_the_gather_pin_after_a_later_state_commit`, run in `tests/acceptance` of the scratch.
- Result at base: ERROR in setUp, `FileNotFoundError: .../scripts/retro-gather.sh`. The base has no script; its window record lives only in prose (`pipelines/retro.md` step 4: "Set `retro.lastRun` to today and the state-branch SHA, commit."). So the base cannot reach the assertion that names the bug.
- The base's behavior, reproduced as a mutation in `record`: the script writes `git -C <project> rev-parse HEAD` at record time instead of the pin. That fails at `test_retro_gather.py:203`, the `assertEqual(data, {... "sha": pin})` assertion: the written sha is the later "apply edits" commit, not the pin. Row 191 of the mutation table records this.
- `regress-ENG-172` was removed.

## Mutation checks

All breaks ran in the `mutate-ENG-172` scratch (`checkout.sh scratch ... mutate-ENG-172 eng-172-retro-gather-script eng-172-retro-gather-script`). The driver applied one break, ran one test with `python3 -m unittest test_retro_gather.<Class>.<test>` under `timeout`, reset with `git checkout -- <file>`, and checked `git diff --exit-code` before the next break.

- Provisioning: none needed. The scripts and tests are stdlib only, and there is no lockfile, codegen, or acceptanceSetup.
- The task checkout was clean and committed, so nothing was copied into the scratch.
- `tree-record.sh` on the task checkout, before creating the final scratch and after removing it: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, with an empty status listing both times. The two match.
- Item lines below are from `mutation-items.sh <checkout> origin/main` at `956b531`. All file:line refs are in `tests/acceptance/test_retro_gather.py` (T) or `scripts/retro-gather.sh` (S).

| item | break (file: function, change) | failing assertion (subtest) |
|---|---|---|
| T:153 assertion | S `gather`: `sys.exit(5)` after the stdout write | T:153 |
| T:186 assertion | S `gather`: run `drive-cost.py` before the checkpoint read | T:186 (every row of 370) |
| T:191 test (claim: pin, after a later commit) | S `record`: write `rev-parse HEAD` (base behavior) | T:203 |
| T:199 assertion | S `record`: `sys.exit(3)` after the print | T:199 |
| T:201 assertion | S `record`: print `pin[:7]` | T:201 |
| T:203 assertion | S `record`: `data = {"retro": {}}` (drop other keys) | T:203 |
| T:206 test | S `record`: missing manifest gives a zero pin | T:221 [no manifest] |
| T:218 row "no manifest" | same as T:206 | T:221 [no manifest] |
| T:218 row "list" | S `record`: list checkpoint replaced by `{}` | T:221 [checkpoint is a list] |
| T:218 row "not JSON" | S `record`: unreadable JSON treated as `{}` | T:221 [checkpoint is not JSON] |
| T:218 row "retro not object" | S `record`: non-object retro replaced by `{}` | T:221 [retro is not an object] |
| T:221 assertion | S `record`: list checkpoint replaced by `{}` | T:221 [list] |
| T:222 assertion | S `record`: object-check message drops "checkpoint.json unchanged" | T:222 [list], [retro] |
| T:223 assertion | S `record`: write `{}` to the checkpoint before refusing | T:223 [not JSON] |
| T:227 test (claim: pin before a collector commits) | S `gather`: pin = `rev-parse HEAD` taken after `run_collectors` | T:239 |
| T:238 assertion | S `collect_pr_comments`: drop the merged-PR `gh` query (`merged = set()`) | T:238 |
| T:239 assertion | same as T:227 | T:239 |
| T:241 assertion | S `SECTION`: regex drops `Rework` | T:241 |
| T:242 assertion | S `gather`: collectors get `Repo(..., "HEAD", ...)` | T:242 |
| T:246 test | S `take_pin`: re-resolve `rev-parse HEAD` after the first lookup | T:269 |
| T:269 assertion | same as T:246 | T:269 |
| T:274 row tickets | S `collect_tickets`: log up to HEAD | T:277 [tickets] |
| T:274 row gate | S `collect_gate_reports`: `show HEAD:path` | T:277 [gate] |
| T:274 row rca | S `collect_evidence`: RCA `show HEAD:path` | T:277 [rca] |
| T:274 row bug | S `collect_evidence`: Bug `show HEAD:path` | T:277 [bug] |
| T:274 row issue | S `collect_evidence`: run-log log up to HEAD | T:277 [issue] |
| T:274 row history | S `collect_graph_history`: `log HEAD` | T:277 [history] |
| T:274 row retro | S `collect_priors`: retro `show HEAD:path` | T:277 [retro] |
| T:274 row lesson | S `collect_priors`: `show HEAD:LESSONS.md` | T:277 [lesson] |
| T:276 assertion | S `collect_evidence`: RCA block body `""` | T:276 [rca] |
| T:277 assertion | S `collect_graph_history`: `log HEAD` | T:277 [history] |
| T:278 assertion | S `collect_priors`: LESSONS.md read from the working tree | T:278 [lesson] |
| T:279 row task-graph | S `graph_prs`: `show HEAD:path` | T:280 [task-graph] |
| T:280 assertion | S `graph_prs`: read TASK-GRAPH.md from the working tree | T:280 [task-graph] |
| T:284 test (claim: start at since-sha, end at pin) | S `Repo.range`: `<since>..HEAD` | T:294 |
| T:292 assertion | S `Repo.range`: `pin..pin` | T:292 |
| T:294 assertion | S `Repo.range`: ignore since (`[pin]`) | T:294 |
| T:295 assertion | S `collect_graph_history`: `log pin` (ignores since) | T:295 |
| T:296 assertion | S `gather`: keep the since-sha abbreviated | T:296 |
| T:298 test (claim: since == pin is empty) | S `Repo.range`: since == pin read as the whole history | T:304, all 4 rows |
| T:302 rows tickets, gate-reports, evidence, graph-history | same as T:298 | T:304 [each row] |
| T:303 assertion | S `collector_child`: empty output marked failed | T:303, all 4 rows |
| T:304 assertion | same as T:298 | T:304 |
| T:306 test (alternative: run ranges from a non-ancestor) | S `resolve_since`: ancestry check removed | T:314 [not an ancestor] |
| T:312 row not an ancestor | same as T:306 | T:314 [not an ancestor] |
| T:312 row does not resolve | S `resolve_since`: unresolvable gives no since-sha | T:314 [does not resolve] |
| T:314 assertion | same as T:306 | T:314 |
| T:315 assertion | S `resolve_since`: message reworded | T:315 [does not resolve] |
| T:316 assertion | S `gather`: resolve the since-sha after `run_collectors` | T:186 via T:316 (both rows) |
| T:329 assertion | S `gather`: stdout renames `since-date` | T:329 |
| T:332 test (claim: lastRun is --since) | S `gather`: since-date taken from the flag only (checkpoint ignored) | T:335 |
| T:335 assertion | same as T:332 | T:335 |
| T:336 assertion | S `collect_cost`: `--since=<date>` as one argument | T:336 |
| T:338 assertion | S `gather`: `Repo(factory, pin, None)` | T:338 |
| T:339 assertion | S `Repo.range`: start at `pin~1` | T:339 |
| T:341 test | S `checkpoint_window`: missing `retro` defaults to a half window | T:153 [no retro key] |
| T:344 row no retro key | same as T:341 | T:153 [no retro key] (the row's exit check) |
| T:344 row empty retro | S `checkpoint_window`: empty-retro early return removed | T:153 [empty retro] |
| T:344 row no checkpoint | S `checkpoint_window`: missing file rejected | T:153 [no checkpoint] |
| T:350 assertion | S `gather`: absent window printed as `""` | T:350, all rows |
| T:351 assertion | S `collect_cost`: always pass `--since` | T:351, all rows |
| T:352 assertion | S `Repo.range`: no since gives `pin..pin` | T:352, all rows |
| T:354 test (claim: flag overrides checkpoint) | S `gather`: checkpoint sha wins over `--since-sha` | T:362 [--since-sha] |
| T:360 row --since-date | S `gather`: any flag skips the checkpoint | T:362 [--since-date] |
| T:360 row --since-sha | same as T:354 | T:362 [--since-sha] |
| T:360 row both | S `gather`: with both flags the date flag is ignored | T:362 [both] |
| T:362 assertion | same as T:354 | T:362 |
| T:363 assertion | S `collect_cost`: also pass `--until` | T:363, all rows |
| T:365 test | S `gather`: read the checkpoint even when both flags are given | T:153 |
| T:368 assertion | S `gather`: with both flags the date flag is ignored | T:368 |
| T:370 test (claim: unknown form rejected) | S `checkpoint_window`: unknown keys accepted | T:387 [unknown key] |
| T:384 row lastRun without sha | S `checkpoint_window`: accept a date-only window | T:387 |
| T:384 row sha without lastRun | S `checkpoint_window`: accept a sha-only window | T:387 |
| T:384 row not a date | S `is_date`: accept slashes | T:387 |
| T:384 row not a real date | S `is_date`: calendar check dropped | T:387 |
| T:384 row lastRun number | S `is_date`: accept int | T:387 |
| T:384 row sha number | S `checkpoint_window`: coerce sha with `str()` | T:388 [sha a number] |
| T:384 row unknown key | S `checkpoint_window`: `extra = []` | T:387 |
| T:384 row retro not object | S `checkpoint_window`: non-object retro treated as `{}` | T:387 |
| T:384 row unreadable JSON | S `checkpoint_window`: unreadable JSON gives no window | T:387 |
| T:387 assertion | S `checkpoint_window`: `extra = []` | T:387 [unknown key] |
| T:388 assertion | S `checkpoint_window`: missing-field message does not name the field | T:388 [lastRun without sha], [sha without lastRun] |
| T:389 assertion | S `gather`: cost run before the checkpoint read | T:186 via T:389, all rows |
| T:391 test | S `gather`: `--since-date` not validated | T:393 |
| T:393 assertion | same as T:391 | T:393 |
| T:394 assertion | S `gather`: since-date message reworded | T:394 |
| T:395 assertion | S `gather`: cost run before the checkpoint read | T:186 via T:395 |
| T:399 test (claims: union; fetched once) | (a) S `collect_pr_comments`: merged list dropped; (b) the rejected alternative: lists concatenated, so 12 is fetched twice | T:404 (a), T:404 (b) |
| T:404 assertion | merged list dropped | T:404 |
| T:407 assertion | S `collect_pr_comments`: `gh pr list` called twice | T:407 |
| T:408 assertion | S `collect_pr_comments`: `merged:>` instead of `merged:>=` | T:408 |
| T:409 assertion | S `collect_pr_comments`: `-R` instead of `--repo` | T:409 |
| T:410 assertion | S `collect_pr_comments`: pr-comments output discarded | T:410 |
| T:413 test (claim: no date means every merged PR) | S `collect_pr_comments`: search always bounded (`merged:>=1970-01-01`) | T:417 |
| T:416 assertion | S `collect_pr_comments`: `gh pr list` called twice | T:416 |
| T:417 assertion | same as T:413 | T:417 |
| T:421 test (alternative: sequential collectors) | S `run_collectors`: `os.waitid(... WNOWAIT)` on each child before forking the next | T:426 (gh hook gave up: "cost never started") |
| T:426 assertion | same as T:421 | T:426 |
| T:430 test | S `collector_child`: a failed collector reported ok | T:435 |
| T:435 assertion | same as T:430 | T:435 |
| T:436 assertion | S `gather`: stdout `failed` renamed to `FAILED` (manifest unchanged) | T:436 |
| T:437 assertion | S `collector_child`: failed source file left empty | T:437 |
| T:439 assertion | S `gather`: one failure marks every source failed | T:439 (tickets) |
| T:440 assertion | S `SECTION`: drops `Rework` | T:440 |
| T:441 assertion | S `collect_cost`: output discarded | T:441 |
| T:443 test | S `take_pin`: failure gives a zero SHA | T:448 |
| T:448 assertion | S `take_pin`: exit 1 instead of 3 | T:448 |
| T:449 assertion | S `take_pin`: message reworded | T:449 |
| T:450 assertion | S `gather`: cost run before the checkpoint read (and the pin) | T:186 via T:450 |
| T:452 test | S `run_collectors`: no `kill_group` after `waitpid` | T:463 |
| T:462 assertion | S `collector_child`: exit always 1 | T:462 |
| T:463 assertion | same as T:452 | T:463 |
| T:467 test | S `gather`: unknown flag and its value skipped | T:480 [unknown flag] |
| T:478 row unknown flag | same as T:467 | T:480 [unknown flag] |
| T:478 row missing argument | S `gather`: two positionals accepted | T:480 [missing argument] |
| T:478 row flag without value | S `gather`: flag without value ignored | T:480 [flag without value] |
| T:478 row bundle not empty | S `gather`: non-empty bundle accepted | T:480 [bundle dir not empty] |
| T:478 row unknown subcommand | S `main`: print usage, exit 0 | T:480 [unknown subcommand] |
| T:480 assertion | S `gather`: non-empty bundle accepted | T:480 |
| T:481 assertion | S `die`: prefix `rg:` | T:481 [bundle dir not empty] |
| T:482 assertion | S `die`: also print to stdout | T:482, all rows |
| T:483 assertion | S `gather`: run `drive-cost.py` before argument checks | T:483 [4 rows] |
| T:487 test (alternative: kill pid, not group) | S `run_collectors` interrupt: `os.kill(pid)` instead of `killpg` | T:512 |
| T:507 assertion | S `run_collectors`: interrupt exits 0 | T:507 |
| T:512 assertion | same as T:487 | T:512 |
| T:516 test | S `retire_entries`: keep every entry | T:525 |
| T:524 assertion | S `retire_entries`: filter inverted | T:524 |
| T:525 assertion | S `retire_entries`: keep every entry | T:525 |
| T:526 assertion | S `retire_entries`: no comment strip | T:526 |
| T:530 row test | S `collect_tickets`: "test" slug mislabelled | T:532 [test] |
| T:530 row other | S `window_sections`: this project only (`projects/test/tickets/*`) | T:532 [other] |
| T:532 assertion | S `collect_tickets`: label from `split("/")[0]` | T:532 [test], [other] |
| T:534 assertion | S `collect_tickets`: section bodies dropped | T:534 [test], [other] |
| T:538 test | `scripts/allow.sh` `rules`: retro-gather line removed | T:543 |
| T:543 assertion | same as T:538 | T:543 |
| T:544 assertion | `scripts/allow.sh` python: `allow.extend` skips retro-gather (printed, not written) | T:544 |

Notes:
- Rows marked "via T:186" fail in the `assert_no_collector_ran` helper that the item line calls.
- The three T:344 rows fail on the row's exit-code check (`ok_gather`, T:153), because each realistic wrong reading makes the run exit 1.

## Codegen, build, lint

- codegen and build: not set in `REPO.md`.
- lint (`commands.lint`: `bash -n`, `py_compile`, `shellcheck -S warning`): clean, and shellcheck was present.

## Invariant check

- Rules agree across agents: the window form, bundle, manifest, and exit handling agree across `agents/retro.md`, `pipelines/retro.md`, and the script header. The allow list agrees across `allow.sh`, `init.md`, and `upgrade.md`.
- Merging stays gated: the script only reads from `gh` (`pr list`, and `pr-comments.sh` reads); it never creates, readies, or merges a PR.
- Plugin paths stay portable: prompts call `${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.sh`, and the script finds its siblings through its own directory.

## Unverified assumptions added to the ticket

- `gh pr list --state merged --search 'merged:>=<date>' --json number --jq '.[].number'` prints one PR number per line and selects PRs merged on or after that date. The stand-in is the fake `gh` in `FAKE_GH`, which prints the test's `merged` file for any `pr list` call and ignores its flags.

## Rebase hazard (for the manager)

`origin/main` moved 5 commits past the branch point. `285e2d2` "Remove CHANGELOG.md and its union merge rule" deletes `CHANGELOG.md`, which this branch edits. A rebase will hit a modify/delete conflict there, and the branch's CHANGELOG entry (required by Scope) has to move to wherever changes are recorded now. `30403ea` changes `agents/*.md` and `references/common.md`, but not `agents/retro.md`.

`checkout.sh task` reported "reused" and did not rebase. There was no `origin/<branch>` ref, so the own-commit check was skipped as specified.

## Out-of-scope findings

- `scripts/discovery.sh record` reads the base SHA at record time. The ticket names this out of scope and says to report it.

## Status

needs_review
