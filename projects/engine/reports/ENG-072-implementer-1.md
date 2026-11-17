# ENG-072 implementer report 1

- Ticket: ENG-072 (Bug, risk high)
- Branch: eng-072-needs-spec-routing-latest-reports
- Tip: 6f718ae (one commit on origin/main f5133df)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-072-needs-spec-routing-latest-reports
- The checkout did not exist before the call, so the own-commit check was skipped (common.md Checkouts, Skips).

## Files touched

- `scripts/next.sh`: adds the `report <id> <agent>` and `gaps <id>` subcommands. Adds one order rule (`numbered`, `latest`, `awaits_gate`) that `report`, `gaps`, and the pick's `regate` list share, and drops `last`. Adds argument checks and rewrites the header (usage, the shared counter, exit codes) and the comment above `regate`. The pick form skips `discovery.sh` and `board.py` when it runs a subcommand.
- `commands/manage.md`: the Files launch-prompt line and the report-path paragraph (the `report` call, run right before each launch, a failed or empty call launches nothing, never pick `n` by hand). The research report path takes its path from `report`. Owner answers, Affects one ticket: the `gaps` fold rule. The Re-spec route points to Owner answers. The Mode next parenthetical uses the shared counter. The simplify brief path takes its path from `report`.
- `references/common.md`: the two Reports sentences now state the shared counter and the fallback.
- `tests/acceptance/test_next.py`: renumbers the fixtures of the existing needs_spec cases to the shared counter and adds 7 tests.
- `tests/acceptance/test_manage_next_calls.py` (new): a section-scoped text-presence test on `commands/manage.md`.
- `CHANGELOG.md`: one Unreleased entry.

## Tests

- `tests/acceptance/test_next.py`: 20 tests, all pass. The new ones:
  - `test_needs_spec_row_with_ticket_report_and_no_gate_forces_run`: a ticket report with no gate report picks `run`, forced, and names the row.
  - `test_report_numbers_past_every_kind_of_the_id_only`: table cases for none, cross-kind, numeric (`ticket-9` and `spec-gate-10` give 11), a prefix-sharing id (`ENG-10-*` is ignored for `ENG-1`), and names with no tail (`ENG-1-rca.md`, `drive-20261116-0930.md`). Each case also checks that the reports dir listing does not change.
  - `test_report_creates_no_reports_dir`.
  - `test_gaps_names_the_latest_gate_only_while_no_ticket_report_is_newer`: table cases for no reports, ticket only, gate newest, the latest of two gates (`9`/`10` with an older ticket), a newer ticket, another id's gate, and rca/drive names.
  - `test_shared_counter_sequence_routes_pick_and_gaps_together` (the regression): every path comes from `report`. Two re-specs give ticket-1 and ticket-2, and the pick is `run`. The gate's path is `spec-gate-3`, the pick is `continue`, and `gaps` prints it. A re-spec gives `ticket-4`, and the pick is `run`, forced. At each step, "the pick names the row" holds exactly when `gaps` prints nothing.
  - `test_usage_errors_exit_2_with_empty_stdout`: an unknown subcommand, `report` with no agent, `report` with no id, `gaps` with no id, and an id holding a `/`.
  - `test_missing_project_exits_1_and_non_directory_exits_2`.
- `tests/acceptance/test_manage_next_calls.py`: 3 tests, all pass.
  - `test_manage_holds_every_required_call_and_rule_in_its_section`.
  - `test_an_item_moved_to_another_section_is_missing`: moves each item into another section and asserts the check reports exactly that item. This test automates the scoping criterion.
  - `test_a_fenced_comment_is_not_a_heading`.
- Full `commands.acceptance`: 336 tests, OK. `commands.unit`: 74 tests, OK (21 skipped because discord.py is not installed locally).

## Pre-existing tests edited

- `test_next.py:test_respecced_needs_spec_row_forces_run`: the fixture changed from `ticket-1, spec-gate-1, ticket-2` to `ticket-1, spec-gate-2, ticket-3`. The assertions are unchanged. The ticket's Scope allows this: "their fixture names may be renumbered to the shared counter".
- `test_next.py:test_needs_spec_row_waiting_on_owner_continues`: the fixture changed from `ticket-1, spec-gate-1` to `ticket-1, spec-gate-2`. The assertions are unchanged, under the same rule.
- `test_report_numbers_compare_as_numbers` is unchanged.

