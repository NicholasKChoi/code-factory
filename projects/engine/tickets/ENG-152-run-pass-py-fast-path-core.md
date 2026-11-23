# ENG-152: Add run-pass.py, a scripted run pass for the spec, implementer, review, and acceptance gates

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M4
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**` matches `scripts/run-pass.py`; it opens, un-drafts, and merges nothing in this ticket, and the Batch gate of ENG-153 opens PRs only through tech-lead); Rules agree across agents (the driver's gate order, skips, models, Rework sections, and graph transitions must match `commands/manage.md` Graph, Gate order, Rework in place, Re-spec route, Cap, and Risk and model choice); No owner answer is lost (an answered board item makes the prescan hand off, so the driver never runs a pass that skips routing it); Plugin paths stay portable (launch prompts name plugin files only as `${CLAUDE_PLUGIN_ROOT}/...`)
- **Unverified assumptions**: `claude -p --agent code-factory:<agent> --plugin-dir <root> --output-format json` runs a plugin agent headless and prints one JSON object with `result`, `session_id`, `total_cost_usd`, `is_error` (checked by hand 2026-11-22; the tests use a stub); an agent launched that way writes its report to the path in its prompt as it does as a subagent
- **LOC estimate**: 500 (new `scripts/run-pass.py`: header contract ~60, state reads and config ~50, prescan ~70, launch layer with parallel pool and model table ~80, stage 1 ~40, stage 2 ~55, stage 3 ~70, Rework writer ~35, run log, handoff, commit, and headline ~50; tests and CHANGELOG excluded. One unit: the stages share one state machine, launch layer, and handoff, and a split adds only a dependency)
- **Depends on**: ENG-151
- **On merge**: none
- **Source**: MILESTONES.md M4.1, M4.2, M4.3; design/M4.md Summary, Contracts "Driver-written Rework", "run-pass.py CLI", "Log lines", "Handoff file", Behavior rules "Prescan", "Stage groups" 1-3 and 5, "Shared rules", "Headline", Owner decisions; plans/M4.md outline C, design questions 2-6

## Context

A `run` pass today is a manager model session that reads about 80k tokens to walk a fixed gate
table; it is 23.6% of drive cost. This ticket adds `scripts/run-pass.py`, which walks the fast path
of that table (spec check, implementer, review, acceptance-test) with no model call of its own:
each agent runs as a headless `claude -p --agent` session, the verdict comes from `verdict.py`
(ENG-151), and graph rows, Rework sections, and the run log are written mechanically. Anything off the
fast path either stops the driver before it changes anything (exit 10) or is written to
`reports/driver-handoff.md` for the next manager session. Nothing calls the driver yet (ENG-154 wires
it into `drive-loop.sh` behind an opt-in), so merging it changes no running loop.

## Scope

New file `scripts/run-pass.py`, stdlib only, importing `verdict` from its own directory. Its module
docstring states the whole contract below (exemplar `scripts/drive-cost.py`). Paths: `PROJECT_DIR` is
the argument; `FACTORY_DIR` is its grandparent; the plugin root is the script's parent's parent.

1. **CLI and output** (design "run-pass.py CLI"): `run-pass.py <PROJECT_DIR> [--max-parallel N]
   [--dry-run]`. `--max-parallel` is a positive integer, default 4.
   - Stdout, in this order: zero or more `agent: <agent> <id> session=<sid> cost=<usd> model=<m>` lines
     (one per agent session, in finish order; `<id>` is the task id or `batch`; `session=None` and
     `cost=-` when the session printed no parsable JSON), then `result: ok|needs-manager|error`,
     `changed: yes|no` (any row status or ticket file changed), `cost: <usd>` (sum of the sessions'
     `total_cost_usd`, 0 when none), `headline: <text>`, and, for needs-manager and error only,
     `reason: <text>`. For a usage-limit stop also `limit: <epoch|unknown>` (Scope 11).
   - Exits: 0 ok; 10 needs-manager; 2 usage (nothing on stdout, a usage line on stderr); 1 error.
   - `--dry-run`: runs the prescan, prints `plan: <stage> <agent> <id> (<model>)` lines for the
     launches the first stage group with work would make, then the stdout block with `result:
     ok` (or the prescan's needs-manager) and `changed: no`; launches nothing and writes nothing
     (no run log, no lock).
2. **Lock**: with `CODE_FACTORY_DRIVE_PASS=1` the driver runs under the caller's lock and takes none.
   Otherwise it runs `lock.sh acquire <PROJECT_DIR> run` (exit 1 with `reason: lock held: <HELD
   line>` when refused), renews it with `lock.sh renew <owner>` every 20 seconds from a thread while it
   runs (owner: `CODE_FACTORY_LOCK_OWNER`, else `CLAUDE_CODE_SESSION_ID`, else a generated
   `run-pass-<pid>` that it exports for its `lock.sh` calls), records phases with `lock.sh phase`, and
   releases it on every exit path.
3. **Config read**: `REPO.md` (in `FACTORY_DIR`) `baseBranch`, `pushState`, `models`, `babysit`,
   `choreBudget` (default 2); `PROJECT.md` `reworkCap`, `respecThreshold`, `branchPrefix`; the
   top-level `key: value` YAML-ish lines these files use (inline `{}` and `{a: b}` maps for `models`,
   comments after `#` stripped). An unreadable or malformed field the driver needs is exit 10 with
   `reason: config <field>`.
