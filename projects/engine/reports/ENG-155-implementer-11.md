# ENG-155 implementer 11

- Ticket: ENG-155 (rework after Re-spec 4, risk high)
- Branch: eng-155-manage-driver-handoff-and-guide
- Tip: 0fc8d6f322ec3adb8a7e3c2c8591267a9aaa4bfb (one new commit on f98572e)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-155-manage-driver-handoff-and-guide
- Base: origin/main 7992c24. `checkout.sh task` printed `reused ... f98572e`. The checkout had no `origin/<branch>` ref, so the own-commit check was skipped (common.md Checkouts, Skips). The tip did not change.

## What changed this pass (Re-spec 3 and 4)

The rest of the work at f98572e stands as the ticket says: `list` and `done`, the allow lists, the guide, the template, Rework in place, and Mode `drive`/`status`.

- `scripts/driver-handoff.py`: new read-only `route <PROJECT_DIR> <key> [<pr state>]`.
  - Return and error lines print `route: <key> <kind>`.
  - A `state` line reads its row's status through `graph.sh get` (the copy beside the script). An `in_progress` row prints `relaunch: <key> <id>`; any other status prints `retire: <key> row <id> is <status>`.
  - A `ci` or `auto-merge` line prints `route: <key> <kind> #<n>` only when the row is `in_review`, `checkpoint.json` `openPRs` has the key `<n>`, and the PR state is `OPEN`. Otherwise it prints `retire:` with the first check that failed.
  - Exits: 1 no file or no valid line with that key; 2 usage, including a PR state that is missing, given for the wrong kind, or not one of `OPEN`/`MERGED`/`CLOSED`; 4 a read or parse failure, or no graph row.
  - Factored out a shared `entries()` generator for `list` and `route`.
  - Header: the empty-field rule now says what the code checks, `route` is documented, and `done` is said to remove a later line that reuses the key.
- `tests/acceptance/test_driver_handoff.py`: new tests for the empty-field rule, `done` of a reused key, and `RouteTest`. `RouteTest` covers the state table, return/error, the ci/auto-merge liveness table for both kinds, and an exits table; every `route` call asserts the three files are byte-identical. New usage rows for `route`. Assertions were reordered and some dropped after the mutation check (see below).
- `commands/manage.md` Driver handoff, rewritten:
  - a `route` call for each `line:`, after `gh pr view <n> --repo <host>/<repo> --json state` for ci/auto-merge lines (a failed `gh` call keeps the line);
  - what to do on each `route` output and exit;
  - the `return` bullet now names both changes the driver already made;
  - a `state` relaunch on the recorded branch;
  - a `ci` line re-runs its CI wait;
  - `done` timing per kind, which stays prose and is bounded by tested code;
  - the Open-PR-pass recovery claim is removed.
- `docs/guide.md`: the handoff paragraph and the `LOOP` row now describe `route`.

## Files touched (this pass)

- scripts/driver-handoff.py: `route` subcommand, `entries()` helper, header.
- tests/acceptance/test_driver_handoff.py: route, empty-field, and reused-key tests; usage rows.
- commands/manage.md: Driver handoff routing and `done` timing.
- docs/guide.md: the driver-handoff paragraph under the pass driver, and the `LOOP` row script column.

## Tests run

- `python3 -m unittest test_driver_handoff test_allow_coverage` (cwd tests/acceptance, under `timeout 300`): 35 tests, OK. These are the single-file runs derived from `commands.acceptance`; `commands.acceptanceSetup` is empty.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests, OK (36 skipped, discord.py not installed, per Tooling gaps).
- Invariants the tests encode:
  - a malformed line never prints as `line:`;
  - spaces in the why are kept, but an empty earlier field is malformed;
  - `done` removes every line with the key (whole key, not a prefix or line index) and leaves the file byte-identical on exit 1;
  - a failed rewrite exits 4 and keeps the file;
  - `route` never retires an `in_progress` state row and never relaunches another status;
  - ci/auto-merge route only a live PR (open, `in_review`, recorded in `openPRs`);
  - `route` changes no file;
  - usage errors exit 2 with empty stdout.

## Pre-existing tests edited

None outside this branch's own new file. `test_allow_coverage.py` was not edited.

## Doc claims (added or changed this pass)

- driver-handoff.py header: "An empty field among the first six (two spaces in a row before the why) is malformed. The why is everything after the sixth space, so spaces in it, leading or two in a row, are kept as written; a why of only spaces is malformed." Source: `problem` (`line.split(" ", 6)`, `"" in fields`, `not fields[6].strip()`).
- Header `route` block (outputs, the liveness conditions, `graph.sh ... get <id>`, `<pr state>` required/refused/three values, exits 0/1/2/4). Source: `cmd_route`, `row_status`, `open_prs`, `main`.
- Header `done`: "That includes a later line that reuses the key, which `list` reports as malformed." Source: `cmd_done` `kept` filters every line by first field.
- manage.md:
  - "pass its `state` field (`OPEN`, `MERGED`, or `CLOSED`) as `<pr state>`". Source: `PR_STATES`.
  - The `retire:`/`relaunch:`/`route:` outputs and exits 1/2/4. Source: `cmd_route`.
  - "What bounds a wrong order is tested code: a repeat after a stop meets `route` again, which retires a `state` line whose row left `in_progress` and a `ci` or `auto-merge` line whose PR is no longer live, and a second `done` of a key is a no-op." Source: `cmd_route` state and ci branches; `cmd_done` returns 1 with no write when no key matches.
  - "A stop before `done` repeats the routing in the next pass: `route` retires a line whose PR merged or closed or whose row left `in_review`". Source: `cmd_route` checks.