## Regression (Bug ticket)

- Base: origin/main f5133df7b240699257d4a6f2ee279280020f3ff2, in the scratch checkout `regress-ENG-072`, now removed.
- Command: `python3 -m unittest test_next.NextTest.test_shared_counter_sequence_routes_pick_and_gaps_together test_manage_next_calls`, run in `tests/acceptance` with both new test files copied in.
- What failed:
  - The sequence test failed in `path_of("report", ...)` with `AssertionError: 3 not less than or equal to 1 : pick: continue`. The base has no `report` subcommand: it ignores the extra arguments and prints the three pick lines. Before the fix, numbering was per-kind prose, so this is the base's form of the defect: no rule gives the shared `n`. The "report counts per kind" mutation below shows that the same test also fails on a per-kind counter, which was the base behaviour (`AssertionError` on the `ticket-1`/`ticket-2` path, then on the pick).
  - `test_manage_next_calls`: 10 failures. `test_manage_holds_every_required_call_and_rule_in_its_section` failed, and all 8 subtests of the moved-item test failed, because none of the calls exist at the base.

## Mutation checks (each break was undone; `git diff` was clean against the commit before the commit was made)

A script made each `next.sh` break and ran the named tests, then restored the file.

| Break in scripts/next.sh | Failed on |
|---|---|
| `report` counts only its own kind (`if k == sub[2]`) | report table [counts across kinds] and [compares as numbers] path mismatches; the sequence test on the `ticket-2`/gate path |
| `n` kept as a string (`int(max(str(n)...))+1`) | report table [compares as numbers]: `ENG-1-ticket-10.md != ENG-1-ticket-11.md`. A cruder break (no `int`) failed the pick test `test_report_numbers_compare_as_numbers` (`continue`) |
| bare-prefix match (`%s.*-(.+)-(\d+)`) | report [skips a prefix-sharing id] path; gaps [gate newest], [latest of two gates], [rca and drive names] |
| `n` from a file count, not tails | report [compares as numbers] and [skips names without an n tail] |
| `report` creates the dir and file | `test_report_creates_no_reports_dir` (`True is not false`); report table listing diffs |
| `gaps` ignores a newer ticket | gaps [newer ticket] (`path != None`); sequence "exactly one" assertion |
| `latest` takes `min` | gaps [latest of two gates] |
| order rule flipped (`<`) | `test_respecced...` (`continue != run`), `test_needs_spec_row_waiting_on_owner_continues`, ticket-only test, sequence |
| a ticket-only row is not re-gated (default 10**9) | `test_needs_spec_row_with_ticket_report_and_no_gate_forces_run` |
| the pick ignores the order rule | waiting-on-owner test and the sequence (both `continue` expected) |
| `report:3` accepted | usage [report without agent] `1 != 2` |
| unknown subcommand accepted | usage [unknown subcommand] `0 != 2` |
| `gaps:2` accepted | usage [gaps without id] `1 != 2` |
| a `/` in the id accepted | usage [id with a slash] `0 != 2` |
| `${1:?}` replaced by `${1-}` | `test_missing_project_exits_1...` `2 != 1` |

Required-item deletions in `commands/manage.md`, as the ticket requires. A script deleted each item in turn from its section only, ran `test_manage_holds_every_required_call_and_rule_in_its_section`, and restored the file. Every run exited 1 with an assertion that names the missing item:

- the `gaps` call in Owner answers
- passing the Gaps together with the answer in Owner answers
- the failed-`gaps` no-re-spec rule
- the `report` call in Files
- the shared-counter fallback in the launch-prompt line
- the failed-`report` no-launch rule
- the `report` call at the research path (Owner questions)
- the `report` call in the simplify brief (Batch gate)

Separately, `test_an_item_moved_to_another_section_is_missing` shows that each item placed in another section does not satisfy its check.

## Stages

