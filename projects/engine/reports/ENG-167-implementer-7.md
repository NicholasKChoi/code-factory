# ENG-167 implementer report

- Ticket: ENG-167 (Bug, high), `tickets/ENG-167-rebased-pr-restarts-babysitting.md`
- Branch: `eng-167-rebased-pr-restarts-babysitting`
- Tip: `dc19b2ad13a1e13bdd5a0d01c433d56f93d3ba39` (one commit on `origin/main` 0793c9f, which already holds ENG-166's commit 757f877)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-167-rebased-pr-restarts-babysitting`
- Own-commit check: skipped. The checkout did not exist before the `checkout.sh task` call.

## Files touched

- `scripts/babysit-start.sh` (new, 154 lines): the decision script. Its header is the contract: usage, the three callers, the read order, stdout forms, and exit codes 0, 1, 2, and 3.
- `tests/acceptance/test_babysit_start.py` (new): 8 tests and 46 table rows covering the acceptance criteria.
- `scripts/allow.sh`: the base group rule `Bash(bash $scripts/babysit-start.sh *)`, and `babysit-start` in the header's always-allowed list.
- `commands/init.md`: Rule groups, base, lists `babysit-start.sh`.
- `commands/upgrade.md`: the script is added to the Permissions check's "Always look up" list and its "none for ..." flag list. It also gains a sentence on what the missing rule costs.
- `commands/manage.md`:
  - Batch gate step 4, both paths: a stack whose update push runs Rebases makes no start of its own.
  - Rebases: the `direct` caller bullet, a note on the exit 0 bullet, the unknown-old-tip `direct` case, and the new **Babysitting step**.
  - Mode `drive` intro, Mode `babysit` intro, the FIXED bullet, and the ESCALATE bullet.
  - The pass-context "Never check ... at a Rebases step" sentence.
- `scripts/pass-context.sh`: the header's list of what a Rebases step routes, edited to match manage.md.
- `docs/guide.md`: the PR row names `babysit-start.sh`.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_babysit_start.py`: 8 tests and 46 subtest rows, all pass. The invariants they encode:
  - The start is always the first listed entry.
  - Every entry's recorded head must equal its tip. Every stale entry is reported, and no start line is printed.
  - `babysit: false` skips `update-push` and `direct` but not `fixed`.
  - `--in-flight` skips `direct`.
  - A skip reads neither the graph nor the checkpoint.
  - On the start path, read failures exit 1 with no stdout.
  - Usage errors exit 2 before REPO.md is read. The tests remove REPO.md, so a script that read it first would exit 1.
- `python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py`: 19 tests, pass.
- `test_allow.py`: 4 tests, pass. `test_pass_context.py`: pass.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests, OK, 36 skipped (discord.py is not installed locally; REPO.md Tooling gaps).
- Each acceptance spec added or edited:
  - `tests/acceptance/test_babysit_start.py`, run with `cd <checkout>/tests/acceptance && timeout 300 python3 -m unittest test_babysit_start`, and through run.sh as `timeout 300 python3 -m unittest discover -s tests/acceptance -p test_babysit_start.py`. Result: OK.
  - `commands.acceptanceSetup` is empty.

No pre-existing test was edited.

## Doc claims

- `scripts/babysit-start.sh` header: every sentence is checked against the code below it.
  - "a usage error exits 2 before any file is read": argument checks (lines 54-86) all come before the first `[[ -d $project ]]`.
  - "fixed is never skipped": the skip condition is `$babysit == false && $caller != fixed`, and the in-flight skip is reachable only with `direct` because of line 72.
  - Exit 1 list: each item has a `fail` in bash or Python.
  - Exit 3, "one line per entry whose recorded head is absent or differs": `stale` collects every entry.
- `commands/upgrade.md`: "without the `babysit-start.sh` rule the babysitting start after an update push or FIXED push that rebased PRs above it, and after a `direct` Rebases run, is denied, so nothing starts there". This holds because manage.md Babysitting step's denied-call bullet starts nothing.
- `commands/manage.md` Babysitting step: "The Auto-merge caller makes no call, since its exit 0 bullet already waits on the next PR's checks; nor does base-behind, whose `milestone=none` row the open-PR pass re-checks." The Auto-merge exit 0 bullet and open-PR pass "Candidates are the graph rows with `milestone=none`" both make this true.
- `commands/manage.md` Babysitting step: "the top child is the top of the stack (`rebase.sh`'s stack check refuses an open PR based on it)". The rebase.sh header, step 3, says "no open PR is based on the top child".
- `commands/manage.md` Babysitting step: "`rebase.sh` and the rebase agent both go bottom-up and stop at the first failure". The rebase.sh header says "stopping at the first failure". The agent half is taken from the ticket Scope; `agents/rebase.md` was not re-read.
- `commands/manage.md` Babysitting step, exit 0 with start: "the recorded `headSha`, which the script checked against each tip passed". The script compares `openPRs.<PR>.headSha` to every entry.
- `commands/manage.md` and `scripts/pass-context.sh`: "a Rebases step ... or a rebase an owner answer or the user directs, and ends in its babysitting step". This matches the new `direct` caller bullet and the Babysitting step. Only the three callers make the call, and the sentence names the step, not a call.
- `docs/guide.md`: "`babysit-start.sh` (decides the babysitting start after a Rebases run)". This is the script's stated job.
- The rest of the prose follows the ticket Scope wording and the caller table.

## Pinned outputs

None. The stdout wording is mine, as Scope allows ("The implementer words each reason"):
- `start #<PR> <branch> <sha>`
- `skip: REPO.md babysit is false, so <caller> starts no babysitting`
- `skip: babysitting in flight on #<PR>..., which reaches the rebased PRs`
- `head-mismatch #<PR> <branch>: recorded <sha>|none, passed <sha>`

## Bug regression at base

- Regression test: `tests/acceptance/test_babysit_start.py` (the acceptance spec).
- Base: `origin/main` 0793c9f07b3ed89747bb7819f3acb08c6c21e63b.
- I created the scratch checkout `regress-ENG-167` at base and copied the test in. It was removed afterwards.
- Command: `timeout 300 python3 -m unittest discover -s tests/acceptance -p test_babysit_start.py`.
- Result: `FAILED (failures=46)`. For example, `test_every_entry_is_checked [first entry differs]` failed at `assert_line` (test line 57, called from 98) with `(127, '') != (3, 'head-mismatch #11 ...')`. `test_start_is_the_first_listed_entry` failed the same way, expecting `start #11 ...`.
- At base the script does not exist, so nothing decides or starts babysitting after a Rebases run. That is the bug.
- Mutation M46 reproduces base behavior inside the new script: it never prints a start. Every start row fails under it.

## Mutation checks

- The checks ran in the scratch checkout `mutate-ENG-167`, created from the branch at tip dc19b2a. The task checkout was clean, so nothing needed copying.
- Provisioning: none was needed. The tests and script use only stdlib Python, and the repo has no lockfile, no `codegen`, and no `acceptanceSetup`.
- Driver: `.mut-implementer-ENG-167/run.py` inside the scratch. It ran one break per run, then `git checkout -- <file>` and `git diff --exit-code` after each.
- `tree-record.sh` on the task checkout, before and after: status listing empty, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. The two match.
- I deleted two precondition assertions on fixture data that no break could fail. Both were redundant: a missed substitution already fails the case loudly.
  - The old line 41 checked that the template has `babysit: true`.
  - The old line 150 checked the `edit_graph` substitution count.
- In the table, S is `scripts/babysit-start.sh` and T is `tests/acceptance/test_babysit_start.py`.

| Item (T:line) | Break (file:line, change) | Failed at (T:line) | Alternative for a stated choice |
|---|---|---|---|
| T:65 test_start_is_the_first_listed_entry (claim: first entry) | S:153 print `branches[-1]` (M1) | T:78 via T:57 | starts at a higher entry instead of the first |
| T:77 row "direct, three children" | M1 | T:78 | |
| T:77 row "direct, two children above the lowest" | M1 | T:78 | |
| T:77 row "direct, one child" | S:94 also skip when `$caller == direct` (M2) | T:78 | |
| T:77 row "update-push, pushed PR then children" | M1 | T:78 | starts at a rebased child |
| T:77 row "update-push, pushed PR only" | S:94 also skip `update-push` (M3) | T:78 | update-push skipped |
| T:77 row "fixed, FIXED PR then children" | M1 | T:78 | starts at a rebased child |
| T:77 row "fixed, FIXED PR only" | S:94 skip `fixed` (M4) | T:78 | fixed skipped |
| T:78 assertion | M1, M2, M3, M4, M46 (S:153 prints a skip, base behavior) | T:78 | |
| T:82 test_every_entry_is_checked (claim: every entry) | S:141 `zip(branches[:1], shas[:1])` (M5) | T:98 | checks only the first entry |
| T:96 row "first entry differs" | S:150 `if False:` (M6) | T:98 | |
| T:96 row "higher entry differs" | M5 | T:98 | first entry only |
| T:96 row "higher entry absent" | M5; S:149 `head or "none"` to `head` (M7) | T:98 | |
| T:96 row "two entries stale" | S:149 `break` after the first stale entry (M8) | T:98 | |
| T:98 assertion | M5, M6, M7, M8 | T:98 | |
| T:102 test_babysit_false_skips_only_the_automatic_callers (claim) | S:94 `$babysit == false` for all callers (M9) | T:111 | fixed also skipped |
| T:110 row update-push | S:94 `$caller == direct` (M10) | T:111 | |
| T:110 row direct | S:94 `$caller == update-push` (M11) | T:111 | |
| T:110 row fixed | M9 | T:111 | |
| T:111 assertion | M9, M10, M11 | T:111 | |
| T:113 test_in_flight_skips_direct (claim) | S:98 `if false` (M12) | T:121 | no in-flight skip |
| T:119 row ['12'] | M12 | T:121 | |
| T:119 row ['11','12'] | S:99 print only `${in_flight[0]}` (M13) | T:121 | |
| T:121 assertion | M12, M13 | T:121 | |
| T:123 test_a_skip_reads_neither_graph_nor_checkpoint (claim) | S:94 read the graph via `graph.sh list` before the skips (M14); look up each branch's row before the skips (M15) | T:142 | reads the graph before deciding a skip |
| T:138 row "babysit false, branch with no graph row" | M15 | T:142 | row lookup first |
| T:138 row "babysit false, no graph or checkpoint" | M14 | T:142 | graph read first |
| T:138 row "in flight, branch with no graph row" | M15 | T:142 | row lookup first |
| T:138 row "in flight, no graph or checkpoint" | M14 | T:142 | graph read first |
| T:142 assertion | M14, M15 | T:142 | |
| T:146 test_start_path_read_failures | M16 to M25 | T:173 | |
| T:168 row "listed branch has no graph row" | S:123 missing row becomes PR 99 (M16) | T:173 via T:60 (exit 3) | |
| T:168 row "graph row has no PR" | S:125 regex accepts empty (M17) | T:173 | |
| T:168 row "graph PR cell is not a number" | S:125 regex accepts `#13` (M18) | T:173 | |
| T:168 row "two graph rows share the branch" | S:123 `if not mine:` (first row used) (M19) | T:173 | |
| T:168 row "checkpoint is not JSON" | S:132 ValueError gives `{}` (M20) | T:173 | |
| T:168 row "no checkpoint" | S:132 OSError gives `{}` (M21) | T:173 | |
| T:168 row "openPRs is not an object" | S:138 `open_prs = {}` (M22) | T:173 | |
| T:168 row "openPRs entry is not an object" | S:144 `entry = {}` (M23) | T:173 | |
| T:168 row "headSha is not a string" | S:147 `head = None` (M24) | T:173 | |
| T:168 row "no graph" | S:104 a missing graph prints a skip and exits 0 (M25) | T:173 | |
| T:170 assertion (control start before the break) | M1 | T:170 | |
| T:173 assertion | M16 to M25 | T:173 | |
| T:175 test_repo_md_read_failures | M26 to M28 | T:185 | |
| T:182 row "babysit not true or false" | S:92 anything but false is true (M26) | T:185 | |
| T:182 row "babysit absent" | S:92 `babysit=${babysit:-true}` (M27) | T:185 | |
| T:182 row "no REPO.md" | S:90 a missing REPO.md prints a skip and exits 0 (M28) | T:185 | |
| T:185 assertion | M26, M27, M28 | T:185 | |
| T:189 test_usage_errors_exit_2_before_any_read (claim: before any read) | S:54 check REPO.md before the arguments (M42) | T:208 (all 13 rows) | reads REPO.md first |
| T:207 row "auto-merge caller" | S:57 accept `auto-merge` (M29) | T:208 | |
| T:207 row "base-behind caller" | S:57 accept `base-behind` (M30) | T:208 | |
| T:207 row "no entry" | S:73 check dropped (M31) | T:208 | |
| T:207 row "entry without =" | S:77 check dropped (M32) | T:208 | |
| T:207 row "bad branch name" | S:79-80 check dropped (M33) | T:208 | |
| T:207 row "sha too short" | S:81 `{5,40}` (M34) | T:208 | |
| T:207 row "sha not hex" | S:81 `[0-9a-g]` (M35) | T:208 | |
| T:207 row "repeated branch" | S:83 check dropped (M36) | T:208 | |
| T:207 row "--in-flight with update-push" | S:72 `$caller != fixed` (M37) | T:208 | |
| T:207 row "--in-flight with fixed" | S:72 `$caller != update-push` (M38) | T:208 | |
| T:207 row "--in-flight not a number" | S:64 accept `#?` (M39) | T:208 | |
| T:207 row "--in-flight without a value" | S:63 check dropped (M40); the script then dies on `set -u` with exit 1 | T:208 | |
| T:207 row "--in-flight after an entry" | S:62 check dropped (M41) | T:208 | |
| T:208 assertion | M29 to M42 | T:208 | |
| T:57 assertion (assert_line) | M1 to M15, M46 | T:57 (from T:78, 98, 111, 121, 142, 170) | |
| T:60 assertion (assert_silent exit and stdout) | M16 to M42 | T:60 (from T:173, 185, 208) | |
| T:61 assertion (stderr message) | S:48-49 usage prints nothing (M43); S:52 bash fail prints nothing (M44); S:115 Python fail prints nothing (M45) | T:61 (from T:208, 185, 173) | |
| criterion 8: test_allow_coverage fails without the rule | scripts/allow.sh drop the babysit-start rule (M47) | tests/acceptance/test_allow_coverage.py:235 (`bash babysit-start.sh: no allow.sh rule matches`) | |

## Codegen, build, lint

- `codegen` and `build` are empty in REPO.md.
- `lint` (bash -n, py_compile, and `shellcheck -S warning`, with shellcheck installed): zero issues.
- The diff against base touches only files the ticket names: the script, the test, allow.sh, init.md, upgrade.md, manage.md, pass-context.sh, and guide.md. No tool artifacts.

## Invariant check

- **Rules agree across agents**: I searched `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md` for statements of when babysitting starts, "start the wait", and "launch no agent". Every site the ticket lists was edited or checked.
  - The Auto-merge exit 0 bullet stays true.
  - Open-PR pass step 2 and `run` step 0.5 in-flight skips stay true: a walk the Rebases step starts is one more in-flight case.
  - The pass-context sentence and the `pass-context.sh` header gained the `direct` route and the babysitting step, so the two still agree.
- **Merging stays gated**: the script reads state only and prints a line. A GREEN still merges only through Auto-merge, under its Head pin.
- **Plugin paths stay portable**: the new prompt call uses `${CLAUDE_PLUGIN_ROOT}/scripts/babysit-start.sh`.
- **State upgrades are never skipped**: no REPO.md field or state format changed, so no migration is needed.

## Unverified assumptions added

None. The tests run the real `graph.sh` on real files and fake nothing external.

## Out-of-scope findings

- **CHANGELOG is gone**: the ticket's Re-spec 1 and 2 mention a CHANGELOG entry, but `origin/main` 285e2d2 removed CHANGELOG.md and the current Scope names none. I added none.
- **Different exit for a missing REPO.md**: `scripts/rebase.sh` treats a missing REPO.md as a usage error (exit 2), while `babysit-start.sh` treats it as a read failure (exit 1), as the ticket's exit table specifies.
- **Unknown old tip on `direct`**: manage.md Rebases had no rule for `<parent>`/`<old tip>` on an owner-directed run. I added a minimal `direct` caller bullet and pointed the unknown-old-tip case at the rebase agent. Review may want tighter wording.

## Verdict
verdict: needs_review
tip: dc19b2ad13a1e13bdd5a0d01c433d56f93d3ba39
