# ENG-284 review 6

- Branch `eng-284-port-rebase`, tip `b822cf6d9026ce26bc83bd337f89e3a289ba60d7`, base `origin/main` at `753efc82` (also the model's `origin.commit`).
- Full review (first review of this ticket). Scratch: `worktrees/review-eng-284-port-rebase`, made with `checkout.py scratch`. The prompt's `checkout.sh` no longer exists since the checkout port.
- UI inspection: not run. `commands.preview` is empty and the diff has no browser UI.

## Blocking findings

None.

## Acceptance criteria

1. Model loads, is total, passes on both impls, every exit and action row covered: **pass**. `rebase.json` has exits 0-4, each reached. Every header `action:` row has a transition: bookkeeping (caller-automerge/reconcile), resync (fork-behind), babysit-start (caller-fixed/update-push/direct), one-pr (fork-conflict), from (caller-conflict), needs-you refusal (refuse-*), whole-stack behind (fork-stacked, fork-new-parent-tip), whole-stack other (caller-mismatch), needs-you 1/2 (caller-failure, caller-usage). Each of the 9 post-states has an `impossible` `*` entry. The implementer's run shows 126 pass. I did not run tests (review runs no acceptance tests).
2. `origin.commit` is the PR base tip, `origin.path` is `scripts/rebase.sh`: **pass** (`753efc82` == merge-base == origin/main). The implementer reports that commit `7d14d4b0` passes on the live `.sh` with no `py` tests.
3. Clean two-child stack: **pass**. Model `clean` ends in `bc-pushed`, whose predicate `rebased()` checks own commits in order on the new parent tip, with the lease in `push()` (rebase.py:573).
4. Conflict in the second child: **pass**. Model `conflict` ends in `b-pushed` with no scratch left. `test_a_conflicted_replay_is_aborted_in_the_scratch` checks the abort. `caller-conflict` checks `rebase-agent from X`.
5. Stack-check mismatch pushes nothing: **pass**. There is one model row per rule (mm-*), each `to: "="`. `mm-unlisted-top` has B clean. The implementer's move-check-after-push break fails it.
6. Lease rejection: **pass**. Model `lease` ends in `b-pushed-c-moved`, and the plain `--force` break fails `test_py_lease`.
7. Verify by author, author date, and message: **pass**. Model `verify-fails` and `copied` cover it. Each row of `test_verify_matches_author_author_date_and_whole_message_not_the_subject` fails under the subject-only alternative (mutation record).
8. Fork-form refusals and non-refusals: **pass**. Covered by refuse-merge-state, refuse-no-row, refuse-two-rows, refuse-awaiting, refuse-unexpected-tip, refuse-no-origin, fork-stacked, fork-new-parent-tip, and graph-fails (exit 1).
9. `action:` line rules: **fails as worded, met by the contract**. One action line comes after any `cleanup:` line (cleanup-fails), and with no `--caller` there is no action line and the checkpoint is untouched (`clean` ends in `bc-pushed` with no record). The last clause, "`--caller behind` without the fork form and the fork form with another caller exit 2 with nothing on stdout", contradicts the base: `rebase.sh` sets its EXIT trap before parsing, so these usage errors print `action: needs-you`. The base header says so too ("on every exit path after --caller parsed", row "1, 2, any other"), and the pre-existing `CallerTest.test_caller_and_form_must_agree` asserts it. The port keeps the base behavior (model `usage-behind-hex`, `usage-fork-other-caller`). This is what Scope 2 ("Keeps every `.sh` quirk"), the ticket's Out of scope ("any change to what `rebase` decides, prints, or exits with"), the design ("A port never fixes behavior"), and criterion 18 all require. Those sources decide the case, so I treat this as a wording error in the criterion, not an open spec question (see Non-blocking notes).
10. Head record: **pass**. Covered by caller-fixed (bc-recorded, other checkpoint keys checked in `classify`) and record-skips (non-numeric `pr` cell, missing row). An unreadable checkpoint is caught by the `except (ImportError, ValueError, OSError)` kept from the base.
11. Signal: **pass**. Model sigterm and sigint, plus the TERM/INT table in `test_the_action_line_is_printed_on_a_signal_exit` with the `python3 ... rebase.py` cmdline regex. cleanup-fails keeps exit 4 and `test_the_action_line_follows_a_cleanup_line` keeps exit 0.
12. Unexpected git status: **pass**. Model ancestor-error (128) and count-error, each exit 1 with `failed B:` and `to: "="`. The implementer's breaks reading them as no or zero fail them.
13. Unexpected exception: **pass**. `PortTest.test_an_unexpected_exception_exits_1_through_the_cleanup` checks no Traceback, the scratch removed, and `action: needs-you` last.
14. `.py` callee names: **pass**. The test assertions are: checkout scratch at test_rebase.py:119, cleanup at :131, graph list at :573, push at :925, usage at :910, head record at :917. The model callee rows use `\.(sh|py)`. A grep finds no `rebase.sh` text in rebase.py's output.
15. `rebases.py` parses both forms: **pass**. `test_a_head_not_recorded_line_of_either_name_records_the_pushed_head` is unchanged (test_rebases.py:166).
16. Call lines and statements name `rebase.py`, and the `.sh` is deleted: **pass**. All Scope 3 sites are edited, plus the manage.md reconcile `integrated` row. A grep outside migrations finds only the model `origin.path`, the `old_scripts` read and `.replace` in the header test, and the both-forms row of test_rebases.py. `test_allow_coverage` passes.
17. Docstring equals the base header: **pass**. I diffed it myself (the only difference is the opening `"""`), and `PortTest.test_the_header_is_the_shell_header_with_the_name_changed` checks it.
18. Pre-existing tests keep their assertions: **pass**. Every edit is a path, name, or stub change (Scope 4) or an added assertion. No assertion was removed or loosened.
19. Suite, prompt tests, lint, py_compile: **pass**. I ran `commands.lint` (exit 0). For the suite I relied on the implementer's run: 155/155 at `14ab04d6`, and only a docstring changed after that.
20. No INVARIANTS.md regressions: **pass** (below).

## Invariants

- Merging stays gated: **holds**. rebase.py calls git, `gh pr list`, `checkout`, `graph`, and `push` only. It makes no pr create, ready, or merge call.
- Rules agree across agents: **holds**. Every statement naming the script changed together. rebases.py runs it through `script_cmd`.
- Plugin paths stay portable: **holds**. The agents/rebase.md call line uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped, and no owner answer is lost: **not touched** (no templates, state-format, or bot change).

## Port equivalence (traced against base rebase.sh)

I traced each step against the base: argument order and checks, the REPO.md field regex (first matching line, an empty capture included), the `seen` check, the scratch `created` parse, the gh stderr + stdout cause concat quirk, and the stack-check heredoc. That heredoc's uncaught-exception path gives `(0, "")`, which equals the base's empty-check stop. I also traced the graph rows and `IFS` read (`bash_fields`), the `rev` and `ancestor` outcomes per call site, the stderr inheritance of `rev-list`, `diff --diff-filter=U`, and `rev-parse --git-path` (as at the base), and `checkout -q` stdout inheritance. Verify keeps the base's capture of merge-base output and its `Traceback` first line on a git failure. The push error grep, the pushed-then-record order, the action table precedence, cleanup order (abort, remove, then action), and signal deferral while a child runs (as bash's trap does) all match. `state.update_checkpoint` writes by tempfile and `os.replace` with a `BaseException` unlink, so a signal raised inside `record_head` cannot corrupt the checkpoint. I found no behavior difference on a production-reachable input.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- Criterion 9's last clause (ticket line "`--caller behind` without the fork form and the fork form with another caller exit 2 with nothing on stdout") should read "exit 2 with `action: needs-you` as the only stdout line". This is a mechanical ticket fix for the manager or spec-gate. The code is right as is.
- rebase.py:196: a signal that lands after `Popen` returns but before `self.child = p` raises `Interrupted` with the child still running and unwaited. A push could then finish after cleanup removed the scratch. The window is a few bytecodes, and I could not reproduce it.
- rebase.py:181-183: a second signal during cleanup calls `os._exit(1)` at once. This drops the `action:` line and can leave the scratch while a cleanup child runs. The base defers to the end of the running child. It only happens on a second signal; rebases.py's timeout is SIGKILL either way.
- The criterion 6 "lease without the expected value" mutation cannot fail here (the implementer notes this): the scratch's tracking ref equals the step-1 tip. The plain `--force` mutation does fail.
- rebase.py:319-323: an unreadable or non-regular REPO.md gives "no REPO.md in" where the base gives "REPO.md has no host". This cannot be reached in practice.
- The base out-of-scope finding the implementer recorded (`gh: auth requiredexited non-zero`) should be filed as the `[follow-up ENG-284]` BACKLOG item.

## Coverage

- Reviewed: scripts/rebase.py (whole file, against base scripts/rebase.sh line by line), scripts/rebases.py diff, tests/acceptance/models/rebase.json, test_rebase_model.py, the test_rebase.py diff, test_rebases.py, test_allow_coverage.py, agents/rebase.md, agents/tech-lead.md, commands/init.md, manage.md, upgrade.md, docs/guide.md, references/manage/prs.md, and rework.md.
- `mutation-items.py check` over origin/main with implementer-5 printed nothing blocking. It skipped models/rebase.json as an unrecognized kind. No acceptance-test report exists, so there were no `--skip-hash` or `--skip-item` flags. I checked claim rows by reading: each name claim of the added tests has a row whose failing line asserts that claim.
- `commands.lint`: exit 0.
- REPO.md Review checklist: I applied Every diff, Engine prompts, and Scripts. Bot, Hook, and Shared code do not apply.
- Not run: acceptance tests (gate rule) and LSP (not available).

## Verdict
verdict: APPROVE
tip: b822cf6d9026ce26bc83bd337f89e3a289ba60d7