- `bash -n` and `shellcheck -S warning` on `scripts/*.sh` and `migrations/*.sh`: pass (the full `commands.lint`: LINT-OK).
- No `build` or `codegen` is configured.
- Scratch run under `/tmp/eng072-run` (TMPDIR unset), with a relative project dir:
  - `report ENG-1 ticket` with `ticket-1`, `spec-gate-2`, and `rca` present printed `/tmp/eng072-run/f/projects/p/reports/ENG-1-ticket-3.md`.
  - `gaps` printed the `spec-gate-2` path.
  - The pick printed three lines and exited 0.
  - `gaps` with no id exited 2; no argument exited 1.
  - The scratch dir was removed afterwards.

## Doc claims

- next.sh header, "Reports of one id share one counter: reports/<id>-<kind>-<n>.md, any kind, and a higher n is a newer report. Names without a -<n>.md tail do not count.": `numbered` uses fullmatch of `<id>-(.+)-(\d+)\.md`, and `report` takes the max over every kind.
- next.sh header, "report prints the absolute path ... n is one above the highest n of any of the id's reports (1 when none). Creates nothing.": the `report` branch prints `os.path.join(abspath(project)/reports, ...)` and writes nothing.
- next.sh header, "gaps prints ... latest spec-gate report when no ticket report of the id is newer; prints nothing otherwise.": the `gaps` branch.
- next.sh header, the exit line:
  - 1: `${1:?}`, or an uncaught Python read error such as a PermissionError (`read()` catches only FileNotFoundError).
  - 2: the `-d` check, the `case` for an unknown subcommand or a wrong argument count, and the id/agent loop. Each writes to stderr before Python runs, so stdout is empty.
- next.sh comment above `regate` matches `awaits_gate`.
- manage.md Files, "Reports of one id share one counter across agents, so a higher `n` is a newer report." and "it only reads, so two calls before either agent writes return the same `n`": the `report` branch writes nothing.
- manage.md launch line, "use the n one above the highest n of any report of this id, whatever its kind": this matches the `report` rule.
- manage.md Owner answers, "It prints a path: that spec-gate report's Gaps are not folded in yet.": `gaps` prints only when `not awaits_gate` (no newer ticket report). "(on `opus`: it resolves gate findings, Risk and model choice)" agrees with the Risk table's ticket row ("opus (re-spec that must resolve gate findings ...)").
- manage.md Mode next, "a higher `n` on the counter an id's reports share (Files)": `awaits_gate`.
- common.md Reports, "Reports of one id share one counter whatever the agent, so a higher `n` is a newer report." and "when the path exists, take the `n` one above the highest `n` of any report of that id": these restate the manage.md rule.
- CHANGELOG entry: each clause matches the diff above (reread against the whole branch diff).

## Pinned outputs

None. The ticket pins no engine-returned values.

## Invariant check

- Merging stays gated: no gh, PR, or merge call was added.
- Rules agree across agents:
  - Report numbering is now stated the same way in manage.md (Files, research, simplify brief, Mode next) and common.md Reports.
  - `agents/debugger.md` and `agents/review.md` name `<id>-<kind>-<n>.md` and defer to common.md, so they agree.
  - The grep for "next free" finds only `agents/tech-lead.md` stale-body `<k>`, a separate series the ticket keeps.
- Plugin paths stay portable: every new call is `${CLAUDE_PLUGIN_ROOT}/scripts/next.sh`, and `test_allow_coverage` passes with ENG-073's `next.sh *` rule.
- No state layout or REPO.md field change, so no migration is needed.

## Unverified assumptions added

None. Nothing in the tests fakes an external behaviour.

## Deviations and notes

- `next.sh` also exits 2 when an id or agent is empty or holds a `/`. This is input validation, so a report path cannot leave `reports/`. The ticket did not name this case. It is a usage error under the existing code 2 and adds no new exit code.
- Extra arguments after a subcommand's arguments are a usage error (exit 2).
- A legacy tie (`ticket-N` and `spec-gate-N`) counts as the gate being newer: `gaps` prints the gate, and the pick is `continue`, as at the base.

## Out-of-scope findings

None.

## Status

needs_review
