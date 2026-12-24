# ENG-284 implementer report

- Ticket: ENG-284, Port rebase.sh to rebase.py (Feature, risk high)
- Branch: `eng-284-port-rebase`, tip `b822cf6d9026ce26bc83bd337f89e3a289ba60d7`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-284-port-rebase`
- Base: `origin/main` at `753efc82f44712d4a6ebfd2b27b90754c20f6ac0` (the model's `origin.commit`)
- Checkout call: a new checkout, so no pre-call record and no own-commit check (common.md Skips).

Commits, in the order the design sets:
1. `7d14d4b0` the model and its test, passing on the live `rebase.sh`: 63 tests, `sh` only. At this commit no `rebase.py` exists, so no `py` tests are generated.
2. `60e84ab3` `scripts/rebase.py` and `test_rebase.py` switched to it.
3. `0656117c` the callers.
4. `9c364d19` deletes `scripts/rebase.sh`.
5. `63532738`, `2d3f69c1`, `14ab04d6` test fixes found by the mutation checks; `b822cf6d` one docstring.

## Files touched

- `scripts/rebase.py` (new): the port. The module docstring is the base header with `rebase.sh` changed to `rebase.py`. Callees run through `plugin.script_cmd`. The stack-check, verify, and head-record heredocs are now methods. `state` and `mdtable` are imported inside the head record, as the heredoc imported them.
- `scripts/rebase.sh`: deleted.
- `tests/acceptance/models/rebase.json` (new): `kind` stateful, `origin` `scripts/rebase.sh` @ `753efc82`. It has 10 states, 63 inputs, 63 transitions, and 9 `impossible` entries (`from: <post-state>, input: "*"`).
- `tests/acceptance/test_rebase_model.py` (new): the `ModelCase` subclass. One origin is built per process and copied into each scratch. Each input writes the gh stub's PR list and any scenario extras (a step the stub runs during `gh pr list`, a git shim that fails one call, a verify-breaking hook).
- `tests/acceptance/test_rebase.py`: runs `scripts/rebase.py`. The signal test is a TERM/INT table. It gains `PortTest` (header, `.py` names, the exception path) and two `RebaseTest` cases (verify fields, rebase abort).
- `tests/acceptance/test_rebases.py`: the stub is now a Python `rebase.py`; the two `head of ... not recorded` stderr texts name `rebase.py`.
- `tests/acceptance/test_allow_coverage.py`: the `collect_calls` case uses the `python3 .../rebase.py` call line.
- `scripts/rebases.py`: docstring mentions of `rebase.sh` now say `rebase.py`. The regex that accepts both forms and the `rebase_sh` helper are unchanged.
- `agents/rebase.md`: the call line is now `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rebase.py"`, plus the description and the base-behind-merge mention.
- `agents/tech-lead.md`, `commands/init.md` (Permissions), `commands/manage.md` (the `--with-prs` statement, the Rebases scratch-table row, and the reconcile `integrated` row, which the search found beyond the ticket's list), `commands/upgrade.md` (the permissions text and the missing-rule line), `references/manage/prs.md`, `references/manage/rework.md`, `docs/guide.md`: `rebase.sh` changed to `rebase.py`.

A grep over `agents commands pipelines references docs templates README.md scripts bot hooks tests .github integrations` for `rebase.sh` now finds only:
- the model's `origin.path`;
- the `old_scripts` read and the `.replace` in the header test;
- the both-forms row of `test_rebases.py`.

No reader in `scripts/` or `bot/` parses the callee names in rebase's output.

## Tests run

- `test_rebase_model`: 126 pass (63 transitions × `sh` from `old_scripts(753efc82)` and `py`), no skips. They encode:
  - every exit code 0 to 4;
  - every usage failure in the header (14 inputs; with `--caller` stdout is `action: needs-you`);
  - every stack-check mismatch (no PR, wrong base, unlisted PR on a lower or the top child, old tip not an ancestor, no own commits, old tip equal to the new parent tip, old tip not the fork point, old tip not a commit);
  - each fork-form refusal with `--caller behind` giving `needs-you` (merge state CLEAN, no row, two rows, `awaiting_merge`, unexpected tip, no origin branch), plus one without `--caller`;
  - fork mismatches that are not refusals giving `whole-stack`, and an unreadable graph giving exit 1;
  - a clean replay with and without `--merged`, a patch-identical commit dropped, and a conflict;
  - replay, verify, and push failures (children below are pushed), and a lease rejection;
  - every caller's `action:` line for exits 0 to 4;
  - the head record of each pushed child, and its skips (`#11` pr cell, no row);
  - a `cleanup:` line before the `action:` line;
  - SIGINT and SIGTERM during `gh`;
  - a `merge-base --is-ancestor` status of 128 and a failing `rev-list --count`, each exit 1 with nothing pushed.

  Rows that hold a sha or a scratch path match by regex. Rows that name a callee match `checkout\.(sh|py)`, `graph\.(sh|py)`, and `push\.(sh|py)`.
- `test_rebase`: 46 pass. This is the pre-existing suite on the `.py`, plus:
  - `PortTest`: the header equals the base header with the name changed (read from `old_scripts`); usage lines and the head record name `rebase.py`; a silent push failure names `push.py`; an injected `RuntimeError` exits 1 with no traceback, the scratch removed, and the `failed ... ; action: needs-you` lines.
  - Verify rejects a replayed commit whose author, author date, or message body differs while the subject matches.
  - A conflict runs `git -C <scratch> rebase --abort`.
- Full acceptance suite (`python3 scripts/test-parallel.py`) at `14ab04d6`: 155/155 modules pass (350 s). After the last docstring commit I reran `test_rebase.PortTest` and `test_rebase_model`: 130 pass.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 run, OK, 66 skipped (discord.py is absent, a Tooling gap).

An acceptance spec here means `tests/acceptance/test_rebase.py`, `test_rebase_model.py`, `test_rebases.py`, and `test_allow_coverage.py`. Each was run alone, for example `cd tests/acceptance && timeout 600 python3 -m unittest test_rebase_model`; `commands.acceptanceSetup` is empty. All pass.

## Pre-existing tests edited

- `test_rebase.py`, every `s.run("scripts/rebase.sh", ...)`: now `.py` (Scope 4).
- `test_rebase.py:mismatch_cases`: the docstring names `rebase.py` (Scope 4).
- `test_rebase.py:CallerTest.test_the_action_line_is_printed_on_a_signal_exit`: three changes.
  - The `/proc` cmdline regex matches `python3 .../rebase.py` (Scope 4).
  - It is a TERM/INT table (criterion 92: "one table row each").
  - It gains asserts that the scratch was made and removed (criterion 92). Its original asserts are kept.
- `test_rebase.py:CallerTest.test_the_action_line_follows_a_cleanup_line`: gains `assertEqual(done.returncode, OK)` (criterion 92: the cleanup line "leaves the exit code unchanged"). Its original asserts are kept.
- `test_rebases.py`: `REBASE_STUB` is now Python, written as `rebase.py` (Scope 4: a copied real `rebase.py` would beat a `.sh` stub).
- `test_rebases.py:StackTest.test_clean_update_push_records_heads_and_starts_babysitting_at_the_pushed_pr` and `test_aborted_agent_is_needs_you_and_babysits_only_the_rebased_children`: the stub's stderr text names `rebase.py` (Scope 4). `test_a_head_not_recorded_line_of_either_name_records_the_pushed_head` is unchanged and still feeds both forms (criterion 96).
- `test_allow_coverage.py:test_...` (the `collect_calls` case at line 163): the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rebase.py"` call line (Scope 4).

## Doc claims

Each changed prompt or doc sentence swaps `rebase.sh` for `rebase.py`. `scripts/rebase.py` exists and is the file `rebases.py` runs (`plugin.script_cmd("rebase")`, which prefers `.py`), so each stays true. The `agents/rebase.md` call line is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rebase.py"`, and `test_allow_coverage` covers it.

The module docstring is proven equal to the base header by `PortTest.test_the_header_is_the_shell_header_with_the_name_changed`.

Comments and docstrings added in `scripts/rebase.py`:
- "A SIGINT or SIGTERM; a BaseException so no `except Exception` step swallows it." (`Interrupted`; `check_prs`, `verify`, and `record_head` all have `except Exception`).
- "Output as a shell command substitution holds it: trailing newlines dropped." (`trimmed`: `rstrip("\n")`).
- "What `IFS=$'\t' read -r` puts in n variables: tab runs split, the last takes the rest." (`bash_fields`).
- "Processes. A SIGINT or SIGTERM while a child runs ends the run once that child exits, as a shell's trap does; at any other time it ends the run at once." (`on_signal` raises only when `self.child is None`; `run` raises after `communicate` when `signalled`).
- "(status, stdout bytes, stderr bytes); 127 when it cannot start, 128+n when killed by signal n." (`run`).
- "The PR rules of step 3: None, or (child index, cause) of the first rule that fails. A fork-form merge state that fails also marks the mismatch a refusal." (`check_prs`).
- "The fork form's graph rule: exactly one row for the child, and it is in_review." (`check_graph`).
- "0 yes, 1 no; any other merge-base status is a failure, so a broken repo never passes a check." (`ancestor`, kept from the base).
- "The commit rules of step 3; returns (new parent tip, old parent tips, origin tips)." (`check_commits`).
- "'' when HEAD holds the child's own commits on `new`; else the text that says why." (`verify`).
- "openPRs.<PR>.headSha for a pushed child (header, Head record); a skip is one stderr line." (`record_head`).

## Pinned outputs

None pinned from an engine. The model records two `.sh` quirks as the port keeps them:
- `gh-fails` / `caller-failure`: `failed B: gh pr list: gh: auth requiredexited non-zero; unprocessed above: C`.
- `count-error`: stderr is `fake git: refused` (the base leaves `rev-list`'s stderr through).

## Mutation checks

`at b822cf6d9026ce26bc83bd337f89e3a289ba60d7 eb8d291ddde715af` (the same hash as at `14ab04d6`, where the breaks ran; only `scripts/rebase.py`'s docstring changed after that).

How the checks ran:
- The breaks ran in the `mutate-ENG-284` scratch (`checkout.py scratch "$PROJECT_DIR" mutate-ENG-284 eng-284-port-rebase eng-284-port-rebase`, at `14ab04d6`). No provisioning was needed: stdlib only, no codegen, no lockfile.
- Each break was one edit set to `scripts/rebase.py` in the scratch, then `python3 -m unittest <test>` in `tests/acceptance`, then `git checkout -- scripts/rebase.py` and `git diff --exit-code`, run by a driver in `/tmp/implementer-ENG-284/`.
- `tree-record.py` on the task checkout before the scratch was created: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing. After `checkout.py remove`: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty listing. They match.
- An earlier round at `2d3f69c1` did not match, because I edited the task checkout during that round. It found the gaps that `14ab04d6` fixes, and every break was rerun at `14ab04d6`.
- `mutation-items.py` skipped `models/rebase.json` (unrecognized kind). The generated model tests are not items; extra model breaks are listed after the table.

| item | break | alternative | failing assertion |
|------|-------|-------------|-------------------|
| tests/acceptance/test_rebase.py:200 | rebase.py:257 abort skipped (`if self.in_rebase()` -> `if False`) | | tests/acceptance/test_rebase.py:209 |
| claim tests/acceptance/test_rebase.py:200 "a conflicted replay is aborted" | rebase.py:257 abort skipped | | tests/acceptance/test_rebase.py:209 |
| claim tests/acceptance/test_rebase.py:200 "in the scratch" | rebase.py:258 abort run without `-C <scratch>` | abort in the cwd repo | tests/acceptance/test_rebase.py:209 |
| claim tests/acceptance/test_rebase.py:200 "conflicted" | rebase.py:568 conflict reported as `failed`, exit 1 | | tests/acceptance/test_rebase.py:206 |
| tests/acceptance/test_rebase.py:206 | rebase.py:568 conflict reported as `failed`, exit 1 | | tests/acceptance/test_rebase.py:206 |
| tests/acceptance/test_rebase.py:209 | rebase.py:257 abort skipped | | tests/acceptance/test_rebase.py:209 |
| tests/acceptance/test_rebase.py:328 | rebase.py:592 verify result ignored (`if why` -> `if False`) | | tests/acceptance/test_rebase.py:346 |
| claim tests/acceptance/test_rebase.py:328 "matches author" | rebase.py:502 compare `own[j][3:]` (date, message) | match without author | tests/acceptance/test_rebase.py:346 [author] |
| claim tests/acceptance/test_rebase.py:328 "author date" | rebase.py:502 compare name, email, message only | match without author date | tests/acceptance/test_rebase.py:346 [author date] |
| claim tests/acceptance/test_rebase.py:328 "whole message" | rebase.py:502 compare author, date, and subject line only | subject in place of whole message | tests/acceptance/test_rebase.py:346 [message body] |
| claim tests/acceptance/test_rebase.py:328 "not the subject" | rebase.py:502 compare author, date, and subject line only | subject in place of whole message | tests/acceptance/test_rebase.py:346 [message body] |
| tests/acceptance/test_rebase.py:335 | rows: author / author date / message body, breaks as the three claim rows above | | tests/acceptance/test_rebase.py:346 (each row's own subTest) |
| tests/acceptance/test_rebase.py:346 | rebase.py:592 verify result ignored | | tests/acceptance/test_rebase.py:346 |
| tests/acceptance/test_rebase.py:347 | rebase.py:506 message "is not an own commit" | | tests/acceptance/test_rebase.py:347 |
| tests/acceptance/test_rebase.py:348 | rebase.py:591 verify moved after the push | verify after push | tests/acceptance/test_rebase.py:348 |
| tests/acceptance/test_rebase.py:863 | rebase.py:261 `sys.exit(1)` after the cleanup line | | tests/acceptance/test_rebase.py:863 |
| tests/acceptance/test_rebase.py:870 | row TERM: rebase.py:615 handler for SIGINT only; row INT: rebase.py:615 handler for SIGTERM only | | tests/acceptance/test_rebase.py:882 [TERM]; tests/acceptance/test_rebase.py:882 [INT] |
| tests/acceptance/test_rebase.py:882 | rebase.py:622 signal exit code 143 | 128+n status | tests/acceptance/test_rebase.py:882 |
| tests/acceptance/test_rebase.py:883 | rebase.py:202 no raise after the child; rebase.py:630 `code = 1` when signalled (the run finishes) | finish, then exit 1 | tests/acceptance/test_rebase.py:883 |
| tests/acceptance/test_rebase.py:885 | rebase.py:581 `make_scratch()` dropped | | tests/acceptance/test_rebase.py:885 |
| tests/acceptance/test_rebase.py:886 | rebase.py:632 cleanup skipped when signalled | | tests/acceptance/test_rebase.py:886 |
| tests/acceptance/test_rebase.py:892 | rebase.py:5 docstring "a conflict" -> "conflicts" | | tests/acceptance/test_rebase.py:905 |
| claim tests/acceptance/test_rebase.py:892 "is the shell header" | rebase.py:5 docstring "a conflict" -> "conflicts" | | tests/acceptance/test_rebase.py:905 |
| claim tests/acceptance/test_rebase.py:892 "with the name changed" | rebase.py:6 docstring keeps `rebase.sh` | base name kept | tests/acceptance/test_rebase.py:905 |
| tests/acceptance/test_rebase.py:905 | rebase.py:5 docstring "a conflict" -> "conflicts" | | tests/acceptance/test_rebase.py:905 |
| tests/acceptance/test_rebase.py:907 | rebase.py:217 prefix `rebase.sh: ` | base prefix | tests/acceptance/test_rebase.py:910 |
| claim tests/acceptance/test_rebase.py:907 "usage lines name rebase_py" | rebase.py:218 `usage: rebase.sh` | base name | tests/acceptance/test_rebase.py:910 |
| claim tests/acceptance/test_rebase.py:907 "head record name rebase_py" | rebase.py:522 `rebase.sh: head of` | base name | tests/acceptance/test_rebase.py:917 |
| tests/acceptance/test_rebase.py:909 | rebase.py:221 `Stop(1)` | | tests/acceptance/test_rebase.py:909 |
| tests/acceptance/test_rebase.py:910 | rebase.py:217 prefix `rebase.sh: ` | base prefix | tests/acceptance/test_rebase.py:910 |
| tests/acceptance/test_rebase.py:916 | rebase.py:522 `sys.exit(1)` after a skip line | | tests/acceptance/test_rebase.py:916 |
| tests/acceptance/test_rebase.py:917 | rebase.py:522 `rebase.sh: head of` | base name | tests/acceptance/test_rebase.py:917 |
| tests/acceptance/test_rebase.py:919 | rebase.py:575 fallback `push.sh exited non-zero` | `.sh` callee name | tests/acceptance/test_rebase.py:925 |
| claim tests/acceptance/test_rebase.py:919 "a failed push" | rebase.py:574 push status ignored | | tests/acceptance/test_rebase.py:924 |
| claim tests/acceptance/test_rebase.py:919 "names push_py" | rebase.py:575 fallback `push.sh exited non-zero` | `.sh` callee name | tests/acceptance/test_rebase.py:925 |
| tests/acceptance/test_rebase.py:924 | rebase.py:574 push status ignored | | tests/acceptance/test_rebase.py:924 |
| tests/acceptance/test_rebase.py:925 | rebase.py:575 fallback `push.sh exited non-zero` | `.sh` callee name | tests/acceptance/test_rebase.py:925 |
| tests/acceptance/test_rebase.py:927 | rebase.py:623 `except Exception` -> `except ArithmeticError` | | tests/acceptance/test_rebase.py:942 |
| claim tests/acceptance/test_rebase.py:927 "exits 1" | rebase.py:624 `code = 3` | | tests/acceptance/test_rebase.py:941 |
| claim tests/acceptance/test_rebase.py:927 "through the cleanup" | rebase.py:624 `r.dir = ""` (cleanup skipped) | | tests/acceptance/test_rebase.py:945 |
| tests/acceptance/test_rebase.py:942 | rebase.py:623 `except ArithmeticError` (exception propagates) | | tests/acceptance/test_rebase.py:942 |
| tests/acceptance/test_rebase.py:944 | rebase.py:581 `make_scratch()` dropped | | tests/acceptance/test_rebase.py:944 |
| tests/acceptance/test_rebase.py:945 | rebase.py:624 `r.dir = ""` (cleanup skipped) | | tests/acceptance/test_rebase.py:945 |
| tests/acceptance/test_rebase.py:946 | rebase.py:625 no stop line (`if r.children` -> `if False`) | | tests/acceptance/test_rebase.py:946 |

Extra breaks on the generated model tests (criteria 86, 87, and 93; not items), all in the same scratch:

| break | model test | failed at |
|-------|------------|-----------|
| rebase.py:420 `rc > 1` -> `False` (status read as "not an ancestor") | test_py_ancestor_error | modelcheck.py:396 (exit 4 != 1) |
| rebase.py:456 rev-list failure ignored (read as 0 commits) | test_py_count_error | modelcheck.py:396 (exit 4 != 1) |
| rebase.py:573 plain `--force` | test_py_lease | modelcheck.py:396 (exit 0 != 1) |
| rebase.py:583 PR mismatch check moved after the push loop | test_py_mm_unlisted_top | modelcheck.py:400 (pushed lines before the mismatch) |
| rebase.py:259 scratch removal skipped | test_py_conflict | modelcheck.py:406 (no state true) |

Four assertions no break could fail alone were deleted before the table was built:
- the base-text precondition in the header test;
- `assertNotIn("rebase.sh")` in the usage test, where stderr is already pinned whole;
- `refs()` and `assertNotIn("push.sh")` in the push test, where the git shim blocks every push and the stdout is pinned whole.

## Codegen, build, lint

- codegen and build: not set.
- `commands.lint` (bash -n over `migrations/*.sh`, py_compile over `bot scripts tests/acceptance`, shellcheck (present), `test_allow_coverage`, `test_load_budget`, `migration-check.py`): exit 0 at `14ab04d6`.
- `python3 -m py_compile scripts/rebase.py` passes at `b822cf6d`.
- No stage was skipped. `git diff --stat origin/main` names only the 16 files above, with no stray tool edits.

## Invariant check

- Merging stays gated: upheld. `rebase.py` calls only `gh pr list`, git, `checkout.py`, `graph.py`, and `push.py`. It opens, un-drafts, and merges nothing.
- Rules agree across agents: upheld. Every statement naming the script in `agents/`, `commands/`, and `references/` changed together. `test_load_budget` passes; `manage.md` is the same size, because `sh` and `py` are the same length.
- Plugin paths stay portable: upheld. The call line uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped: not touched. No `templates/` change and no state format change, so no migration.
- No owner answer is lost: not touched. No `bot/` change.

## Unverified assumptions added

None. The tests fake the gh PR list (a stub, as before) and the failing git statuses (a shim on PATH). Both are already in the ticket's list. Real git is used for everything else, including the lease rejection, the patch-identical drop, and the conflict.

## Defects fixed in code this ticket adds

Neither was a behavior change from the base; both are py-only paths.
- `scripts/rebase.py` cleanup: an earlier draft re-raised the pending signal inside the cleanup's own git calls, which skipped the action line and printed a traceback. Now a pending signal is acted on only before cleanup starts (`run`: `if self.signalled and not self.exiting`). Tests: `test_py_sigterm`, `test_py_sigint`, and the TERM/INT rows of `test_the_action_line_is_printed_on_a_signal_exit`.
- `scripts/rebase.py` `Interrupted` is a `BaseException`, so the stack check's `except Exception` (which mirrors the heredoc's uncaught-exception path) cannot swallow a signal. Covered by the same tests.

## Notes for review

- Criterion 90 conflicts with the base behavior and with a pre-existing test. It says `--caller behind` without the fork form, and the fork form with another caller, "exit 2 with nothing on stdout". The base `rebase.sh` prints `action: needs-you` there, because `--caller` was parsed, and `CallerTest.test_caller_and_form_must_agree` asserts that stdout. Ticket Scope 2 ("Keeps every `.sh` quirk") and criterion 99 (pre-existing tests keep their assertions) both require keeping it. I kept the base behavior: model rows `usage-behind-hex` and `usage-fork-other-caller` give `stdout: ["^action: needs-you$"]`. Only a bad `--caller` value prints nothing on stdout (`usage-bad-caller`). The criterion's wording should be fixed in the ticket.
- Criterion 87's "a lease without the expected value" mutation cannot fail any test here. The scratch's `origin/<child>` tracking ref is the step-1 fetch, so `--force-with-lease=<child>` resolves to the same tip as `--force-with-lease=<child>:<tip>`. The plain `--force` mutation fails (`test_py_lease`).
- Small `.py` differences on paths no test or caller reaches:
  - A missing `gh` gives the stderr text `gh: command not found`, where bash adds its own `rebase.sh: line N:` prefix.
  - A `mktemp` failure prints no `mktemp:` diagnostic on stderr; the stdout line `failed <child>: mktemp failed` is kept.
  - An uncaught exception inside the stack check or the head record prints no traceback: stdout `base-mismatch <child0>: ; ...` and stderr `head of <c> not recorded: python3 failed` are kept as at the base.
- A new `py`-only behavior: an unexpected exception after parsing prints `failed <child>: unexpected error: <Type>: <msg>; unprocessed above: ...` and exits 1. This keeps the header's "outcome line on exit 1" true.

## Out-of-scope findings

- Base behavior, kept by the port and recorded in the model: `rebase.sh:275` builds the gh failure cause as `first_line "$(cat "$gh_err")${prs:-exited non-zero}"`. When gh prints an error and no stdout, the cause runs the two together: `gh pr list: gh: auth requiredexited non-zero` (model rows `gh-fails`, `caller-failure`). Per the design, this is a `[follow-up ENG-284]` BACKLOG.md item for the manager to file. The fix would drop the fallback when stderr is non-empty.

## Verdict
verdict: needs_review
tip: b822cf6d9026ce26bc83bd337f89e3a289ba60d7
