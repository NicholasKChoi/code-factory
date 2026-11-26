# ENG-152: Add run-pass.py, a scripted run pass for the spec, implementer, review, and acceptance gates

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M4
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**` matches `scripts/run-pass.py`; it opens, un-drafts, and merges nothing in this ticket, and the Batch gate of ENG-153 opens PRs only through tech-lead); Rules agree across agents (the driver's gate order, skips, models, Rework sections, and graph transitions must match `commands/manage.md` Graph, Gate order, Rework in place, Re-spec route, Cap, and Risk and model choice); No owner answer is lost (an answered board item makes the prescan hand off, so the driver never runs a pass that skips routing it); Plugin paths stay portable (launch prompts name plugin files only as `${CLAUDE_PLUGIN_ROOT}/...`)
- **Unverified assumptions**: `--model` accepts the `sonnet`, `opus`, and `haiku` aliases headless as it does interactively; the usage-limit text drive-loop's `limit_reset` matches also appears in the `--output-format json` `result` (drive-loop matched it against stream-json; the tests fake it); `gh pr view --json isDraft,state` returns `isDraft` and `state` `OPEN`/`MERGED`/`CLOSED` (the tests fake `gh`); a headless `--agent` session may run the tools its prompt needs (checkout reads, Write to `reports/`) under the drive loop's permission setup; `claude -p --agent code-factory:<agent> --plugin-dir <root> --output-format json` runs a plugin agent headless and prints one JSON object with `result`, `session_id`, `total_cost_usd`, `is_error` (checked by hand 2026-11-22; the tests use a stub); an agent launched that way writes its report to the path in its prompt as it does as a subagent
- **LOC estimate**: 600 (new `scripts/run-pass.py`: header contract ~70, state reads and config with the `models` reader ~75, prescan ~80, launch layer with parallel pool, timeout, and model table ~95, stage 1 ~50, stage 2 ~60, stage 3 ~75, Rework writer with criterion edits ~45, run log, handoff, commit, and headline ~50; tests and CHANGELOG excluded. One unit: the stages share one state machine, launch layer, and handoff, and a split adds only a dependency)
- **Depends on**: ENG-151
- **On merge**: none
- **Source**: MILESTONES.md M4.1, M4.2, M4.3; design/M4.md Summary, Contracts "Driver-written Rework", "run-pass.py CLI", "Log lines", "Handoff file", Behavior rules "Prescan", "Stage groups" 1-3 and 5, "Shared rules", "Headline", Owner decisions (h), (j); PROJECT.md Decisions (stdlib-only plugin scripts, 2026-11-23); plans/M4.md outline C, design questions 2-6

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

New file `scripts/run-pass.py`, stdlib only (PROJECT.md Decisions: plugin scripts are stdlib-only and read REPO.md, PROJECT.md, and `checkpoint.json` with hand readers that reject any form they do not know), importing `verdict` from its own directory. Its module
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
   line>` when refused), renews it with `lock.sh renew <owner>` from a thread while it runs, every
   `max(1, CODE_FACTORY_LOCK_LEASE // 3)` seconds (lease default 60, so 20 seconds) (owner: `CODE_FACTORY_LOCK_OWNER`, else `CLAUDE_CODE_SESSION_ID`, else a generated
   `run-pass-<pid>` that it exports for its `lock.sh` calls), records phases with `lock.sh phase`, and
   releases it on every exit path.
