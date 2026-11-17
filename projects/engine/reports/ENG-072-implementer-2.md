# ENG-072 implementer report 2 (Rework 1, Re-spec 4)

- Ticket: ENG-072 (Bug, risk high)
- Branch: eng-072-needs-spec-routing-latest-reports
- Tip: 568b3fa9dc59b158627da2392a39bc78f07e39b6. It has two commits on origin/main fc8d420: the rebased e1f9ec6 (formerly 6f718ae) and the new 568b3fa.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-072-needs-spec-routing-latest-reports
- Own-commit check: skipped. The checkout had no `origin/eng-072-...` ref before the call (common.md Checkouts, Skips), and `checkout.sh task` reused it with the tip unchanged (6f718ae). I then ran `git rebase origin/main` by hand, as Required fix 1 asks. It applied cleanly with no conflicts.
- I ticked all five Required-fixes boxes in the ticket's `## Rework 1` section.

## Files touched (this pass)

- `scripts/next.sh`:
  - Adds `report <id> <agent> [count]`. The argument check accepts `report:5`, and a count must match `^0*[1-9][0-9]*$`, otherwise it exits 2 with a stderr message. The id/agent loop now checks only `${@:3:2}`. The Python `report` branch prints `count` paths starting at `first`.
  - Narrows the kind group in `numbered` to `([a-z][a-z-]*)`.
  - Updates the header: the usage line, the `report` description, the name rule, and the exit line (which now includes a bad count).
- `commands/manage.md`:
  - Files: adds the parallel-set exception. One count-form call serves the set, and the k-th path goes to the k-th launch. Launches with different agents of one id may share an `n`. The failure rule now reads "prints fewer paths than the launches it serves, do not launch those agents".
  - Owner questions: the research paragraph makes one count-form call per ticket or milestone id (`... report <ticket id or milestone id> research <launches>`), gives the k-th path to the k-th research launch, and a failed call stops every launch of that set.
- `tests/acceptance/test_next.py`:
  - New `test_report_count_prints_consecutive_paths_from_the_one_path_n`.
  - New name-rule rows `ENG-1-2-x-9.md` in both the report table and the gaps table.
  - 8 new usage-error rows: empty id, empty agent, extra argument to gaps, extra argument past report's count, extra argument to the pick form, count 0, negative count, non-number count.
- `tests/acceptance/test_manage_next_calls.py`:
  - The Files report anchor now ends with "` prints", so it no longer overlaps the count-form anchor.
  - New Files items: the count-form call and "the k-th path goes to the k-th launch".
  - The Files failure anchor is now "do not launch those agents".
  - The Owner questions items are the count-form research call (`... research <launches>`) and "give the k-th path to the k-th research launch".
- `CHANGELOG.md`: the Unreleased entry now covers the count form, the name rule, the exit 2 on bad arguments, and the research paths.

## Tests

- `python3 -m unittest test_next test_manage_next_calls`: 24 tests, OK.
- Full `commands.acceptance`: 337 tests, OK.
- `commands.unit`: 74 tests, OK (21 skipped because discord.py is not installed locally).
- Invariants the new tests encode:
  - The count form prints `count` distinct consecutive paths, and the first is the one-path form's path. It creates no file.
  - A bad count, an empty id or agent, or an extra argument exits 2 with stderr output and empty stdout.
  - A longer id's report does not move an id's `n`.
  - The manage.md parallel-set rule and the research count form stay in their own sections.

## Pre-existing tests edited

- `test_manage_next_calls.py` REQUIRED:
  - The Files report anchor gained "` prints" because the count-form anchor contains the old anchor, and the moved-item test failed on the overlap.
  - "do not launch that agent" became "do not launch those agents", because the prose now covers a set.
  - The research anchor gained ` <launches>`.
  - These items were added on the branch in review 1's tree, not on main. Re-spec 4's Scope ("extend test_manage_next_calls.py ... in its count form") calls for these changes.
- `test_next.py:test_usage_errors_exit_2_with_empty_stdout`: rows added only. The existing rows are unchanged.

## Regression (Bug ticket)

Recorded in implementer report 1, against base f5133df: the sequence test and `test_manage_next_calls` fail at the base. Re-running it at fc8d420 would show the same thing, because `next.sh` and the manage.md calls are unchanged between f5133df and fc8d420. The rebase applied with no conflict in these files.

## Mutation checks

`/tmp/eng072-mut/mutate.py` applied each break, ran the named module, and restored the file. After the run, `git status` showed only the intended edits, and the full suite then passed.

Breaks in `scripts/next.sh`, each run against `test_next`:

| Break | Failed on |
|---|---|
| Count ignored (`first + 1`) | `test_report_count_...`: the list has 1 path, 3 expected |
| Paths repeat an n (`% first`) | `test_report_count_...`: `research-5` where `-6` is expected |
| Paths skip an n (step 2) | `test_report_count_...`: `research-7` where `-6` is expected |
| Count regex `^[0-9]+$` (0 accepted) | usage [count 0]: `0 != 2` |
| Count regex `^-?[0-9]+$` | usage [count 0] and [negative count]: `0 != 2` |
| Count check dropped | usage [count 0] and [negative count]: `0 != 2`; [count not a number]: `1 != 2` |
| Kind group back to `(.+)` | report [skips a longer id with the id as a - prefix]: `ENG-1-ticket-10.md != ENG-1-ticket-2.md` |
| Agent not checked (`${@:3:1}`) | usage [empty agent]: `0 != 2` |
| Id not checked (`${@:4:1}`) | usage [id with a slash] and [empty id]: `0 != 2` |
| `gaps:4` accepted | usage [extra argument to gaps]: `0 != 2` |
| `report:6` accepted | usage [extra argument past report's count]: `0 != 2` |
| `:2` accepted | usage [extra argument to the pick form]: `0 != 2` |

Deletions in `commands/manage.md`, each run against `test_manage_next_calls`. In every row, `test_manage_holds_every_required_call_and_rule_in_its_section` failed and named the item:

| Item deleted | Failure named |
|---|---|
| The Files count-form call | "one count-form report call for a parallel set of one id and one agent" |
| The Files k-th rule | "each launch of a parallel set gets its own path" |
| The Files failed-report rule | "a failed report call launches nothing" |
| The count dropped from the research call, which still calls `report` | "count-form report call for the research paths" |
| The research k-th rule | "each research launch gets its own path" |

The other required items (gaps call, Gaps fold, failed-gaps rule, Files report call, fallback line, simplify call) were deletion-checked in report 1, and their anchors are unchanged, apart from the Files report call gaining "` prints". `test_an_item_moved_to_another_section_is_missing` still moves each item to another section and passes.

Gap I record honestly: the gaps-table row `ENG-1-2-x-9.md` cannot fail on the kind-group break. Under `(.+)` its kind is `2-x`, never `spec-gate`, so it does not change `gaps` either way. The row is there because Scope requires it. The report-table row is the one that pins the narrowing.

## Stages

- `commands.lint` (bash -n, py_compile, `shellcheck -S warning` on scripts/ and migrations/): LINT-OK.
- No `build` or `codegen` is configured.
- Hand run in a mktemp dir, removed afterwards:
  - With `ENG-1-ticket-2.md` and `ENG-1-2-x-9.md` present, `report ENG-1 research 3` printed `research-3`, `-4`, and `-5`, rc 0.
  - Counts `0`, `-1`, and `abc` each gave rc 2 with a stderr message.
  - `report ENG-1 research 2 x` gave rc 2.

## Doc claims

- next.sh header:
  - "report prints the absolute paths of the id's next <count> reports for <agent> (default 1), one per line with consecutive n; the first n is one above the highest n of any of the id's reports (1 when none). Creates nothing." This is the `report` branch: `first = max(...)+1`, `range(first, first + int(sub[3] if len(sub) > 3 else 1))`, and no write.
  - "Names without a -<n>.md tail do not count, and <kind> is a lowercase letter, then lowercase letters and `-`, so a longer id's report such as <id>-2-x-9.md does not count for <id>." This is `numbered`'s regex `%s-([a-z][a-z-]*)-(\d+)\.md`, fullmatch.
  - Exit line: "... or a count that is not a positive integer (each with a stderr message and empty stdout)". This is the `[[ ${5-1} =~ ^0*[1-9][0-9]*$ ]]` check, which echoes to stderr and exits 2 before Python runs.
- manage.md Files:
  - "The exception is a parallel set of launches with one id and one agent (the Owner questions research launches): take all its paths from one call with a count, ... It prints `<count>` paths with consecutive `n`, and the k-th path goes to the k-th launch." This is the `report` branch. The Owner questions research launches are the only same-id, same-agent parallel set (review 1, spec-gap note).
  - "Parallel launches of one id with different agents (review and acceptance-test) each make their own call and may share an `n`; their names differ." This is the Context contract. Names differ by `<agent>`.
  - "When the call exits non-zero or prints fewer paths than the launches it serves, do not launch those agents". This is the Context rule for a failed `report` call.
- manage.md Owner questions: "`<launches>` the number of research agents you launch for that id. It prints that many paths (... consecutive `n`); give the k-th path to the k-th research launch, so no two research agents write to one path." This is the `report` branch: distinct consecutive `n`. "one call" is made "for each ticket or milestone id", because a set's questions can block different ids ("the ticket or milestone it blocks").
- CHANGELOG: "both count only names whose kind is a lowercase agent name, so a longer id such as `<id>-2-x-9.md` does not count for `<id>`, and both exit 2 on bad arguments". `report` and `gaps` both go through `numbered`, and the bash argument checks exit 2. I reread the whole entry against `git diff origin/main` and found every clause accurate.

## Pinned outputs

None.

## Invariant check

- Merging stays gated: no gh, PR, or merge call was added.
- Rules agree across agents:
  - manage.md Files and Owner questions agree with each other.
  - common.md Reports ("`n` the number the manager gives") still holds with the count form.
  - No other agent, command, or pipeline launches a parallel same-id, same-agent set. Review 1 checked this, and I made no new launch.
- Plugin paths stay portable: the new calls use `${CLAUDE_PLUGIN_ROOT}/scripts/next.sh`. allow.sh's `next.sh *` rule covers the count argument.
- State upgrades: no names or layout changed, so no migration is needed.

## Unverified assumptions added

None.

## Out-of-scope findings

None new. Review 1's non-blocking notes still apply: tech-lead's stale-body `<k>` wording, and the discovery path in the Files launch line.

## Status

needs_review