4. **Prescan** (design Behavior rules "Prescan"), run after `checkout.sh clean <PROJECT_DIR>` and
   before any other change. The first condition that holds gives exit 10, `reason: <condition>`,
   with no run log, handoff, or commit:
   - the handoff file (new, `reports/driver-handoff.md` under `PROJECT_DIR`) exists;
   - `QUESTIONS.md` has an item in state `answered` (the state `next.sh` reads);
   - the factory's BACKLOG.md (a state file in `FACTORY_DIR`) has a `- ` line whose first known tag is not `(milestone)`, or that has
     no known tag (the tag rule `next.sh` uses);
   - after `git -C <code repo> fetch --no-auto-maintenance origin`, `origin/<baseBranch>` differs from
     `checkpoint.json` `lastBaseSha` (code repo from `code-repo.sh <PROJECT_DIR>`);
   - `checkpoint.json` `openPRs` holds a PR that `gh pr view <n> --json isDraft,state` reports as not
     a draft, or not open;
   - a live row (`graph.sh list`) in `blocked`, `bounced`, or `in_progress` (design question 4), or in
     `needs_spec` while `next.sh <PROJECT_DIR> gaps <id>` prints a path (no newer ticket report);
   - a `rework` row whose `reworkCount` is above `reworkCap`;
   - `checkpoint.json` `milestone` is set;
   - `stale-body.sh open <PROJECT_DIR>` prints a line.
   A failing read (`gh`, `git fetch`, a script's non-zero exit) is exit 10 too, naming it.
5. **Launch layer** (design "Shared rules"):
   - Report path: one `next.sh <PROJECT_DIR> report <id> <agent>` call per launch, taken just before
     it; a rerun takes a new path (design question 6).
   - Prompt: built only from a `LAUNCH_INPUTS` table keyed by agent, holding manage.md Files' fixed
     lines verbatim (absolute `FACTORY_DIR` and `PROJECT_DIR`, ticket path, branch, base, "Pre-approved.
     Do not plan or ask; do the work and report.", and the report-deliverable sentence with the path)
     plus each agent's inputs as its prompt file asks for them: review gets the risk, and in delta
     mode the tip each gate passed; acceptance-test the reviewed tip; the implementer `rework` and the
     latest Rework heading for a `rework` row; the ticket agent the spec-gate report path for a
     re-spec.
   - Command: `claude -p <prompt> --agent code-factory:<agent> --model <model> --output-format
     json` plus the session flags: the JSON array in `CODE_FACTORY_DRIVE_CLAUDE_ARGS` when set, else
     `--plugin-dir <plugin root> --strict-mcp-config --mcp-config '{"mcpServers":{}}'` (design
     question 3). Env: the caller's, with `CODE_FACTORY_DRIVE_PASS=1` and
     `ENABLE_CLAUDEAI_MCP_SERVERS=false`. Cwd: the task checkout when there is one, else `FACTORY_DIR`.
   - Parallel: one stage group's launches run in a pool of at most `--max-parallel`; the group ends
     when all have returned. Each launch logs `launch <agent> <id> (<model>)` and, on return, `return
     <agent> <id> <word|unparsed|error>`.
   - Result: the session's `is_error`, `session_id`, `total_cost_usd`; then `verdict.parse(report,
     agent)`. An error result, a missing report, or `Unparsed` reruns the launch once; a second failure
     goes to the handoff as kind `error` (`<why>` `no report`, `unparsed: <reason>`, or `error: <text>`).
6. **Models** (manage.md Risk and model choice, from the row's `risk` column):
   - implementer `low`/`standard` sonnet, `high` opus; a `rework` row whose latest Rework heading is
     not `(…, text)` runs on opus at any risk (a correctness bounce cannot be told apart, so the
     higher tier); review `low` sonnet, else opus, and sonnet for a delta review after a text-only
     rework; spec-gate and acceptance-test their frontmatter model; the ticket agent as in Scope 7.
   - `REPO.md` `models` overrides per agent or per tier, as manage.md says, after these rules.
   - A Docs ticket (`Type: Docs`) launches `code-factory:docs` in place of the implementer, same model.
7. **Stage 1, spec check** on `draft` rows and `needs_spec` rows that passed the prescan:
   - `low`: `code-repo.sh`, then `ticket-lint.py --graph <TASK-GRAPH.md> --spec <code repo>
     origin/<baseBranch> <ticket>`; exit 0 logs `spec check <id>: lint clean (low)` and passes; any
     other exit goes to the handoff with its output's first line.
   - `standard`, `high`: spec-gate. READY passes. NEEDS_SPEC: any gap tagged `owner` goes to the
     handoff; otherwise set `needs_spec`, launch the ticket agent (re-spec) with the report path, on
     sonnet when every gap is `mechanical`, else opus; on `WRITTEN` run `ticket-lint.py <ticket>`
     (lint error to the handoff); the row stays `needs_spec` for the next pass. Any other ticket word
     goes to the handoff.
   - Pass: set `spec_ready`; then `ready` when every `dependsOn` row is `integrated` (manage.md Graph),
     else it stays `spec_ready`.
8. **Stage 2, implementer** on `ready` and `rework` rows:
   - A row with a `dependsOn` that is not `integrated` goes to the handoff (stacked work is the
     manager's).
   - Chore budget: a standalone (`milestone` `none`) Chore or Docs row at `ready` waits, with the log
     line `chore-budget: <id> waits (<n> PRs on the owner)`, while the count of `in_review` and
     `awaiting_merge` rows is at least `choreBudget` (with `autoMerge.maxMergeRisk` set, the driver
     counts every such row: Auto-merge qualification is the manager's).
   - Branch: the row's `branch`, else `<branchPrefix>-<nnn>-<slug>` from the ticket file name
     (a ticket file ENG-152-run-pass-py-fast-path-core.md gives branch eng-152-run-pass-py-fast-path-core); `checkout.sh
     task <PROJECT_DIR> <branch> origin/<baseBranch>`, a non-zero exit to the handoff.
   - Set `in_progress branch=<branch>`, launch. `needs_review` with a `tip:` that `git -C <checkout>
     cat-file -e <tip>^{commit}` finds: set `needs_review branchTip=<tip>`. Any other word, or a bad
     tip, goes to the handoff with the row left `in_progress`.
9. **Stage 3, review and acceptance-test** on `needs_review` rows:
    - Delta mode: when the ticket's latest Rework section has a `Source:` line, review gets the tips it
      lists, and the gate named in that heading runs in full; text-only reworks review in delta from
      the tip that bounced (manage.md Rework in place step 3).
    - APPROVE with `tip:` equal to `branchTip`: set `reviewed`; then acceptance-test, unless the row is
      `low` risk or the ticket Type is Chore (log `acceptance-test <id>: skipped (<reason>)` and set
      `tested`). Every other manage.md skip is not applied. Acceptance `PASS` with a `tip:`: set
      `tested branchTip=<tip>`; `SKIPPED` (the agent's own skip) sets `tested`.
    - REQUEST_CHANGES or IMPL_DEFECT: write the Rework section (Scope 10), set `rework`, and bump
      `reworkCount` unless it is text-only (`text-only: yes`). A bump that would take `reworkCount`
      above `reworkCap`, or a non-text rework that would make the ticket's non-text, non-rebase
      Rework sections reach `respecThreshold`, goes to the handoff instead, with nothing written.
    - NEEDS_SPEC or SPEC_GAP: set `needs_spec` and re-spec as in Scope 7 (owner gap to the handoff).
    - BLOCKER, a tip mismatch, or any other word goes to the handoff.
    - A `tested` row is left for the Batch gate (ENG-153); until it lands, each `tested` row is
      written to the handoff as kind `state` with why `tested, awaiting Batch gate`.
10. **Driver-written Rework** (design Contracts): append to the ticket
    `## Rework N - <YYYY-MM-DD> (<gate>[, text])`, a `Source: reports/<file>; passed tips: <gate>=<sha>,
    ...` line (each gate that passed this task, with the tip it passed, from the graph's `branchTip` and
    earlier Source lines), a blank line, `### Required fixes`, and the report's Required-fixes items
    verbatim. N is the count of the ticket's `## Rework` headings plus one. Nothing else in the ticket
    changes. Then `ticket-lint.py <ticket>`; a lint error goes to the handoff (the section stays). A
    REQUEST_CHANGES or IMPL_DEFECT report with no fixes goes to the handoff.
11. **Usage limit**: a session whose JSON `result` text matches the limit message drive-loop's
   `limit_reset` matches stops new launches; the sessions in flight finish; work not done is written
   to the handoff; stdout carries `result: error`, `reason: usage-limit`, and `limit: <reset epoch
   parsed as drive-loop does, else unknown>`; exit 1.
12. **Run log** `reports/run-<YYYYMMDD-HHMM>.md`, created at the first change (never on a prescan exit
    or `--dry-run`): first lines `mode: run (driver)`, `questionBoard: <PROJECT.md value>`, and
    `graph.sh list status`; then one `HH:MM <line>` per event: `pick: run (driver)`, `spec check ...`,
    `launch ...`, `return ...`, `set <id> <status>`, `issue: <text>`, `handoff: <line>`, and last
    `ended HH:MM <ok|handoff|error>`.
13. **Handoff file**, the new `reports/driver-handoff.md` (design "Handoff file"), written once at the end
    when any item exists and never appended to (its presence makes the next prescan exit 10). One line
    per item, fields separated by single spaces:
    `h<k> <id> <kind> <agent|-> <report|-> <word|-> <why>`
    - `h<k>`: a key, `k` counting from 1 in write order, unique in the file.
    - `<id>`: a task id, or `<first id>-<last id>` for a batch-level item (one line per batch return,
      never one per row).
    - `<report>`: the report path relative to `PROJECT_DIR`, or `-`. `<word>`: the parsed verdict word,
      or `-`. `<why>`: the rest of the line, non-empty.
    - `<kind>`, and what the manager does with it (ENG-155):
      - `return`: an agent returned and the driver routed nothing (an `owner` gap, BLOCKER, an unknown
        word, a cap or threshold, a bad tip, a non-`needs_review` implementer word). Agent, report, and
        word are set. The manager routes it per the gate table as if that agent had just returned.
      - `error`: a launch failed twice, a lint error, a `checkout.sh` error, or a driver exception.
        Agent and report may be `-`. The manager reruns or investigates per manage.md Rules.
      - `state`: a row left for the manager's usual flow (stacked work, a `tested` row). Its status
        already says what to do; nothing else is needed.
      - `ci`: a PR whose CI wait was not green; agent `babysitter`, word the `ci-wait.sh` exit, why
        `#<n>`. The manager launches the babysitter.
      - `auto-merge`: an opened PR for Auto-merge; why `#<n>`.
    The driver logs each line in the run log as `handoff: <line>`.
14. **End** (design stage 5): write the run log's `ended` line and the handoff file; `git -C
    FACTORY_DIR add` the paths it changed (never `-A`), commit `code-factory: driver pass: <headline>`,
    and push the state branch when `pushState` is true (a push failure is an `issue:` line, not an
    error). No commit when nothing changed. Exit 10 when the handoff file was written, else 0. An
    exception after the first change: log `issue: driver error at <step>: <text>`, write the handoff
    for work in flight, commit, print `result: error`, exit 1.
15. **Headline** (design "Headline"): `<id> <status>[ (<gate>)]` per row the pass moved, `; `-joined,
    in move order, last status only; `drained` when nothing moved.
16. **Tests** `tests/acceptance/test_run_pass.py` (new, on `fixture.py`'s scratch factory): a fake
    `claude` on `PATH` that reads the agent and report path from its argv, writes a canned report
    chosen by a per-test table (agent, id) -> report text, records its argv and env, and prints the
    JSON result; a fake `gh`. Cases per the criteria.
17. **CHANGELOG.md** `## Unreleased`: one entry.

**Out of scope:** the Batch gate (ENG-153); calling the driver from `drive-loop.sh`, `passDriver`, and
`agent:` drive-log lines (ENG-154); the manager reading the handoff (ENG-155); the verdict block in the
agents (ENG-150); merge reconcile, un-drafts, auto-merge, rebases, stacked work, Lean, backlog intake,
board items, simplify, the babysitter (all hand off); confirming risk against `strongModelTriggers` (the
driver uses the graph's `risk`; ticket-lint and spec-gate check it).

## Diagrams

Crosses components (graph, tickets, agents, git, lock) and adds a state machine.

```mermaid
flowchart TD
  S[start] --> L{lock}
  L -->|refused| E1[exit 1]
  L --> C[checkout.sh clean] --> P{prescan}
  P -->|any condition| X[exit 10, nothing changed]
  P --> G1[stage 1: lint or spec-gate; re-spec via ticket agent]
  G1 --> G2[stage 2: implementer on ready, rework]
  G2 --> G3[stage 3: review, then acceptance-test]
  G3 --> END[run log ended, handoff file, state commit]
  G1 & G2 & G3 -->|owner gap, BLOCKER, unknown word, cap| H[handoff line]
  H --> END
  END -->|handoff written| X10[exit 10]
  END -->|else| OK[exit 0]
```

## Acceptance criteria

- [ ] Each prescan condition of Scope 4, alone in an otherwise fast-path state, gives exit 10, `result:
  needs-manager`, a `reason:` naming it, no claude call, and no change to the state dir (`git status`
  clean, no run log). A clean state with no work gives exit 0, `headline: drained`, and no commit.
- [ ] A `draft` `standard` row with spec-gate READY and every dependency `integrated` ends `ready`; a
  `low` row is linted and never gets a spec-gate launch; READY with a non-integrated dependency ends
  `spec_ready`. NEEDS_SPEC with only `[mechanical]` gaps launches the ticket agent on sonnet and leaves
  `needs_spec`; one unmarked gap makes it opus; an `[owner]` gap writes a handoff line, launches no
  ticket agent, and exits 10.
- [ ] A `ready` row gets a task checkout, `in_progress`, then `needs_review` with `branchTip` equal to
  the stub's committed tip; a `needs_review` verdict whose tip does not exist goes to the handoff and the
  row stays `in_progress`; `bounced` goes to the handoff. A `high` row's implementer runs on opus, a
  `standard` one on sonnet, a non-text rework on opus, and `REPO.md` `models: {implementer: haiku}`
  wins over each (the stub's recorded `--model`).
- [ ] Review APPROVE then acceptance PASS ends `tested`; a `low` row and a Chore skip acceptance-test
  with the skip line; REQUEST_CHANGES appends a Rework section whose Required fixes equal the report's
  items byte for byte, whose `Source:` names the report, sets `rework`, and bumps `reworkCount`;
  `text-only: yes` does not bump it and suffixes the heading `, text`; the ticket outside the new
  section is unchanged byte for byte and `ticket-lint.py` passes on it.
- [ ] A rework that would pass `reworkCap`, and one that would reach `respecThreshold` non-text Rework
  sections, write a handoff line and no Rework section, and the row keeps its status.
- [ ] A `ready` row with a dependency that is not `integrated` gets a handoff line and no launch; a
  standalone Chore at `ready` with `choreBudget` `in_review` rows waits with the `chore-budget:` line.
- [ ] A missing report and an unparsed report each rerun the agent once with a new report path; a second
  failure writes a handoff line `h<k> <id> error <agent> <path> - <why>`; the run exits 10. Every
  handoff line any test writes matches `^h\d+ \S+ (return|error|state|ci|auto-merge) \S+ \S+ \S+ \S.*$`
  and keys are unique.
- [ ] With four `draft` `standard` rows and `--max-parallel 2`, no more than two stub spec-gate sessions run at once (the stub
  records start and end times or holds a counter file), and all four end `ready`.
- [ ] The model table (a function the tests import) gives the Scope 6 model for each agent, risk, and rework kind, and `REPO.md` `models` (`{implementer: haiku}` and `{review: {high: sonnet}}`) wins where it lists the agent and tier.
- [ ] Stdout carries one `agent:` line per stub session with its `session=` and `cost=`, `cost:` is
  their sum, and `headline:` lists each moved row; the run log has the `launch`, `return`, and `set`
  lines and ends with `ended`; the state commit message is `code-factory: driver pass: <headline>`.
- [ ] Without `CODE_FACTORY_DRIVE_PASS`, the driver takes the project's manager lock (a test holding it
  first gets exit 1 and no claude call) and leaves it free at exit, also after an exception; with it set,
  the driver calls no `lock.sh acquire`.
- [ ] A stub session reporting the usage-limit message stops further launches and prints `result:
  error`, `reason: usage-limit`, a `limit:` line, exit 1; rows it set stay set.
- [ ] `--dry-run` prints `plan:` lines and launches and writes nothing.
- [ ] Every stub launch has `--agent code-factory:<agent>`, `--output-format json`, the flags from
  `CODE_FACTORY_DRIVE_CLAUDE_ARGS` when set and the fallback flags otherwise, and env
  `CODE_FACTORY_DRIVE_PASS=1`; every prompt holds the Pre-approved line and the absolute report path.
- [ ] `python3 -m py_compile scripts/run-pass.py` and the acceptance suite pass.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none