3. **Config read**: `REPO.md` (in `FACTORY_DIR`) `host`, `repo`, `baseBranch`, `pushState`,
   `worktreeRoot`, `models`, `choreBudget` (default 2); `PROJECT.md` `reworkCap`,
   `respecThreshold`, `branchPrefix`, `questionBoard`. Each is a top-level (column 0) `key: value`
   line; text from a ` #` on is a comment and dropped; a scalar value is the rest of the line,
   stripped. `models` takes exactly two forms:
   - inline: a flow map `{}` or `{<agent>: <value>, ...}` where `<value>` is a model name or a flow
     map `{<tier>: <model>, ...}` (tier `low`, `standard`, or `high`); one level of nesting only;
   - block: `models:` with nothing after it but a comment, then the following lines indented by
     two spaces, each `<agent>: <model>` or `<agent>: {<tier>: <model>, ...}`, up to the next
     column-0 line; comment-only lines are skipped.
   Any other form (a deeper nesting, a list, an unknown tier, an indented line of another depth) is
   exit 10 `reason: config models`. An unreadable or malformed field the driver needs is exit 10
   with `reason: config <field>`. Every `gh` call takes `--repo <host>/<repo>` (common.md). Task
   checkouts are `FACTORY_DIR/<worktreeRoot>/<branch>`.
