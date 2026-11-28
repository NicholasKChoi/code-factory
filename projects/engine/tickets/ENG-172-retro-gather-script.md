# ENG-172: Move the retro gather into a parallel script that pins the window end

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: `gh api --paginate` output of `pr-comments.sh` is the same when several `gh` processes run at once (no shared cache or rate-limit failure the tests' fake `gh` hides); `git -C <state dir> log <sha>..<pin>` and `git show <pin>:<path>` run by several concurrent processes read one consistent history while another process commits to the state branch; the `gh` call that lists PRs merged since a date returns every such PR, past its default page size or result limit (the fake `gh` answers with a fixed list); `gh pr list --state merged --search 'merged:>=<date>' --json number --jq '.[].number'` prints one PR number per line and selects PRs merged on or after that date (the fake `gh` prints the test's list for any `pr list` call and ignores its flags); a subagent's Bash call can create and write a directory under the launching manager session's scratchpad directory, which the manager's own later Bash call reads (the retro agent writes the bundle, pipeline step 4 reads it)
- **LOC estimate**: 280 (`scripts/retro-gather.sh` `gather` ~230 and `record` ~50 business-logic lines; `agents/retro.md`, `pipelines/retro.md`, `scripts/allow.sh`, `docs/guide.md`, `CHANGELOG.md` prose and one rule line; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Parallelize the retro gather" (owner via session, 2026-11-28)

## Context

The retro window loses state-branch commits: `pipelines/retro.md` step 4 sets `retro.lastRun` to today and `retro.sha` to the state branch's `HEAD` read at step 4, after the mine, discuss, and apply stages, while `agents/retro.md` Gather steps 1 and 4 read `<sha>..HEAD` each at the moment that step runs and steps 3 and 5 read `reports/`, `retros/`, `TASK-GRAPH.md`, and `LESSONS.md` from the working tree. A commit that lands after the agent's reads and before step 4 (drive passes in other sessions keep committing during the interactive discuss stage) falls in no window, and the next retro silently never sees its Rework sections, run-log `issue:` lines, or RCAs. No test caught it because the whole window rule lives in two prompt files, with no script a test can run; the fix pins the window end once in a script that also runs the six collectors concurrently, and records that pin, while the retro agent keeps Analyze, Root-cause, and Propose as one agent so cross-source correlation is kept.

Docs: `docs/guide.md` Files behind the boxes (the `RETRO` row names the scripts the pipeline calls; no doc describes how the window is chosen or recorded)

## Scope

- New `scripts/retro-gather.sh`, two subcommands in the `scripts/discovery.sh` exemplar's shape (usage header naming each subcommand, `set -euo pipefail`, python heredoc for JSON). Its header states, per subcommand, the arguments, the bundle files, every stdout line form, every exit code and its meaning, and what the caller does on each. The header also says that the cost source (`drive-cost.py`) reads the working-tree drive logs and is date-based, so the "every state-branch read at the pin" rule does not cover it. (respec 2)
- `retro-gather.sh gather <FACTORY_DIR> <PROJECT_DIR> <bundle dir> [--since-sha <sha>] [--since-date <YYYY-MM-DD>]`:
  - **Window start.** Without flags, read from `<PROJECT_DIR>/checkpoint.json` (the file as it stands): the `retro` object's `lastRun` (a `YYYY-MM-DD` date, the field `commands/manage.md` `next` compares as a date) is the since-date, and its `sha` (a state-branch SHA, full or abbreviated) is the since-sha. These two keys are the form existing checkpoints already hold (written by step 4 at earlier retros), so no state format changes. A missing `retro` key or an empty `retro` object means the whole history and no since-date. Any other form (`lastRun` without `sha` or the reverse, `lastRun` not a `YYYY-MM-DD` string, a non-string `sha`, unreadable JSON) is rejected: exit 1, with stderr naming the field, before any collector starts. `--since-sha` and `--since-date` override the checkpoint values (the manager's explicit window), each on its own.
  - **Pin.** Before any collector starts, resolve the state dir's `HEAD` to a full SHA; that is the window end. A since-sha that does not resolve, or is not an ancestor of the pin (`git merge-base --is-ancestor`), exits 1 with the reason before any collector starts, since every range it would start would be wrong. A since-sha equal to the pin is an empty window, not an error.
  - **Reads at the pin.** Every state-branch read a collector makes is taken at the pin SHA (`git log <since>..<pin>`, `git show <pin>:<path>`, `git ls-tree <pin>`), never from the working tree and never from a `HEAD` resolved again; a commit that lands during the run, and any uncommitted edit, is in the next window only. No since-sha means the git ranges cover the history up to the pin.
  - **Collectors, run concurrently**, each writing its own file in the bundle dir (file names and formats are the implementer's design; the header lists them):
    - ticket `## Rework` and `## Re-spec` sections added in the window across `projects/*/tickets`, each labelled with its project slug (from `git log -p <since>..<pin> -- 'projects/*/tickets'`);
    - gate reports: for each ticket with a section in the window, that ticket's `projects/<slug>/reports/<id>-*.md` files as they read at the pin (base `agents/retro.md` Gather step 3 read these from the working tree on demand);
    - PR comments: `scripts/pr-comments.sh <host>/<repo>` (host and repo read from `<FACTORY_DIR>/REPO.md`) for the union of the PR numbers recorded in every project's `TASK-GRAPH.md` at the pin and the PRs `gh` reports merged on or after the since-date (every merged PR when there is no since-date), each number fetched once. This keeps the base source "PRs recorded in any project's TASK-GRAPH.md or merged in the window"; the merged-PR list is a GitHub query, not a state-branch read, so the pin does not bound it;
    - escape and friction evidence added in the window: RCAs (`reports/*-rca.md`), Bug tickets (Type Bug), and the `issue:` lines of `reports/run-*.md`, every project;
    - graph history (`git log <since>..<pin> --format='%h %s'`);
    - prior retros (every project's `retros/` and `reports/retro-*.md`) and every `$FACTORY_DIR/LESSONS.md` entry carrying a `Retire when:` line (the agent judges whether it now holds on the base branch);
    - cost: `scripts/drive-cost.py <PROJECT_DIR>` for this project only, with `--since <since-date>` when there is one and no `--since` otherwise. Every plugin script the collectors run is found beside the new `retro-gather.sh` (its own directory), which is what lets a test substitute one.
  - **Failure isolation.** One collector failing (a non-zero exit, `gh` unavailable) does not stop or hide the others: its bundle file carries the exit code and stderr, and a manifest file, written last, names every source with `ok` or `failed`. The cost source's failure keeps today's handling (cost rows show `-`, the report names the exit and stderr line), now read from the manifest.
  - **Effective window.** The manifest and stdout also carry the effective since-date and since-sha (after the checkpoint and the `--since-sha`/`--since-date` overrides are applied), each `none` when absent. The retro agent takes the window start only from there, never from `checkpoint.json` itself. (respec 2)
  - **Stdout and exits.** On success stdout carries a line with the pin SHA, a line each for the effective since-date and since-sha, and one line per source with its manifest status (line forms in the header); exit 0 whenever the pin was taken and the manifest written, failed sources included. Non-zero, with the reason on stderr and no manifest written: a window-start error (exit 1, above); a usage error (unknown flag, missing argument, a bundle dir that exists and is not empty or cannot be created); a pin that cannot be taken (the state dir is not a git repo or has no `HEAD`); an interrupt. Distinct codes per class, stated in the header.
  - **Processes.** Waits for every collector before it returns. On `INT` or `TERM` it stops its collectors and exits non-zero without a manifest. No process it started survives it on any path.
- `retro-gather.sh record <PROJECT_DIR> <bundle dir>`: reads the pin from a bundle whose manifest exists, and sets `<PROJECT_DIR>/checkpoint.json` `retro.lastRun` to today's local date and `retro.sha` to that pin, keeping every other key of the file. It prints one line naming the date and SHA written. A bundle with no manifest, or a checkpoint it cannot read as a JSON object, exits non-zero with the reason and leaves `checkpoint.json` unchanged. It does not commit; the pipeline does.
- `agents/retro.md`:
  - Window: the window start (effective since-date and since-sha) and end come from the script's manifest or stdout (its header states the checkpoint form), including for the previous-window `drive-cost.py --since ... --until ...` call and the retro heading's window; the agent passes `--since-sha`/`--since-date` only for an explicit window the manager gave. Drop the inline statement of the `retro.lastRun` shape ("a date and a state-branch SHA"), which the script now owns.
  - Gather: replace steps 1 to 6 with one `gather` call into the bundle dir the launch names (a bare `bash "${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.sh" gather ...` in its own Bash call, no prefix, so the allow rule matches), then reading the bundle, manifest first. On a non-zero exit the agent writes no retro and reports the stderr reason. Every rule about what to record per source stays (source gate, finding, fix; bot versus human; escapes from RCAs and Bug tickets; `issue:` lines as friction findings; repeat versus new pattern; the cost Previous-column rule and its `-` cases). The previous-window `drive-cost.py --since ... --until ...` call stays in the agent, written with no prefix. Any other state file the agent reads for the window is read at the pin (`git -C "$FACTORY_DIR" show <pin>:<path>`), not from the working tree.
  - Analyze, Root-cause, Propose, and Write stay in this one agent. The report-back and the retro file's heading state the pin SHA as the window end.
- `pipelines/retro.md`:
  - Step 1: create a new, empty bundle dir (a subdirectory of the manager session's scratchpad directory, named for the retro and its date) and pass its path in the launch with the window.
  - Step 4: replace "Set `retro.lastRun` to today and the state-branch SHA" with a `record` call on that bundle dir (one bare call, as above), then commit. On a non-zero `record` exit, the Apply stage's own edits (BACKLOG items, state-dir edits) are still committed and only `checkpoint.json` stays unchanged; the owner is told the reason in chat, that the window did not advance, and (when the bundle is missing, as after a session restart) to rerun the retro (the pipeline is interactive). (respec 2) Commits that the Apply stage makes fall after the pin and so land in the next window.
- `scripts/allow.sh`: add `Bash(bash $scripts/retro-gather.sh *)` to the always-allowed base group and name `retro-gather` in the header's always-allowed list (the new script above). The other statements of that list, each edited to name `retro-gather.sh`: `commands/init.md` "base, always" rule group list; `commands/upgrade.md` Permissions check "Always look up" list, the list of scripts `allow.sh` grants without a flag, and the "What each missing rule costs" sentence (add a clause: the retro `gather` call and the pipeline's `record` call are denied). (respec 2) Both callers (the retro agent and the manager running the pipeline) need it, and no flag gates it.
- Docs and statements the change makes untrue, found by searching `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` for the retro window, `retro.lastRun`, and the Gather steps:
  - `agents/retro.md` Window (the `retro.lastRun` shape) and Gather steps 1 to 6 (inline collection, `<sha>..HEAD` ranges, working-tree reads);
  - `pipelines/retro.md` step 1 (launch with the window) and step 4 (records `HEAD` at the time of the step);
  - `docs/guide.md` Files behind the boxes, the `RETRO` row's script list (names only `pr-comments.sh` and `drive-cost.py`);
  - `scripts/allow.sh` header's always-allowed list;
  - `commands/init.md` "base, always" rule list, and `commands/upgrade.md` Permissions check "Always look up" list, no-flag script list, and "What each missing rule costs" sentence, each lacking the new script (the one this ticket adds); (respec 2)
  - `commands/manage.md` `next` (both retro triggers) compares `retro.lastRun` as a date; it stays true and is not edited.
- Tests: new `tests/acceptance/test_retro_gather.py` on `tests/acceptance/fixture.py` (`ScratchCase`), running the script as a subprocess, with a fake `gh` first on `PATH` (the fixture's `bin`, as `test_pr.py` does). A fake `drive-cost.py` (or any other fake collector script) goes in a scratch copy of the plugin's `scripts/` directory holding the fake beside a copy of `retro-gather.sh`, the mechanism `tests/acceptance/test_run_pass.py` `FakePluginCase.fake_plugin` uses; the production script gets no test-only override. Existing tests keep their assertions: the search over `tests/` found none that pins the whole `allow.sh` rule list (`test_pass_context.py` `AllowRuleTest` pins two named rules; `test_allow.py` and `test_checkout.py` pin only an `added 0 rule(s)` rerun); `test_allow_coverage.py` checks the new prompt calls against the new rule as it stands.

**Out of scope:** per-source subagents; changing what the retro analyzes or proposes; `drive-cost.py` or `pr-comments.sh` internals; the `retro.autoFile` rules; a migration (the `retro.lastRun` and `retro.sha` keys keep the form existing checkpoints hold); `commands/manage.md` retro triggers; `scripts/discovery.sh record`, which reads the base SHA at record time (a separate question, reported, not fixed here).

## Diagrams

Crosses components (pipeline, retro agent, script, checkpoint) and orders operations (pin before collectors, record the pin after apply), so one diagram.

```mermaid
flowchart LR
  P1[pipelines/retro.md step 1] -->|launch: window, new bundle dir| A[agents/retro.md]
  A -->|gather: bundle dir, optional since flags| S[scripts/retro-gather.sh gather]
  K[(checkpoint.json retro.lastRun + retro.sha)] -->|window start| S
  S -->|1 pin HEAD before collectors| S
  S -->|2 concurrent, state reads at pin| C[tickets / gate reports / PR comments / evidence / graph / priors+LESSONS / cost]
  C -->|one file per source, manifest last| B[(bundle dir)]
  B -->|read, manifest first| A
  A -->|report with pin SHA| P4[pipelines/retro.md step 4]
  P4 -->|record: bundle dir| R[scripts/retro-gather.sh record]
  B -->|pin| R
  R -->|lastRun = today, sha = pin| K
```

## Acceptance criteria

- [ ] Regression (fails at the base, where step 4 records the state branch's `HEAD` at the time of the step): after a `gather` run and a later state commit, `record` sets `retro.sha` to the bundle's pin, not the new `HEAD`, sets `retro.lastRun` to today's date, and keeps every other key of `checkpoint.json`; a bundle without a manifest makes `record` exit non-zero and leaves `checkpoint.json` byte-identical. A test fails if `record` resolves `HEAD` or writes from a bundle whose gather did not finish. (respec 1)
- [ ] The pin is the state dir's `HEAD` from before any collector started: a test that makes a state commit while a collector runs (a fake `gh` that commits to the state repo before answering) shows the printed pin is the pre-commit `HEAD` and the new commit's ticket section is absent from the bundle. It fails if the script resolves `HEAD` after the collectors start.
- [ ] Every state-branch source reads at the pin, as one table over the sources: ticket sections, gate reports of a window ticket, `TASK-GRAPH.md` PR numbers (a number added after the pin gets no `pr-comments` `gh` call), RCAs, Bug tickets, run-log `issue:` lines, graph history, prior retros, and `LESSONS.md` `Retire when:` entries. For each, a change made after the pin (committed during the run, and an uncommitted edit in the working tree) is absent from the bundle while the pinned content is present; a row fails if that source's collector reads the working tree or a re-resolved `HEAD`. (respec 1)
- [ ] With a since-sha, every git range starts at it and ends at the pin: a ticket `## Rework` section committed before it is absent, one committed between it and the pin is present, one committed after the pin is absent. A since-sha equal to the pin gives exit 0 with every window source `ok` and empty. A since-sha that is not an ancestor of the pin, or does not resolve, exits 1 with no manifest and no collector run; a test fails if the script runs a range from a non-ancestor. (respec 1)
- [ ] Window start from the checkpoint: with no flags, `retro.lastRun` becomes the cost source's `--since` and `retro.sha` the range start; a missing or empty `retro` object gives the whole history and no `--since`; each flag overrides its checkpoint value; each rejected form (one key without the other, a `lastRun` that is not a `YYYY-MM-DD` string) exits 1 naming the field, with no collector run. A test fails if the date and SHA are read from the wrong key or an unknown form is accepted. (respec 1)
- [ ] The PR-comments source covers the union of the `TASK-GRAPH.md` numbers at the pin and the PRs the fake `gh` reports merged since the since-date: a merged PR in no graph gets its comments fetched, and a number in both is fetched once. A test fails if the merged-PR list is dropped or a number is fetched twice. (respec 1)
- [ ] The collectors run concurrently: with a fake `gh` that blocks until the fake `drive-cost.py` (in a scratch copy of `scripts/`) has started, the run finishes, and it fails by timing out when the collectors run one after another. (respec 1)
- [ ] A collector that fails (fake `gh` exits non-zero) leaves every other source's file present and complete, marks that source `failed` in the manifest with its exit code and stderr line, and the script exits 0; a pin that cannot be taken (the state dir is not a git repo) exits non-zero with a reason and writes no manifest.
- [ ] No process the script started is alive when it returns, on the failure path, and after a `TERM` sent while a collector blocks, which also makes the script exit non-zero with no manifest (a test checks the fake collectors' pids). (respec 1)
- [ ] Effective window (respec 2): a test reads the since-date and since-sha back from the manifest and the stdout for a checkpoint-derived window, and for one overridden by `--since-sha` and `--since-date`; each is `none` when absent. A test fails if they are copied from the checkpoint when a flag overrides.
- [ ] The cost source runs `drive-cost.py` for this project only: the argv the fake `drive-cost.py` records is the project dir plus `--since <date>` when a since-date is given, and no `--since` when there is none. (respec 1)
- [ ] `LESSONS.md` entries with a `Retire when:` line appear in the bundle, entries without one do not; ticket sections from every `projects/*` appear, each labelled with its project slug.
- [ ] `allow.sh` prints the `retro-gather.sh` base-group rule and writes it to `settings.local.json`, checked in the style of `test_pass_context.py` `AllowRuleTest`; `test_allow_coverage.py` passes with the `gather` call in `agents/retro.md` and the `record` call in `pipelines/retro.md`. (respec 1)
- [ ] `agents/retro.md` no longer states Gather steps 1 to 6 as inline collection or the `retro.lastRun` shape; it calls `gather`, reads the manifest first, reads any other window state at the pin, keeps one agent for Analyze, Root-cause, and Propose, and reports the pin; `pipelines/retro.md` step 1 makes and passes the bundle dir and step 4 calls `record`, and on a failed `record` still commits the Apply edits, leaves `checkpoint.json` unchanged, and tells the owner the window did not advance; the commands/init.md and commands/upgrade.md statements of the always-allowed list name `retro-gather.sh`; the agent takes the window start from the manifest; the `docs/guide.md` `RETRO` row names `retro-gather.sh`. Review reads these against the script's header. (respec 1)
- [ ] Pre-existing tests keep their assertions; `commands.lint` (`bash -n`, `py_compile`, shellcheck) and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-28

- Underspecified: the window record's form (the ticket named `retro.sha` with no definition and no reader, and left how the agent splits the record into since-date and since-sha), the pin-read rule tested only for ticket sections, the `HEAD`-versus-pin record left in prose, the since-sha edge cases, how a test substitutes `drive-cost.py`, the allow-rule test, and the dropped merged-PR source; the Type was Chore though the next window's contents change.
- Changed: Type is Bug with the base cause in Context and a `Docs:` line; the script reads the window start from `checkpoint.json` `retro.lastRun` (date) and `retro.sha` (the form existing checkpoints hold) and a `record` subcommand writes the pin; new criteria cover every source read at the pin, since-sha equal to or not an ancestor of the pin, the checkpoint forms, the merged-PR union, `TERM` cleanup, the fake-script mechanism, and the `AllowRuleTest`-style rule test; gate reports for window tickets join the bundle.
- No branch work exists yet.

## Re-spec 2 - 2026-11-28

- Underspecified: four more statements of the allow.sh always-allowed list, where the agent gets the effective window start after overrides, and what a failed `record` does to the Apply edits.
- Changed: Scope lists the four sites; gather puts the effective since-date and since-sha in manifest and stdout with a test criterion; a failed `record` still commits Apply edits and tells the owner; the header notes `drive-cost.py` is working-tree and date-based.
- No branch work exists yet.

## Rework 1 - 2026-11-28 (review)

Findings (review-8, tip b4c24e9): reaped-pid killpg race in scripts/retro-gather.sh; one contradicting sentence in commands/upgrade.md; exit-code contract gaps in the script header.

### Required fixes
- [x] scripts/retro-gather.sh:392: call `kill_group(pid)` before `os.waitpid(pid, 0)` in the normal loop, record each reaped pid in a set right after `waitpid`, and in the `except Interrupted` path call `kill_group`/`waitpid` only on children not in that set, so no `killpg` targets a reaped (reusable) pid. Keep the tests green and add or adjust a test that fails if killpg targets a reaped pid.
- [x] commands/upgrade.md:66 (text): replace "without the `retro-gather.sh` rule the retro agent's `gather` call and the retro pipeline's `record` call are denied." with "without the `retro-gather.sh` rule the retro agent's `gather` call and the retro pipeline's `record` call each stop for the owner's approval."
- [x] scripts/retro-gather.sh:51 (text): replace "#   Exit codes (non-zero ones print the reason on stderr and write no manifest):" with "#   Exit codes (non-zero ones print the reason on stderr and write no manifest; on any of them the caller writes no retro and reports the exit and the reason):"
- [x] scripts/retro-gather.sh:69 (text): replace "#   unchanged (the caller tells the owner the window did not advance); 2 usage error; 4 interrupted." with "#   unchanged; 2 usage error; 4 interrupted. On every non-zero exit the caller still commits the Apply stage's edits and tells the owner the reason and that the window did not advance."
Gates passed earlier: implementer only (review is the first gate to bounce). Tip at bounce: b4c24e95dda493816491f3e7aa6269f226f3a5a7.
