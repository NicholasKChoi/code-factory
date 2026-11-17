# ENG-072 review 1

- Branch: eng-072-needs-spec-routing-latest-reports, tip 6f718ae, base origin/main f5133df
- Mode: full review (first review)
- Verdict: **NEEDS_SPEC**

## Spec gap (NEEDS_SPEC)

1. `commands/manage.md:369-375` (research launch) with `commands/manage.md:157-161` (Files) - **parallel launches of one id and one agent get the same report path.**
   - Owner questions launches "one `code-factory:research` agent per decision question, all in parallel". Every one of those launches for a milestone (or ticket) uses the same id and agent (`report M2 research`).
   - The ticket's Context (Callers and contract, `report`), now in Files, says: "Run the call right before each launch, not ahead for several: it only reads, so two calls before either agent writes return the same `n`." Parallel agents launch together in one message, so every `report` call runs before any research agent writes. All of them get the same path, for example `M2-research-3.md`.
   - Effect: each research agent is told to write to the same file. A later writer either overwrites the earlier one or falls back to "one above the highest n", so its report lands at a path the manager never passed. Either way, the board's `research=reports/<file>.md` field (manage.md:419) cites the same report for two questions, so the owner reads the wrong research.
   - At the base, "the next free `n` (check with `test -e`)" was prose, and the manager could hand out distinct n's for a parallel set. The diff forbids that ("Never pick `n` by hand"). This regression is new.
   - The spec contradicts itself here: "right before each launch, read-only, never by hand" cannot give distinct paths to a parallel launch of one id and agent. The ticket author (re-spec) must choose one of:
     - (a) `report <id> <agent> [count]`, which prints `count` consecutive paths;
     - (b) research launches for one id run one at a time, with each agent's write before the next call;
     - (c) a per-question kind (`<id>-research-<question>-<n>.md`, which fits the name rule), noting that a question may have no board id yet when research runs;
     - (d) another rule that gives each parallel launch its own path.
   - The test for the chosen rule goes in `test_next.py` (for a) or `test_manage_next_calls.py` (for b or c).
   - Other parallel same-id launches (review and acceptance-test on one ticket) use different agents, so their paths differ. They tie on `n`, which no route reads (only the ticket/spec-gate order matters). Research is the only parallel same-id, same-agent launch I found in manage.md.

## Blocking findings (REQUEST CHANGES class)

None besides the spec gap above.

## Acceptance criteria

1. Needs_spec row with a newer ticket report (or a ticket report and no gate report) picks `run` forced and names the row: **pass**. `awaits_gate` (`next.sh:89-92`), `test_respecced_needs_spec_row_forces_run`, `test_needs_spec_row_with_ticket_report_and_no_gate_forces_run`.
2. Regression sequence: **pass**. `test_shared_counter_sequence_routes_pick_and_gaps_together` takes every path from `report` and covers ticket-1, ticket-2 (run), spec-gate-3 (continue), and ticket-4 (run forced). A per-kind counter fails the `spec-gate-3` assertion (implementer mutation table; I confirmed by reading). At the base, the test fails at the `report` call because the subcommand is absent. The ticket requires paths from `report`, so this is the only form of failure the base can show, and the mutation record covers the per-kind assertion.
3. `report` path and no file created: **pass**. The `test_report_numbers_past_every_kind_of_the_id_only` table has rows for per-kind counting, string compare (9/10), prefix id (ENG-1/ENG-10), and no-tail names (rca, drive). It also checks the dir listing is unchanged, and `test_report_creates_no_reports_dir` asserts its precondition. I also ran the script by hand: with ticket-1, spec-gate-2, and review-7 it gives ticket-10, and `pr-12` with `stale-body-3` gives `pr-12-babysitter-4`.
4. `gaps`: **pass**. The table covers a newer ticket, the older of two gates (9/10), another id, and rca/drive names. The sequence test asserts "exactly one" at each step (`assertNotEqual(names_row, gaps is not None)`).
5. The one-argument form, exit codes, and usage errors: **pass**. Three lines, unchanged logic. `test_missing_project_exits_1_and_non_directory_exits_2`. `test_usage_errors_exit_2_with_empty_stdout` checks rc 2, empty stdout, and non-empty stderr. The existing three cases keep their assertions, and only fixture names were renumbered, which Scope allows.
6. `test_manage_next_calls.py`: **pass**, by reading. Each check is scoped to its section, and `test_an_item_moved_to_another_section_is_missing` fails if the scoping is removed. The implementer records a failure for each item when it is deleted, and failures at the base. I verified the headings: `### Files` (l.132), `## Owner questions` (l.361), and `## Batch gate`.
7. Owner answers fold, failure stops, and the Re-spec route pointer: **pass**. manage.md:472-480 and 681-682. The fold rule is stated once, and the Re-spec route points to it.
8. No per-kind "next free n" left: **pass**. A grep of agents/, commands/, pipelines/, and references/ finds only tech-lead's `stale-body-<k>`, which the ticket excludes. The next.sh header, the regate comment, and the Mode next parenthetical all state the shared counter.
9. `bash -n` and `shellcheck -S warning`: **pass**. I ran `commands.lint`: exit 0, shellcheck present, and `-S style` on next.sh is also clean. `commands.acceptance`: **unverified** by me, because review does not run it. The implementer records 336 OK.
10. CHANGELOG: **pass**. The entry matches the whole diff: the `report`/`gaps` subcommands, the pick order rule, the manage.md report path and failed-call rule, the `gaps` fold and failed-call rule, common.md, no renumbering, and the new test. It does not mention the extra-args and slash-id exit 2. That is acceptable for a changelog, since the header documents it.
11. No INVARIANTS regressions: **pass**. See below.