4. **Prescan** (design Behavior rules "Prescan"), run after `checkout.sh clean <PROJECT_DIR>` and
   before any other change. The first condition that holds gives exit 10, `reason: <condition>`,
   with no run log, handoff, or commit:
   - the handoff file (new, `reports/driver-handoff.md` under `PROJECT_DIR`) exists;
   - `QUESTIONS.md` has an item in state `answered`, read through `bot/board.py <QUESTIONS.md> list`
     as `next.sh` does;
   - the factory's BACKLOG.md (a state file in `FACTORY_DIR`) has a `- ` line whose first known tag is not `(milestone)`, or that has
     no known tag (the tag rule `next.sh` uses);
   - after `git -C <code repo> fetch --no-auto-maintenance origin`, `origin/<baseBranch>` differs from
     `checkpoint.json` `lastBaseSha` (code repo from `code-repo.sh <PROJECT_DIR>`);
   - `checkpoint.json` `openPRs` holds a PR that `gh pr view <n> --json isDraft,state` reports as not
     a draft, or not open;
   - a live row (`graph.sh list`) in `blocked`, `bounced`, or `in_progress` (design question 4), or in
     `needs_spec` while `next.sh <PROJECT_DIR> gaps <id>` prints a path (no newer ticket report);
   - a live row whose status is not one the driver knows: `draft`, `needs_spec`, `spec_ready`,
     `ready`, `rework`, `needs_review`, `reviewed`, `tested`, `in_review`, `awaiting_merge`
     (reason `unknown status <id> <status>`);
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
   - Command: `${CLAUDE_BIN:-claude} -p <prompt> --agent code-factory:<agent> --model <model> --output-format
     json` plus the session flags: the JSON array in `CODE_FACTORY_DRIVE_CLAUDE_ARGS` when set, else
     `--plugin-dir <plugin root> --strict-mcp-config --mcp-config '{"mcpServers":{}}'` (design
     question 3). Env: the caller's, with `CODE_FACTORY_DRIVE_PASS=1` and
     `ENABLE_CLAUDEAI_MCP_SERVERS=false`. Cwd: the task checkout when there is one, else `FACTORY_DIR`.
   - Parallel: one stage group's launches run in a pool of at most `--max-parallel`; the group ends
     when all have returned. Worker threads only run the `claude` session; every `next.sh report`
     call, graph write, ticket write, run-log line, and handoff item happens on the main thread,
     which takes each result as it finishes (so no two writes race on one file).
   - Timeout: a session that runs past `CODE_FACTORY_DRIVER_SESSION_TIMEOUT` seconds (default 7200)
     is killed with its whole process group (it runs with `start_new_session=True`) and counts as an
     error result (`error: timeout`). Each launch logs `launch <agent> <id> (<model>)` and, on return, `return
     <agent> <id> <word|unparsed|error>`.
   - Result: the session's `is_error`, `session_id`, `total_cost_usd`; then `verdict.parse(report,
     agent)`. An error result, a missing report, or `Unparsed` reruns the launch once; a second failure
     goes to the handoff as kind `error` (`<why>` `no report`, `unparsed: <reason>`, or `error: <text>`).
6. **Models** (manage.md Risk and model choice, from the row's `risk` column):
   - implementer `low`/`standard` sonnet, `high` opus; a `rework` row whose latest Rework heading is
     not `(…, text)` runs on opus at any risk (a correctness bounce cannot be told apart, so the
     higher tier, per manage.md Risk and model choice's "unsure means the higher tier"); review `low`
     sonnet, else opus, and sonnet for a delta review after a text-only rework; spec-gate and
     acceptance-test their frontmatter model; the ticket agent on sonnet only for a re-spec from a
     spec-gate NEEDS_SPEC whose every gap is `mechanical`, on opus for every other re-spec (any
     unmarked gap, and every re-spec from review NEEDS_SPEC or acceptance-test SPEC_GAP).
   - `REPO.md` `models` overrides per agent or per tier, as manage.md says, after these rules.
   - A Docs ticket (`Type: Docs`) launches `code-factory:docs` in place of the implementer, same model.
7. **Stage 1, spec check** on `draft` rows and `needs_spec` rows that passed the prescan:
   - `low`: `code-repo.sh`, then `ticket-lint.py --graph <TASK-GRAPH.md> --spec <code repo>
     origin/<baseBranch> <ticket>`; exit 0 logs `spec check <id>: lint clean (low)` and passes; any
     other exit goes to the handoff with its output's first line.
   - `standard`, `high`: spec-gate. READY passes. NEEDS_SPEC: any gap tagged `owner` goes to the
     handoff; otherwise set `needs_spec`, launch the ticket agent (re-spec) with the report path, on
     the model of Scope 6; on `WRITTEN` run `ticket-lint.py <ticket>` (lint error to the handoff);
     when the block's `risk:` differs from the row's `risk`, the item goes to the handoff as kind
     `return` (why `risk <row> -> <new>`) and the row stays `needs_spec` with its `risk` column as
     before; else the row stays `needs_spec`
     for the next pass. Any other ticket word goes to the handoff.
   - Pass: a row with a `branch` (a re-spec of started work, manage.md Re-spec route) is set
     `rework`; a row without one is set `spec_ready`, then `ready` when every `dependsOn` row is
     `integrated` (manage.md Graph), else it stays `spec_ready`.
   - Promote: every `spec_ready` row the stage did not just check, whose `dependsOn` rows are all
     `integrated`, is set `ready` (log `set <id> ready`).
8. **Stage 2, implementer** on `ready` and `rework` rows:
   - A row with a `dependsOn` that is not `integrated` goes to the handoff as kind `state` (stacked
     work is the manager's).
   - A `rework` row with a `pr` value (`openPRs` entries hold no branch, so the column is the test)
     goes to the handoff as kind `state` with why `rework on open PR`, no launch (the manager's Sync
     step and Own-commit check own that case).
   - Chore budget: a standalone (`milestone` `none`) Chore or Docs row at `ready` waits, with the log
     line `chore-budget: <id> waits (<n> PRs on the owner)`, while the count of `in_review` and
     `awaiting_merge` rows is at least `choreBudget`. The driver counts every such row (conservative
     against manage.md, which leaves out PRs that qualify for Auto-merge).
   - Branch: the row's `branch`, else `<branchPrefix>-<nnn>-<slug>` from the ticket file name
     (a ticket file ENG-152-run-pass-py-fast-path-core.md gives branch eng-152-run-pass-py-fast-path-core); `checkout.sh
     task <PROJECT_DIR> <branch> origin/<baseBranch>`, a non-zero exit to the handoff.
   - Set `in_progress branch=<branch>`, launch. `needs_review` with a `tip:` that `git -C <checkout>
     cat-file -e <tip>^{commit}` finds: set `needs_review branchTip=<tip>`. Any other word, or a bad
     tip, goes to the handoff with the row left `in_progress`.
9. **Stage 3, review and acceptance-test** on `needs_review` rows, and acceptance-test alone on
   `reviewed` rows (left by an earlier pass; same skips as below). A `needs_review` or `reviewed` row
   with a `dependsOn` that is not `integrated` (stacked work) goes to the handoff as kind `state`, no
   launch.
    - Delta mode: when the ticket's latest Rework section has a `Source:` line (Scope 10), each gate
      in `passed tips:` gets its tip and runs in delta, and the gate named in that heading runs in
      full; after a text-only rework review runs in delta from the line's `bounced tip:` (manage.md
      Rework in place). A Rework section with no `Source:` line (a manager-written one) gives full
      runs.
    - APPROVE with `tip:` equal to `branchTip`: set `reviewed`; then acceptance-test, unless the row is
      `low` risk or the ticket Type is Chore (log `acceptance-test <id>: skipped (<reason>)` and set
      `tested`). Every other manage.md skip is not applied, so acceptance-test runs after a text-only
      rework too. Acceptance `PASS` with a `tip:` that `cat-file -e` finds: set `tested
      branchTip=<tip>`; `SKIPPED` (the agent's own skip) sets `tested`. An APPROVE whose `tip:` differs
      from `branchTip`, or a PASS whose `tip:` is not a commit (`cat-file -e` fails), goes to the handoff as kind `return`
      and the row keeps its status.
    - REQUEST_CHANGES or IMPL_DEFECT: write the Rework section (Scope 10) and lint it; only on a
      clean lint set `rework` and bump `reworkCount` unless it is text-only (`text-only: yes`). On a
      lint error the row keeps its status and `reworkCount`, the section stays, and an `error` line
      goes to the handoff (the manager fixes the section and routes it). A bump that would take `reworkCount`
      above `reworkCap`, or a non-text rework that would make the ticket's non-text, non-rebase
      Rework sections reach `respecThreshold`, goes to the handoff instead, with nothing written.
    - NEEDS_SPEC or SPEC_GAP: set `needs_spec` and re-spec as in Scope 7, on opus (owner gap to the
      handoff).
    - BLOCKER, a tip mismatch, or any other word goes to the handoff.
    - A `tested` row is left for the Batch gate (ENG-153); until it lands, each `tested` row is
      written to the handoff as kind `state` with why `tested, awaiting Batch gate`.
10. **Driver-written Rework** (design Contracts, Owner decision (h)): append to the ticket
    `## Rework N - <YYYY-MM-DD> (<gate>[, text])`, then the line
    `Source: reports/<file>; passed tips: <list>; bounced tip: <sha>`, a blank line,
    `### Required fixes`, and the report's Required-fixes items verbatim. `<list>` is
    `<gate>=<sha>` for each gate that has passed this task, each gate once with the tip of its
    latest pass: start from the previous Source line's list (if any), set or replace the entry of
    each gate that passed since (review's APPROVE tip when stage 3 bounced at acceptance-test), and
    drop the entry of the gate named in this heading (it runs in full). `, `-joined in gate order
    (review, acceptance-test, suite), or `none` when empty. `<sha>` is the tip the bouncing gate examined (its report's
    `tip:`, else the row's `branchTip`). N is the count of the ticket's `## Rework` headings plus one.
    Criterion edits: for each `Fix.criteria` entry (ENG-151) in report order, `(n, text)` replaces
    the text of the n-th `- [ ] ` / `- [x] ` item under `## Acceptance criteria` with `<text> (rework
    N)` as an unticked item (continuation lines of the old item are dropped); `(None, text)` inserts
    `- [ ] <text> (rework N)` before the `No INVARIANTS.md regressions` item, else at the end of the
    list. An `n` beyond the list's length sends the item to the handoff as kind `return` and nothing
    is written. Nothing else in the ticket changes (Scope is never edited). Then `ticket-lint.py
    <ticket>`; a lint error goes to the handoff (the edits stay). A REQUEST_CHANGES or IMPL_DEFECT
    report with no fixes cannot pass the new `verdict.py` (ENG-151); the driver keeps a guard that sends
    one to the handoff, untested.
11. **Usage limit**: a session whose JSON `result` text matches the limit message drive-loop's
   `limit_reset` matches stops new launches; the sessions in flight finish; work not done is written
   to the handoff as kind `state` (why `usage-limit`) for each row a launch was planned for and not
   started; no launch starts after the limit session returns; stdout carries `result: error`,
   `reason: usage-limit`, and `limit: <reset epoch parsed as drive-loop does, else unknown>`; exit 1.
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
    - `<id>`: a task id. A batch-level item (one line per batch return, never one per row) carries
      the row's task id, since the driver takes only one-row batches (decision (i), ENG-153); a
      reader also accepts `<first id>-<last id>` for a later several-row batch.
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
    error; a push is never undone). No commit when nothing changed. Exit 10 with `reason: handoff:
    <n> items` when the handoff file was written, else 0. An
    exception after the first change: log `issue: driver error at <step>: <text>`, write the handoff
    for work in flight, commit, print `result: error`, exit 1. An exception before the first change
    (config, prescan, or launch planning): print `result: error`, `changed: no`, and `reason: driver
    error at <step>: <text>`, write no run log, handoff, or commit, release the lock if taken, exit 1.
    Every uncaught exception ends this way; the driver never exits with a traceback's status.
15. **Headline** (design "Headline"): `<id> <status>[ (<gate>)]` per row the pass moved, `; `-joined,
    in move order, last status only; `drained` when nothing moved.
16. **Tests** `tests/acceptance/test_run_pass.py` (new, on `fixture.py`'s scratch factory; the
    hyphenated module is imported by path with `importlib` for the model-table and reader cases): a fake
    `claude` on `PATH` (also reachable as `CLAUDE_BIN`) that reads the agent and report path from its argv, writes a canned report
    chosen by a per-test table (agent, id) -> report text, records its argv, env, start and end
    times, and the row's graph status at launch, optionally waits on a barrier file or sleeps, and
    prints the JSON result; a fake `gh`. Cases per the criteria.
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
- [ ] (respec 1) A row in a status outside Scope 4's known list (a hand-set `queued`) exits 10 with
  `reason: unknown status ...`; a `superseded` row (not live) does not.
- [ ] A `draft` `standard` row with spec-gate READY and every dependency `integrated` ends `ready`; a
  `low` row is linted and never gets a spec-gate launch; READY with a non-integrated dependency ends
  `spec_ready`. NEEDS_SPEC with only `[mechanical]` gaps launches the ticket agent on sonnet and leaves
  `needs_spec`; one unmarked gap makes it opus; an `[owner]` gap writes a handoff line, launches no
  ticket agent, and exits 10.
- [ ] (respec 1) A `needs_spec` row with a `branch` whose re-specced ticket passes spec-gate ends
  `rework`, not `spec_ready`. A `spec_ready` row (not checked this pass) whose dependency is now
  `integrated` ends `ready`. A ticket agent `WRITTEN` with `risk: high` on a `standard` row writes a
  `return` handoff line and the row stays `needs_spec` with its `risk` column unchanged. A re-spec after review
  NEEDS_SPEC runs the ticket agent on opus.
- [ ] (respec 3) A `ready` row with no `branch` and ticket file `tickets/ENG-7-add-widget.md`
  (`branchPrefix` `eng`) gets checkout `FACTORY_DIR/<worktreeRoot>/eng-7-add-widget` and its row's
  `branch` column reads `eng-7-add-widget`.
- [ ] A `ready` row gets a task checkout, is `in_progress` when its stub launches (the stub records
  the row's status at launch), then ends `needs_review` with `branchTip` equal to the stub's committed tip; a `needs_review` verdict whose tip does not exist goes to the handoff and the
  row stays `in_progress`; `bounced` goes to the handoff. A `high` row's implementer runs on opus, a
  `standard` one on sonnet, a non-text rework on opus, and `REPO.md` `models: {implementer: haiku}`
  wins over each (the stub's recorded `--model`).
- [ ] (respec 1) A `rework` row with a `pr` value writes a `state` handoff line and gets no launch.
  A `reviewed` row gets an acceptance-test launch (no review) and ends `tested`. Review APPROVE with
  a `tip:` other than `branchTip`, and acceptance PASS whose `tip:` is not a commit, each write a `return` handoff
  line and leave the row's status unchanged.
- [ ] Review APPROVE then acceptance PASS ends `tested`; a `low` row and a Chore skip acceptance-test
  with the skip line; REQUEST_CHANGES appends a Rework section whose Required fixes equal the report's
  items byte for byte, whose `Source:` names the report, sets `rework`, and bumps `reworkCount`;
  `text-only: yes` does not bump it and suffixes the heading `, text`; the ticket outside the new
  section is unchanged byte for byte and `ticket-lint.py` passes on it.
- [ ] (respec 1) A REQUEST_CHANGES fix with `criterion: 2: corrected` rewrites Acceptance criteria
  item 2 to `- [ ] corrected (rework N)` and `criterion: new: added` inserts `- [ ] added (rework N)`
  before the `No INVARIANTS.md regressions` item; every other ticket line is unchanged; `criterion:
  99: x` on a ten-item list writes a handoff line and no Rework section.
- [ ] (respec 1) A first review bounce writes `Source: reports/<file>; passed tips: none; bounced
  tip: <review tip>`. After an acceptance-test IMPL_DEFECT the line lists `review=<tip>`, and on the
  next pass the review stub's prompt holds that tip (delta) while acceptance-test runs in full. After
  a text-only review rework the review prompt holds the `bounced tip:` value and acceptance-test
  still runs.
- [ ] (respec 2) Multi-bounce: review bounce 1, then review APPROVE at tip A and acceptance-test
  IMPL_DEFECT (Rework 2 lists `review=A`), then review APPROVE at tip B and acceptance-test
  IMPL_DEFECT again: Rework 3's Source lists `review=B` once and no `acceptance-test=` entry.
- [ ] (respec 2) A fake `ticket-lint.py` failing after a Rework write leaves the Rework section and
  criterion edits in the ticket, leaves the row `needs_review` with `reworkCount` unchanged, and writes
  an `error` handoff line. A `needs_review` row whose dependency is `tested` writes a `state` line
  and gets no review launch. Review BLOCKER leaves the row
  `needs_review`, and implementer `blocked` and `needs_spec` leave it `in_progress`, each with a
  `return` handoff line. After any pass that changed state, `git -C FACTORY_DIR status --porcelain`
  is empty (the commit holds every changed path).
- [ ] (respec 2) A malformed `REPO.md` that makes the config reader raise an unexpected exception
  (a stub forcing it) prints `result: error`, `changed: no`, a `reason: driver error at ...` line,
  exits 1, and leaves no run log, no commit, and a free lock.
- [ ] A rework that would pass `reworkCap`, and one that would reach `respecThreshold` non-text Rework
  sections, write a handoff line and no Rework section, and the row keeps its status.
- [ ] A `ready` row with a dependency that is not `integrated` gets a handoff line and no launch; a
  standalone Chore at `ready` with `choreBudget` `in_review` rows waits with the `chore-budget:` line.
- [ ] A missing report and an unparsed report each rerun the agent once with a new report path; a second
  failure writes a handoff line `h<k> <id> error <agent> <path> - <why>`; the run exits 10. Every
  handoff line any test writes matches `^h\d+ \S+ (return|error|state|ci|auto-merge) \S+ \S+ \S+ \S.*$`
  and keys are unique.
- [ ] With four `draft` `standard` rows and `--max-parallel 2`, no more than two stub spec-gate sessions
  run at once (start and end times), and all four end `ready`. With `--max-parallel 4`, four stubs
  that wait on one barrier and return at once leave all four rows `ready` (no lost graph write).
- [ ] (respec 1) The `models` reader accepts `{}`, `{implementer: haiku}`, `{review: {high:
  sonnet}}`, and the block form (`models:` then `  review: sonnet` and `  implementer: {high:
  sonnet}`), and gives exit 10 `reason: config models` for `{review: {high: {x: y}}}` and for a
  block line indented four spaces.
- [ ] The model table (a function the tests import) gives the Scope 6 model for each agent, risk, and rework kind, and `REPO.md` `models` (`{implementer: haiku}` and `{review: {high: sonnet}}`) wins where it lists the agent and tier.
- [ ] Stdout carries one `agent:` line per stub session with its `session=` and `cost=`, `cost:` is
  their sum, and `headline:` lists each moved row; the run log has the `launch`, `return`, and `set`
  lines and ends with `ended`; the state commit message is `code-factory: driver pass: <headline>`.
- [ ] Without `CODE_FACTORY_DRIVE_PASS`, the driver takes the project's manager lock (a test holding it
  first gets exit 1 and no claude call) and leaves it free at exit, also after an exception; with it set,
  the driver calls no `lock.sh acquire`. With `CODE_FACTORY_LOCK_LEASE=3` and a stub session that
  sleeps 7 seconds, `lock.sh status <PROJECT_DIR>` run from the stub at its end shows the driver's lock.
- [ ] (respec 1) A fake `graph.sh` failure after the first change gives `result: error`, exit 1, a
  run-log line `issue: driver error at <step>: ...`, a handoff line for each row in flight, a state
  commit, and a free lock. With `pushState: true` the state branch is pushed to the bare origin;
  with `false` it is not; a failing push logs `issue:` and the pass still exits 0 (or 10). A stub
  session that sleeps past `CODE_FACTORY_DRIVER_SESSION_TIMEOUT=2` is killed and rerun once.
- [ ] A stub session reporting the usage-limit message stops further launches (no stub start time
  after its end) and prints `result: error`, `reason: usage-limit`, a `limit:` line, exit 1; rows it
  set stay set, and each row planned but not launched has a `state` handoff line.
- [ ] `--dry-run` prints `plan:` lines and launches and writes nothing.
- [ ] Every stub launch has `--agent code-factory:<agent>`, `--output-format json`, the flags from
  `CODE_FACTORY_DRIVE_CLAUDE_ARGS` when set and the fallback flags otherwise, and env
  `CODE_FACTORY_DRIVE_PASS=1`; every prompt holds the Pre-approved line and the absolute report path.
- [ ] `python3 -m py_compile scripts/run-pass.py` and the acceptance suite pass.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-23

- Gaps (spec-gate 1): unknown, `reviewed` and `spec_ready` rows had no stage; a re-spec of started work went to `spec_ready`; the delta tip had no home; re-spec model, risk drift, config fields and `models` forms, a rework on an open PR, `CLAUDE_BIN`, lock renewal, and concurrent writes were unstated; hotspots lacked criteria.
- Changed: Scope 3-11, 14, 16 and Unverified assumptions; Owner decision (h) makes the Rework writer edit criteria in place; (j) is recorded in PROJECT.md Decisions; criteria added or extended.
- No branch work exists yet.

## Re-spec 2 - 2026-11-23

- Gate 2: criteria that ENG-151's cross-field rules make unreachable; an ambiguous `passed tips:` accumulation; untested hotspots (lint after Rework, BLOCKER and implementer handoffs, the commit's coverage); exceptions before the first change; risk drift wording; `openPRs` holds no branch (from ENG-153 gate 2).
- Changed: Scope 4, 8, 9, 10, 14, 16 and Unverified assumptions; criteria adjusted and three added.
- No branch work exists yet.

## Re-spec 3 - 2026-11-23

- Gate 3: the row state after a failed Rework lint was unstated; stacked `needs_review`/`reviewed` rows had no rule; a wrong basis for the opus rework rule; the derived branch name had no criterion.
- Changed: Scope 3 (no `babysit` read), 5 (process-group kill), 6, 9; two criteria extended, one added.
- No branch work exists yet.

## Rework 1 - 2026-11-25 (review)

Gate bounced: review (REQUEST CHANGES, tip 8c13289cf2359fb5bdb7c05d2db327399b5becad). No earlier gate had passed this tip beyond the implementer. Full findings, exact replacement strings, and the line list: `reports/ENG-152-review-6.md`.

### Findings

- `tests/acceptance/test_run_pass.py`: 67 added tests have only 7 recorded breaks (review finding 1).
- `scripts/run-pass.py:1053` and `:635`: the cap checks are untested at their boundary (finding 2).
- `scripts/run-pass.py:815`: no test fails when the dependency check on promoting `spec_ready` is removed (finding 3).
- `tests/acceptance/test_run_pass.py:853-870`: one session and one moved row cannot tell a summed cost or a full headline from the last one (finding 4); `:912` asserts one call against itself (finding 5).
- `scripts/run-pass.py:1182-1186`: `release_lock` does not join the renew thread, so a running renew can re-create the lock after release (finding 6).
- `scripts/run-pass.py:1282-1297`: the review and acceptance-test delta lines narrow those agents' delta rules (finding 7).
- `scripts/run-pass.py:33-35` header, `:263`, `:1042`, `:1251`, the test docstring, and the CHANGELOG entry: wording that disagrees with the code or points into the ticket (findings 8-11, all text).
- Table and helper consolidation in the tests (findings 12-14).

### Required fixes

- [x] Add the boundary tests for finding 2 (reworkCount 2 writes Rework 1 and sets 3; a `rework` row at reworkCount 3 is not refused), the `spec_ready` dependency test (finding 3), and the two-session cost and headline test (finding 4); delete the self-comparing assertion at `:912`.
- [x] `scripts/run-pass.py` `release_lock`: call `self.renew_thread.join()` after `self.renew_stop.set()`, before `lock.sh release`.
- [x] `scripts/run-pass.py` `_review_inputs`, `_acceptance_inputs`: replace the three delta strings with the ones in review finding 7, and update `test_impl_defect_then_delta_review` and `test_text_only_delta` to match.
- [x] Fix the header, docstring, comment, test docstring, and CHANGELOG wording of findings 8-11 with the review's replacement texts.
- [x] Consolidate the tests as findings 12-14 say (`test_pr_reads` table, `rework_loop_row()` helper, a `ModelTableTest` table).
- [x] Rerun the mutation check with one break per test, row, and assertion in a `mutate-ENG-152` scratch (use the rejected alternatives the review names), record each against the break that fails it in the implementer report, and delete any assertion no break fails.

## Rework 2 - 2026-11-25 (review)

Gate bounced: review (REQUEST CHANGES, tip d904e35). Rework 1 fixes all landed. Full findings and exact replacement strings: `reports/ENG-152-review-8.md`.

### Findings

- `tests/acceptance/test_run_pass.py:1032`, `:811-821`: the `ModelTableTest` row `("acceptance-test", "high")` and the unparsed case (ENG-2) of `test_rerun_missing_and_unparsed` have no break of their own (finding 1).
- `scripts/run-pass.py:1302`, `:901`: the implementer rework line contradicts `agents/implementer.md:15-20` after a re-spec of started work (finding 2, text).
- `tests/acceptance/test_run_pass.py:932-975`: four `LockTest` tests repeat the same two setup lines (finding 3).

### Required fixes

- [x] Record a break that fails each of the two unbacked items in finding 1 (an acceptance-test branch at `:273`; no rerun on unparsed at `:775`), or delete the assertion.
- [x] `scripts/run-pass.py:1302` returns `f"Rework: the latest Rework heading is {x['rework']}."` in a list; `:901` reads `"none (a re-spec of started work)"`; update the tests that assert them.
- [x] Move the two repeated setup lines of the four `LockTest` tests into `LockTest.setUp`.