- guide.md: "a CI or auto-merge line whose PR is no longer live (open, its row `in_review`, and recorded in `checkpoint.json` `openPRs`) is retired unrouted"; "a row the driver left `in_progress` gets its implementer relaunched". Source: `cmd_route`, together with the manage.md routing.

## Pinned outputs

None pinned from an engine. `route` and `retire` lines are this script's own format; the retire tests match `retire: <key> <non-empty reason>`, not the reason text.

## Mutation checks

All checks ran in the `mutate-ENG-155` scratch, made with `checkout.sh scratch ... mutate-ENG-155 <branch> <branch>` at 0fc8d6f.

- Provisioning: none was needed. There is no lockfile, codegen, or acceptanceSetup, and the tests use only the stdlib.
- `tree-record.sh` on the task checkout:
  - before: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`;
  - after the scratch was removed: empty listing, the same hash. They match.
- Each break was applied to `scripts/driver-handoff.py` by a runner script in the scratch, followed by `git checkout -- scripts/driver-handoff.py` and `git diff --exit-code`.
- One break survived: M59, the first form of "PR state optional for ci", which the second clause of the guard still caught. It was rewritten as below and then failed its rows.
- Failing lines below are in test_driver_handoff.py. Breaks are in scripts/driver-handoff.py.

| item | break (file:line, change) | failing assertion |
|------|---------------------------|-------------------|
| :54 test, :58 | :131 `else 0` -> `else 5` | :58 |
| :59 (claimed: in file order) | :113 iterate `sorted(lines)` | :59 |
| :61 test, :63 | :123 no-file `return 1` -> `0` | :63 |
| :65 test, :67 row h1 | :62 drop `review` from AGENTS | :70 [h1] |
| :67 row h2 / h3 / h5 / h6 | :61 drop `error` / `state` / `ci` / `auto-merge` from KINDS | :70 [h2] / [h3] / [h5] / [h6] |
| :67 row h4 (batch id) | :83 reject ids with more than one `-` | :70 [h4] |
| :70 | :62 (as row h1) | :70 |
| :71 | :131 `else 5` | :71 [h1..h6] |
| :73 test, :90 row too few fields | :79 pad missing fields with `-` | :93 |
| :90 row an empty field | :80 drop `"" in fields` | :93 |
| :90 row why of only spaces | :80 `not fields[6].strip()` -> `not fields[6]` | :93 |
| :90 row key not h<digits> | :64 KEY `[a-z][0-9]+` | :93 |
| :90 row unknown kind | :87 drop kind check | :93 |
| :90 row unknown agent | :89 drop agent check | :93 |
| :90 row reused key | :85 drop seen check | :93 |
| :90 row return `-` agent / report / word | :91 check `(report, word)` / `(agent, word)` / `(agent, report)` | :93 each |
| :90 row ci agent not babysitter | :93 drop ci-agent check | :93 |
| :90 row ci why not #n / auto-merge why not #n | :95 apply only to `auto-merge` / only to `ci` | :93 each |
| :93 | :79 (as too-few row) | :93 |
| :95 | :131 `return 0` always | :95 (all 13 rows) |
| claimed: valid lines still print | :126 `if valid and not bad` | :93 |
| :97 test, :104 row inside the why (choice: spaces kept) | :80 reject any `"  "` in line (the old header's rule, as a working implementation) | :107 [inside] |
| :104 row at the start of the why | :80 also reject a why with leading space | :107 [at the start] |
| :104 row before the why | :79 `re.split(r" +", line, 6)` (whitespace-run split) | :107 [before] |
| :107 | :79 (as before row) | :107 |
| :108 | :131 `return 0` always | :108 [before] |
| :112 test, :115 | :219 rewrite path `return 0` -> `5` | :115 |
| :116 (claimed: keeping order) | :202 `kept = sorted(...)` | :116 |
| :118 test, :121 | :207 delete path `return 0` -> `5` | :121 |
| :122 | :206 `if not any(...)` -> `if not kept` (blank line left, file kept) | :122 |
| :124 test, :128 (choice: whole key, not prefix) | :202 `not line.startswith(key)` (prefix match removes h10 for h1) | :128 |
| :129 | :203 absent-key `return 1` -> `0` | :129 |
| :132 | :200 done no-file `return 1` -> `0` | :132 |
| :134 test, :136 | :219 `return 5` | :136 |
| :138 (claimed: retired line not listed again) | :213 `os.replace` -> `os.unlink(tmp)` | :138 |
| :141 (choice: key, not line position) | :202 remove the line whose 1-based index matches the key digits | :141 |
| :142 | :203 `return 0` | :142 |
| :144 test, :147 | :85 drop seen check | :147 |
| :149 | :219 `return 5` | :149 |
| :151 (choice: both lines, not the first only) | :202 remove only the first line with the key | :151 |
| :152 | :131 `return 3` always | :152 |
| :154 test, :164 | :217 catch OSError and `return 1` | :164 |
| :165 | :218 drop `{e}` from the message | :165 |
| :166 | :209 truncate the file before the temp write | :166 |
| :167 | :215 drop `os.unlink(tmp)` | :167 |
| :196 (route changes no file) | :182 state retire calls `cmd_done` | :196 (via :208) [ready, rework, tested] |
| :200 | :182 state retire exits 5 | :200 |
| :201 | :182 `retire: {key}` with no reason | :201 |
| :203 test, :205 row in_progress | :182 compare to `in-progress` | :210 |
| :205 row ready / rework / tested | :182 relaunch `in ("in_progress", "ready")` / `"rework"` / `"tested"` (the "relaunch as for ready/rework" alternative) | :212 -> :201 per row |
| :210 | :182 (as in_progress row) | :210 |
| :212 | :182 (as ready row) | :212 |
| :214 test, :216 row return / error | :177 `kind == "error"` / `kind == "return"` | :220 [route: h1 return] / [route: h2 error] |
| :220 | :177 (as return row) | :220 |
| :222 test, :233 rows live (ci, auto-merge) | :188 `int(n) not in prs` (int keys) | :238 both kinds |
| :233 rows merged (both kinds) | :190 `state == "CLOSED"` (only closed is dead) | :241 -> :201 |
| :233 rows closed (both kinds) | :190 `state == "MERGED"` | :241 -> :201 |
| :233 rows row moved off in_review (both kinds) | :186 skip the status check | :241 -> :201 |
| :233 rows no openPRs entry (both kinds; choice: that PR's entry, not any entry) | :188 `not prs` | :241 -> :201 |
| :238 | :188 (as live) | :238 |
| :241 | :190 (as merged) | :241 |
| :243 test, :258 row no handoff file | :167 `return 0` | :266 |
| :258 row key absent | :169 `return 0` | :266 |
| :258 row key only a malformed line holds | :168 drop `valid and` | :266 |
| :258 rows ci / auto-merge without PR state | :173 make the PR state optional for ci and auto-merge | :266 both |
| :258 row unknown PR state | :173 drop the `PR_STATES` membership check | :266 |
| :258 rows return / state given a PR state | :173 accept a PR state on any kind | :266 both |
| :258 row no graph row | :138 return `""` instead of raising | :266 |
| :258 row unparsable checkpoint | :152 return `{}` on ValueError | :266 |
| :266 | :167 (as no-file row) | :266 |
| :267 | :175 usage message to stdout | :267 (all exit-2 rows) |
| :271 test, :284 row no subcommand | :224 `if argv and ...` | :286 |
| :284 row unknown subcommand | :224 arity default `(2,)`, and :234 dispatch non-`done` to list | :286 |
| :284 rows list without dir / list extra arg | :223 list arity `(1, 2)` / `(2, 3)` | :286 each |
| :284 rows done without dir / done without key | :223 done arity `(1, 3)` / `(2, 3)` | :286 each |
| :284 rows route without key / route extra arg | :223 route arity `(2, 3, 4)` / `(3, 4, 5)` | :286 each |
| :286 | :224 (as no-subcommand) | :286 |
| :287 | :225 `print(USAGE)` to stdout | :287 (all 8 rows) |

Assertions deleted because no realistic break could fail them:
- the post-`done` no-file `assertFalse(exists)`, a state that already held before the call;
- route's one-stderr-line check;
- UsageTest's file-unchanged check.

The absent-key and rerun tests now check content before the exit code, so the prefix and index breaks fail on content.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (`commands.lint`): clean, shellcheck ran.
- `git diff --stat origin/main` names only the ticket's files, and no tool changed any other file.

## Invariant check

- **Rules agree across agents.** `driver-handoff` routing is stated only in commands/manage.md (and described in docs/guide.md and upgrade.md's cost clause). A grep of agents/, pipelines/, and references/ finds no other statement.
- **Merging stays gated.** `route` is read-only and merges nothing. The `auto-merge` routing is Batch gate step 5 (Auto-merge, unchanged), and `ci` routing is Mode `babysit`.
- **Plugin paths stay portable.** The new manage.md call uses `${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py`.
- **State upgrades are never skipped.** No REPO.md field or state file format changed; the handoff file format is ENG-152's. No migration is needed.

## Unverified assumptions added

None. `route` reads TASK-GRAPH.md through the real `graph.sh`. The PR state is passed as an argument, which the ticket's assumption already lists.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 0fc8d6f322ec3adb8a7e3c2c8591267a9aaa4bfb
