# ENG-072: Decide a needs_spec row's route from its latest reports, and keep pending gate gaps in an owner-answer re-spec

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Merging stays gated (Paths: scripts/**, commands/manage.md); Rules agree across agents (Paths: commands/**, references/**); Plugin paths stay portable (Paths: commands/**)
- **Unverified assumptions**: none
- **LOC estimate**: 80 (scripts/next.sh `report` (with its optional count) and `gaps` subcommands and the shared order rule; the commands/manage.md Files, Owner answers, Re-spec route, Mode next, research, and simplify-brief paragraphs; the references/common.md Reports sentences; tests excluded, including the new `tests/acceptance/test_manage_next_calls.py` text-presence test; one unit, under ~400)
- **Depends on**: ENG-073
- **On merge**: none
- **Source**: GitHub issue #113; BACKLOG.md item "needs_spec rows: decide re-spec or spec-gate from the latest reports, and fold pending gate gaps into an owner-answer re-spec" (discovery/standalone-2026-11-16-2.md)

## Context

A `needs_spec` standalone row has two possible next steps: re-spec (the owner or a gate gap still waits) or spec-gate (the row was re-specced and not gated since). `scripts/next.sh` decides it by comparing the highest `<n>` of `reports/<id>-ticket-<n>.md` with the highest `<n>` of `reports/<id>-spec-gate-<n>.md` (the `last` helper and the `regate` list). The manager numbers each report with "the next free `n`" per report kind (`commands/manage.md` Files: the launch-prompt paragraph and the verbatim "If that path exists, use the next free n." line; `references/common.md` Reports), so the two counters are independent: a re-spec that follows an owner answer, or two re-specs between gates, advances only the ticket counter, so after a later gate bounces the row, the ticket counter can still exceed the gate counter and next.sh reports a forced `run` for a row that waits on the owner or on a re-spec. In a drive the forced pick makes the pass spin. The existing tests (`test_respecced_needs_spec_row_forces_run`, `test_needs_spec_row_waiting_on_owner_continues`, `test_report_numbers_compare_as_numbers`) only use aligned numbering, so none catch it.

The second defect is in `commands/manage.md` `## Owner answers`, the "Affects one ticket" bullet: a `needs_spec` ticket waiting on an owner answer was bounced by a spec-gate whose Gaps may name more than the answered question. The route says only to re-spec with "the answer", so the gaps still pending from the gate are dropped, the re-spec is gated again, and the same gaps bounce it (seen on ENG-051, eight gate reports). The Re-spec route in the same file already passes a gate's findings to the ticket agent; Owner answers does not.

The fix is at the cause: report numbers order reports across kinds, the rule that numbers them and the rule that reads the order live in one script with tests, and the owner-answer re-spec carries the latest spec-gate report's Gaps whenever no re-spec has folded them in.

### Recency signal (decided in re-spec 1)

One counter per id, shared by every report kind: a new report of `<id>` takes `n` one above the highest `n` of any `reports/<id>-<kind>-<n>.md`, whatever the kind (1 when there is none). Then "report A is newer than report B" is exactly "A's `n` is higher", for any two kinds.

- Rejected: file mtime (a clone or pull sets every checked-out file's mtime to checkout time, so two reports tie after a state pull, and back-to-back writes in a test can tie); commit order in the state branch (a fresh report is uncommitted until the pass ends, and one commit can hold several reports); an order marker in report content (every agent's report format changes, and the marker is still a counter someone must choose).
- Why this one: report names keep their form (`<id>-<agent>-<n>.md`), so no reader of a report path changes and the state dir layout does not change (no migration); only how `n` is chosen changes, in the one place that already chooses it (the manager's launch prompt, with the agent's "path exists" fallback). Counting every kind rather than only `ticket` and `spec-gate` keeps the rule free of a kind list, so a new report kind needs no update, and it holds for batch and PR ids too. Other kinds' numbers jump (a review report may be `-review-7` after `-ticket-6`); every reader takes the highest `n` or globs by kind, so none depends on per-kind numbers being contiguous.
- The numbering and the order rule move into `scripts/next.sh` as subcommands, so the decision has tests (the high-risk rule: a decision no test can run in prose goes into code the prose calls). The existing `next.sh <PROJECT_DIR>` form and its callers are unchanged. The manager calls `report` before every launch, so in a headless drive pass each call needs an allow rule: ENG-073 (a dependency) adds `next.sh` to `scripts/allow.sh`'s base rules (no flag) with any arguments, which covers the one-argument pick, `report`, and `gaps`. This ticket adds no rule and must not merge before ENG-073.
- Existing state dirs keep their per-kind numbers. The next report for an id takes `n` above all of them, so the order is right from that report on; a legacy row whose numbers are already misordered self-corrects at its next report. No renumbering.

### Callers and contract of `scripts/next.sh`

- `next.sh <PROJECT_DIR>`: unchanged. stdout is three lines, `pick: <mode>`, `why: <reason>`, `forced: yes|no`. The `run` pick for a needs_spec row keeps the `re-specced row(s) awaiting spec-gate: <ids>` `why` text form and `forced: yes`. Callers: `commands/manage.md` Mode `next` step 2 and `scripts/drive-loop.sh` (one argument, treats a non-zero exit as no pick).
- `next.sh <PROJECT_DIR> report <id> <agent> [count]` (new): prints `count` lines (default 1), the absolute paths `<PROJECT_DIR>/reports/<id>-<agent>-<n>.md` for `count` consecutive `n`, the first from the shared counter above. `count` is a positive integer. Reads only; creates no file or directory. Caller: `commands/manage.md`, for every launch prompt's report path (the Files paragraph, the research report path, and the simplify brief's report path). The manager calls it right before the launch it serves: `report` only reads, so two calls before either agent writes return the same `n`. Launches in one parallel set that share an id and an agent (today only the Owner questions research launches, one per decision question) take their paths from one call with `count` equal to the number of launches, and the k-th path goes to the k-th launch; never one call per launch. Parallel launches of one id with different agents (review and acceptance-test) may share an `n`; their names differ and no route compares their order. (respec 4)
- `next.sh <PROJECT_DIR> gaps <id>` (new): prints one line, the absolute path of the id's latest spec-gate report, when it exists and no ticket report of the id is newer; prints nothing otherwise. Caller: `commands/manage.md` Owner answers.
- Which names count: only `<PROJECT_DIR>/reports/<id>-<kind>-<n>.md` with `<n>` all digits right before `.md` and `<kind>` an agent-name form: a lowercase letter, then lowercase letters and `-` (every agent name in `agents/` and tech-lead's `stale-body` fit it). A file with no counter tail, such as `<id>-rca.md` or `drive-<time>.md`, never counts, and neither does a report of another id that shares a prefix: neither a bare prefix (`ENG-1` and `ENG-10-ticket-2.md`) nor a `-` prefix whose next segment starts with a digit or an uppercase letter (`ENG-1` and `ENG-1-2-x-9.md`, `batch-ENG-1` and `batch-ENG-1-ENG-3-simplify-2.md`). On the branch this is the one-line narrowing of the kind group in `numbered`. A longer id whose extra segment starts with a lowercase letter would still collide; no id scheme in the factory produces one (ticket ids are `<prefix>-<number>`, batch ids `batch-<first id>-<last id>`, PR ids `pr-<number>`), so that case is out of scope. (respec 4)
- Exit codes (base behavior verified by running `next.sh` at `origin/main`): a missing `<PROJECT_DIR>` argument exits 1 from the `${1:?...}` expansion, unchanged; a `<PROJECT_DIR>` that is not a directory exits 2, unchanged. New: each of these exits 2 with a stderr message and prints nothing on stdout: an unknown subcommand; `report` or `gaps` missing its `<id>` or `<agent>` argument; an empty id or agent, or one that holds a `/`; an extra argument (to `gaps`, past `report`'s count, or after `<PROJECT_DIR>` that is not a subcommand); a `report` count that is not a positive integer (`0`, a negative number, or not a number). Every valid form exits 0. No new exit code. (respec 4)
- What the manager does when a call fails:
  - `report`: a non-zero exit, empty stdout, or fewer lines than the launches it serves means the manager does not launch those agents. It logs an `issue:` naming the id, the agent, and the exit, and stops those launches. It never picks `n` by hand as a fallback. (respec 4)
  - `gaps`: a non-zero exit means the gap list is unknown. The manager logs an `issue:` and does not run the re-spec (answer included) on that pass. Exit 0 with empty stdout means no unfolded gaps; the re-spec runs with the answer only.
- The pick's `regate` test and `gaps` use one order rule in the script (a row's latest ticket report is newer than its latest spec-gate report, or it has a ticket report and no gate report): for a row with both kinds, exactly one of "awaits spec-gate" and "gate gaps are unfolded" holds.

### High-risk decisions and the test that pins each

| Decision (where a defect does the most damage) | Test that fails when it breaks |
|---|---|
| `report` counts `n` across every kind of the id, numerically, only for that id | `test_next.py` `report` cases: per-kind counting, a string compare (`9` vs `10`), or a bare-prefix glob (`ENG-1` counting `ENG-10-*`) each gives a wrong path |
| The pick sends a needs_spec row to spec-gate only when its latest ticket report is newer | `test_next.py` sequence case: two re-specs then a gate, with paths from `report`, must pick `continue`; a re-spec after that must pick `run` forced |
| `report <id> <agent> <count>` gives each launch of a parallel same-id, same-agent set its own path, and rejects a bad count | `test_next.py` `report` count cases: count 3 must print three distinct paths with consecutive `n`, the first equal to the one-path form's; count `0`, a negative count, and a non-number each exit 2 with empty stdout (respec 4) |
| `report` and `gaps` ignore a longer id's reports | `test_next.py` name-rule rows: `ENG-1-2-x-9.md` must not move `ENG-1`'s `n` or `gaps` output (respec 4) |
| `gaps` names the latest gate report only while no ticket report is newer | `test_next.py` `gaps` cases: a newer ticket report must print nothing; an older gate report must never be printed |
| The pick and `gaps` agree | `test_next.py` sequence case asserts both outputs at each step |
| The manager prose calls the tested subcommands where it must and stops on a failed call: Owner answers runs `gaps` and passes the Gaps it names; the Files paragraph, the research path (with the count form for its parallel set), and the simplify brief take their path from `report`; the fallback line states the shared counter, a failed `report` means no launch, a failed `gaps` means no re-spec | `tests/acceptance/test_manage_next_calls.py` (new, beside `test_allow_coverage.py`): a text-presence test on `commands/manage.md` that fails when any of these is missing from its section |

## Scope

- `scripts/next.sh`:
  - Base to extend: branch `eng-072-needs-spec-routing-latest-reports` (tip 6f718ae) already implements the `report` and `gaps` subcommands, the shared order rule, the manage.md and common.md prose, and both test files, and review 1 passed every criterion it was checked against. This re-spec adds work on top of that branch; it does not restart it. (respec 4)
  - Add the `report` and `gaps` subcommands with the arguments, output, name rule, and exit codes in Context, including `report`'s optional `count` (consecutive paths, one per line; a count that is not a positive integer exits 2) and the narrowed kind form in the name rule. (respec 4) The order rule (which of the id's reports is newest across kinds, by numeric `n`) is written once and used by `report`, `gaps`, and the pick's `regate` list. A report of another id that shares a prefix (`ENG-1` vs `ENG-10`) never counts.
  - The one-argument pick keeps its output and logic; its `regate` test reads the shared order rule (with shared numbering, "latest ticket `n` above latest spec-gate `n`" is the newer-report test, so the pick's result is unchanged on existing names).
  - Update the header (usage and output lines) for the two new forms, and the comment above the `regate` check, which describes per-kind counters. The header's exit line ("Exit 0, or 2 on a usage or read error") is untrue for a missing `<PROJECT_DIR>` argument, which exits 1; it must state the exit codes in Context. The usage lines and the `report` description name the optional `count`, and the exit line names a bad count among the exit-2 cases. (respec 4)
- `commands/manage.md`:
  - Files, the paragraph that names report paths ("with the next free `n` (check with `test -e`; never overwrite)"): every launch prompt's `$PROJECT_DIR/reports/<id>-<agent>-<n>.md` comes from `next.sh "$PROJECT_DIR" report <id> <agent>`, called with `${CLAUDE_PLUGIN_ROOT}` right before the launch, and a failed call stops the launch (Context, What the manager does when a call fails). The paragraph's "right before each launch, not ahead for several" rule gains the exception in Context: a parallel set of one id and one agent takes one call with the count form and hands the k-th path to the k-th launch. (respec 4) The verbatim launch-prompt line "If that path exists, use the next free n." becomes untrue as worded (per-kind); its fallback must state the shared rule. Other text in that paragraph stays.
  - The research launch (the `questionResearch` paragraph, report path `<ticket id or milestone id>-research-<n>.md`) and the simplify brief (report path `batch-<first id>-<last id>-simplify-<n>.md`) build report paths outside the Files paragraph: each takes its path from `next.sh ... report` with the id and agent it names today (`research`, `simplify`). The research paragraph launches one agent per decision question in parallel, all with one id and agent, so it calls `report <ticket id or milestone id> research <number of decision questions>` once and gives the k-th printed path to the k-th research launch; a failed call stops every launch of that set. (respec 4)
  - `## Owner answers`, "Affects one ticket": when the ticket is `needs_spec`, run `next.sh "$PROJECT_DIR" gaps <id>`; when it prints a path, the re-spec launch passes that report's Gaps together with the answer, so one re-spec closes both. Gaps marked `owner` that the answer does not cover stay open questions. A non-zero exit stops the re-spec with an `issue:` (Context). This is the one statement of the fold rule.
  - `### Re-spec route`: where it launches the ticket agent with the findings, point to Owner answers for a re-spec that follows an owner answer, instead of restating the rule.
  - Mode `next` step 2, the parenthetical "a `needs_spec` row with a `reports/<id>-ticket-<n>.md` newer than its last `<id>-spec-gate-<n>.md` ...": still true in words, but it must say "newer" means a higher `n` under the shared counter, or point to the script.
- `references/common.md` Reports: "`n` the next free number" and "take the next free n" become untrue (per-kind). State that `n` is the one the manager gives, and that the fallback when the path exists is one above the highest `n` of any report of that id.
- `tests/acceptance/test_next.py`: cases for every row of the High-risk table, next to the three existing needs_spec cases, building report files with the existing `reports` helper. `report` count cases: count 3 prints three distinct paths, one per line, with consecutive `n` starting at the one-path form's `n`, and creates no file; counts `0`, a negative number, and a non-number each exit 2 with stderr and empty stdout. A name-rule row where `<id>-2-x-9.md` (a longer id that has `<id>` as a `-` prefix) sits in `reports/` and does not change `report`'s `n` or `gaps`' output. (respec 4) Order in every needs_spec case, old and new, is set by the `n` in each file name, never by write timing or mtime; the helper writes names only. The three existing cases keep their assertions; their fixture names may be renumbered to the shared counter. Exit-2 cases, each asserting stderr and empty stdout: an unknown subcommand; `report` and `gaps` each missing an argument; an empty id and an empty agent; an extra argument to `gaps`, past `report`'s count, and after `<PROJECT_DIR>` in the one-argument form (review 1 found the empty-argument and extra-argument cases documented in the header but untested). (respec 4) Name-rule cases: an `<id>-rca.md` and a `drive-<time>.md` in `reports/` do not change `report`'s `n` or `gaps`' output. (respec 2)
- `tests/acceptance/test_manage_next_calls.py` (new, same style as `test_allow_coverage.py`: reads `commands/manage.md` from `PLUGIN_ROOT`): a text-presence test that fails when `commands/manage.md` loses any of these, each checked inside its own section so text elsewhere does not satisfy it: the `next.sh "$PROJECT_DIR" gaps` call in `## Owner answers`; the `next.sh "$PROJECT_DIR" report` call in the Files paragraph (`### Files`), at the research report path in its count form, with the rule that the k-th path goes to the k-th research launch (`## Owner questions`; respec 4), and in the simplify brief (`## Batch gate`); the shared-counter fallback in the launch-prompt line; the rule that a failed `report` means that agent is not launched; the rule that a failed `gaps` means no re-spec on that pass. The implementer picks the anchor text each check matches from the prose it writes. (respec 3)
- `CHANGELOG.md` `## Unreleased`: one entry.
- Other places with the same defect: the base grep of `scripts/`, `commands/`, `pipelines/`, `agents/`, `references/` for report counters (`last(`, `-ticket-`, `-spec-gate-`, "next free") finds only `scripts/next.sh`, `commands/manage.md` (Files, Mode next), and `references/common.md` Reports, all in Scope. `agents/tech-lead.md` "`<k>` the next free number" numbers `pr-<n>-stale-body-<k>.md`, a separate series no route reads; it stays.

**Out of scope:** renumbering existing reports or a migration (names and layout are unchanged); adding an `allow.sh` rule (ENG-073, a dependency, adds the `next.sh` any-arguments base rule); changing the missing-`<PROJECT_DIR>` exit (stays 1); the other picks in `next.sh` and the `forced` semantics; `scripts/drive-loop.sh` (calls the one-argument form only); design, plan, and retro files, which are not `<id>-<agent>-<n>` reports; tech-lead's stale-body `<k>`; an id whose `-` extension starts with a lowercase letter (no id scheme makes one; Context, Which names count); running research launches one at a time or giving research a per-question kind (the count form replaces both).

## Diagrams

Crosses components (manager prompt, script, reports dir):

```mermaid
flowchart LR
    M[commands/manage.md manager] -- "report id agent" --> N[scripts/next.sh]
    N -- "next report path (shared n)" --> M
    M -- "launch prompt with report path" --> A[ticket / spec-gate / other agent]
    A -- "writes reports/id-agent-n.md" --> R[(PROJECT_DIR/reports)]
    R -- "report names, n per id" --> N
    M -- "gaps id (owner answer, needs_spec)" --> N
    N -- "latest spec-gate path or nothing" --> M
    M -- "pick (Mode next)" --> N
    N -- "pick / why / forced" --> M
```

Changes a state-machine pick rule. States of a standalone `needs_spec` row as `next.sh` sees them ("newer" is a higher `n` under the shared counter):

```mermaid
stateDiagram-v2
    [*] --> needs_spec: gate bounce / owner-changed design
    needs_spec --> awaiting_owner: latest spec-gate report newer than latest ticket report (pick continue; gaps prints the gate report)
    awaiting_owner --> re_specced: owner answer re-spec (answer plus the gate report's Gaps) writes a ticket report
    needs_spec --> re_specced: re-spec writes a ticket report
    re_specced --> gate_run: latest ticket report newer than latest spec-gate report (pick run, forced yes; gaps prints nothing)
    gate_run --> awaiting_owner: spec-gate bounces again (new spec-gate report, higher n)
    gate_run --> [*]: spec-gate READY
```

## Acceptance criteria

- [ ] A `needs_spec` row whose latest ticket report has a higher `n` than its latest spec-gate report (or that has a ticket report and no gate report) picks `run` with `forced: yes` and names the row in `why`. (respec 1)
- [ ] Regression, fails at the base: a row re-specced twice between gates, with every report path taken from `next.sh <dir> report`, then gated: the gate's path has an `n` above both ticket reports and the pick is `continue`; one more re-spec at the path `report` prints makes the pick `run` forced. A test fails if `report` counts per kind. (respec 1)
- [ ] `next.sh <dir> report <id> <agent>` prints one line, the absolute path with `n` one above the highest `n` of any of the id's reports of any kind (1 when none), and creates no file. Tests fail if `n` is counted per kind, compared as strings (`-ticket-9` and `-spec-gate-10`), counted from another id sharing a bare prefix (`ENG-1` and `ENG-10`) or a `-` prefix (`ENG-1` and `ENG-1-2-x-9.md`), or taken from a name with no `-<n>.md` tail (`<id>-rca.md`). (respec 4)
- [ ] `next.sh <dir> report <id> <agent> 3` prints three lines: distinct absolute paths of that id and agent with consecutive `n`, the first equal to the path the one-path form prints, and creates no file; a test fails if the count is ignored, if the paths repeat an `n`, or if they skip one. A count of `0`, a negative count, and a non-number (`abc`) each exit 2 with a stderr message and empty stdout; a test covers each. (respec 4)
- [ ] `next.sh <dir> gaps <id>` prints the path of the id's latest spec-gate report when no ticket report of the id is newer, and prints nothing when one is newer or no gate report exists; exit 0 in each case. A test fails if it prints an older gate report, or prints a path while a newer ticket report exists. At each step of the regression sequence, exactly one of "pick names the row" and "`gaps` prints a path" holds. (respec 1)
- [ ] The one-argument form keeps its three stdout lines and its exit codes (missing `<PROJECT_DIR>` argument exits 1, a non-directory exits 2). An unknown subcommand, `report` or `gaps` missing an argument, an empty id or agent, and an extra argument (to `gaps`, past `report`'s count, or to the one-argument form) each exit 2 with a stderr message and empty stdout; a test covers each. The three existing needs_spec cases keep their assertions, and every needs_spec case sets order only by the `n` in file names. (respec 4)
- [ ] `tests/acceptance/test_manage_next_calls.py` passes on the changed `commands/manage.md` and fails when any one of its required items is removed: the `gaps` call in Owner answers; the `report` call in the Files paragraph, in the simplify brief, or at the research report path in its count form together with the rule that the k-th path goes to the k-th research launch; the shared-counter fallback in the launch-prompt line; the failed-`report` no-launch rule; the failed-`gaps` no-re-spec rule. Each check is scoped to its section, so the item present elsewhere in the file does not pass it; in particular the Owner questions check fails when the research launch calls `report` without the count. The implementer deletes each item in turn, runs the test, and records in the report that it failed each time. It fails at the base, where none of the calls exists. (respec 4)
- [ ] `commands/manage.md` Owner answers, for a `needs_spec` ticket, passes the Gaps of the report `gaps` prints together with the answer in one re-spec, keeps `owner` gaps the answer does not cover as open questions, and on a non-zero `gaps` exit logs an `issue:` and runs no re-spec; a failed or empty `report` logs an `issue:` naming the id, agent, and exit and launches nothing, with no hand-picked `n`. The Files paragraph states that one parallel set of one id and one agent takes its paths from one count-form call, and the Owner questions research launch passes each decision question's research agent its own path from that call, so no two research agents of one set get the same path. The Re-spec route points to Owner answers rather than restating the fold rule. (respec 4)
- [ ] No text in `commands/`, `pipelines/`, `agents/`, or `references/` still says a `<id>-<agent>-<n>` report takes the next free `n` per kind, and the `scripts/next.sh` header, the comment above the needs_spec re-gate check, and the Mode `next` parenthetical match the shared-counter rule. (respec 3)
- [ ] `bash -n` and `shellcheck -S warning` pass on `scripts/next.sh`; `python3 -m unittest discover -s tests/acceptance` passes.
- [ ] `CHANGELOG.md` `## Unreleased` names the change. (respec 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: the recency signal was left to the implementer with two options (mtime, commit order) that both fail after a state pull or on uncommitted reports; "unfolded gaps" had no test; criterion 1 contradicted its own regression case; the numbering and fold decisions sat in prose no test runs, on a high-risk ticket.
- Changed: one counter per id across report kinds, chosen and read by new `next.sh` `report` and `gaps` subcommands with tests; Owner answers runs `gaps` and passes the Gaps, Re-spec route points to it; common.md Reports and the manage.md launch line follow the shared rule; criterion 1 split; a table maps each high-risk decision to its test; Unverified assumptions now none.
- Branch work: none exists (ticket never built).

## Re-spec 2 - 2026-11-16

- Underspecified: exit codes contradicted the base (a missing `<PROJECT_DIR>` exits 1, not 2); the dependency on ENG-073's allow rule sat only in Out of scope; no caller behavior for a failed `report` or `gaps`; the research and simplify-brief report paths were outside Scope; the name rule for counter-less reports was implicit.
- Changed: `Depends on: ENG-073` (base rule group, any arguments); Context states exit codes as run at `origin/main` and the manager's stop-and-log rule for `report` and `gaps` failures; Scope adds the research and simplify-brief paths, the header exit line, the call-right-before-launch rule, and name-rule tests; criteria 3, 5, 6 tagged `(respec 2)`.
- Branch work: none exists (ticket never built).

## Re-spec 3 - 2026-11-16

- Underspecified: the Owner-answers fold and the failed-call stops were prose met only by a reviewer comparing quoted prose, which spec-gate item 16 counts as a gap on a high-risk ticket; nothing failed if the manager prose stopped calling `gaps` or `report`.
- Changed: new `tests/acceptance/test_manage_next_calls.py` text-presence test on `commands/manage.md` (section-scoped checks for each `gaps`/`report` call, the shared-counter fallback, and both failure rules), in Scope, the Context table's last row, and the LOC note; criterion 6 replaced by that test plus a required-content criterion; criterion 7 no longer names the `regate` identifier.
- Branch work: none exists (ticket never built).

## Re-spec 4 - 2026-11-16

- Underspecified: `report` only reads and the manager may not pick `n` by hand, yet Owner questions launches one research agent per decision question in parallel, all with one id and agent, so every one got the same report path (review 1); the usage-error cases for empty and extra arguments and the `-` prefix id collision were left untested or unstated.
- Changed: `report <id> <agent> [count]` prints `count` consecutive paths (bad count exits 2) and the research launch takes the k-th path from one count-form call; Context contract, the test table, Scope (next.sh, Files and research paragraphs, both test files), and criteria 3, 4 (new), 6, 7, 8 tagged `(respec 4)`; the kind in a counted name is now an agent-name form, so `ENG-1` ignores `ENG-1-2-x-9.md`.
- Branch work: `eng-072-needs-spec-routing-latest-reports` (tip 6f718ae) stands and is the base to extend: the subcommands, order rule, prose, and tests review 1 passed all stay; add the count form, the narrowed kind group in `numbered`, the new test rows, and the research-paragraph and Files wording.

## Rework 1 - 2026-11-16 (review)

Findings (reports/ENG-072-review-1.md): parallel research launches for one id and agent get the same report path; Re-spec 4 adds the count form `report <id> <agent> [count]`. Branch tip 6f718ae passed review otherwise.

Required fixes:
- [x] Rebase branch eng-072-needs-spec-routing-latest-reports onto origin/main first (it forked at f5133df; main is ahead).
- [x] Implement the count form in scripts/next.sh (contract in Scope: default 1, `count` consecutive paths one per line, digits-only positive integer; 0/negative/non-number exit 2 with stderr and empty stdout; usage-error rows for empty id/agent/extra args in the header table).
- [x] Narrow the kind group in `numbered` from `(.+)` to `[a-z][a-z-]*` per Re-spec 4.
- [x] manage.md Files and Owner questions research paragraph per Scope (one call with the number of launches actually made; k-th path to k-th parallel launch); extend test_manage_next_calls.py and test_next.py per the criteria; mutation-check each new decision.
- [x] Reread the whole CHANGELOG Unreleased entry against the whole branch diff.

## Rework 2 - 2026-11-16 (review)

Findings (reports/ENG-072-review-2.md): tests/acceptance/test_next.py:177 the gaps-table row "longer id with the id as a - prefix" can never fail, because `gaps` reads only kinds spec-gate/ticket and `ENG-1-2-x-9.md` parses as another kind.

Required fixes:
- [x] In that row replace `"ENG-1-2-x-9.md"` with `"ENG-1-2-spec-gate-9.md"`, keep `want` as `ENG-1-spec-gate-2.md`; leave the report-table row at :139 as it is.
- [x] Mutation-check the changed row (loosen the id match at next.sh:80 to `%s(?:-[^-]+)*?-([a-z][a-z-]*)-(\d+)\.md`; the row must fail) and record the result in the report; undo the mutation.