## Invariants touched

- **Merging stays gated**: holds. No gh/PR call is added.
- **Rules agree across agents**: holds, apart from the spec gap above (an internal manage.md conflict) and the notes below. common.md Reports and manage.md Files, research, simplify, and Mode next state the same counter and fallback.
- **Plugin paths stay portable**: holds. Every new call is `${CLAUDE_PLUGIN_ROOT}/scripts/next.sh`. allow.sh:51 `Bash(bash $scripts/next.sh *)` (ENG-073, already in the base) covers all forms.
- **State upgrades are never skipped**: not touched. Names and layout are unchanged, so no migration is needed.

## Specific checks requested

- **Shared-counter rule is identical in pick, report, and gaps**: yes. `numbered` (fullmatch of `re.escape(id)-(.+)-(\d+)\.md`) is used by `report` directly and by `latest`, which feeds `awaits_gate`, which in turn feeds both `gaps` and `regate`. Compared with the base `last()`: it returns -1 instead of 0 when there are no reports, `>` is unchanged, and the kind must now match exactly where the base used the glob `<id>-<kind>-*`. On every legal name the pick gives the same result as before.
- **Added exit 2 on empty/slash ids and extra args**: in scope as usage validation under the existing code 2, and safe for callers. drive-loop.sh:179 and manage.md:739 call only the one-argument form, and allow.sh covers any arguments. The header (next.sh:20-22) documents it. Two of the documented cases are untested (see notes).
- **manage.md edits agree with each other and with common.md**: yes, except the parallel research collision (spec gap).
- **No reader assumes per-kind numbering**: I grepped agents/, commands/, pipelines/, scripts/, bot/, and hooks/. Readers take the highest `n`, glob by kind, or read `-rca.md`, `run-*.md`, `drive-*.md`, or `pr-*-stale-body-*.md`, and none needs contiguous per-kind numbers. bot/ only reads `research=` paths it is given.
- **drive-loop.sh and the one-argument form**: unchanged. The one-argument form still runs discovery.sh and board.py, which the subcommands skip, and its output is unchanged (hand run: three lines, rc 0).

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no UI.

## Non-blocking notes

- `tests/acceptance/test_next.py` `test_usage_errors_exit_2_with_empty_stdout`: the header documents exit 2 for an empty id or agent and for extra arguments (`next.sh <dir> gaps a b`, `next.sh <dir> extra`), but no row covers them. I confirmed both by hand (rc 2). Adding `("gaps", "ENG-1", "x")`, `("report", "", "ticket")`, and `("extra",)` rows would pin them.
- `scripts/next.sh:73` (`numbered`): an id that is a `-` prefix of another id still matches. For example, `ENG-1-2-x-9.md` counts for `ENG-1` as kind `2-x`, which I confirmed by hand. No current id scheme produces such a pair (batch ids start with `batch-`, and PR ids own their `stale-body` files), so this is not a defect today.
- `references/common.md:212` says reports of one id share one counter, but `agents/tech-lead.md:95` numbers `pr-<n>-stale-body-<k>.md` as "the next free number" in its own series, and that name has the `<id>-<kind>-<n>` form. The ticket keeps tech-lead as it is, and no route compares these against other kinds, so there is no behavior impact. The wording overlaps, though.
- The Files verbatim launch line ("If that path exists, use the n one above the highest n of any report of this id") also reaches discovery agents, whose path is `$FACTORY_DIR/discovery/<scanner>-<date>-<n>.md` (pipelines/discovery.md:32), not a `report` path. Files says "Every launch prompt names `$PROJECT_DIR/reports/...`", which was already untrue for discovery at the base. Worth an exception clause later.
- manage.md:469-476: the bullet opens with "on `sonnet`" and the gaps case switches to "on `opus`". This matches the Risk table's ticket row (l.708), but that row puts "a gate's own wording fixes" on sonnet, so a gate report with only wording gaps is arguably sonnet. This is a judgment call.

## Coverage

- Reviewed in full: scripts/next.sh, commands/manage.md (changed sections, plus Owner answers, Re-spec route, Files, Owner questions, Mode next, and Batch gate context), references/common.md, CHANGELOG.md, tests/acceptance/test_next.py, and tests/acceptance/test_manage_next_calls.py.
- Read for callers: scripts/drive-loop.sh, scripts/allow.sh, agents/debugger.md, agents/tech-lead.md, pipelines/discovery.md, and pipelines/debug.md.
- Ran: `commands.lint` (rc 0), `shellcheck -S style scripts/next.sh` (clean), and next.sh by hand in a temp dir (report, gaps, the pick, and the usage errors).
- Not run: `commands.acceptance` (review does not run it), UI inspection (no preview), and the review bot (not configured). There was no LSP (prose and bash).
- REPO.md Review checklist: Every diff, Engine prompts, and Scripts were applied. No destructive step was added in scripts.
