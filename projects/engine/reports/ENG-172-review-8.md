# ENG-172 review 8

- Branch `eng-172-retro-gather-script`, tip `b4c24e95dda493816491f3e7aa6269f226f3a5a7`, base `origin/main` (`285e2d2`). Full review (no delta). Risk high, Type Bug.
- Scratch: `worktrees/review-eng-172-retro-gather-script` (removed after this report).
- After the rebase, `scripts/retro-gather.sh`, `tests/acceptance/test_retro_gather.py`, `agents/retro.md`, `pipelines/retro.md` and `scripts/allow.sh` match the implementer's recorded tip `956b531` exactly (`git diff 956b531 HEAD` is empty for them), so the mutation record still applies. The dropped CHANGELOG edit is expected, because main deleted CHANGELOG.md.

## Blocking findings

1. `scripts/retro-gather.sh:392-393` and `:403-404` - concurrency - `kill_group(pid)` runs *after* `os.waitpid(pid, 0)` has reaped the collector. The interrupt path also calls `kill_group` on every child, including children that were reaped seconds or minutes earlier (every name already in `results`). Once a collector is reaped and its group is empty, its pid is free. If the kernel reuses that pid for an unrelated process that leads its own group (a shell job, another agent's `setsid` child), `os.killpg(pid, SIGKILL)` kills that process's whole group. The interrupt path's window lasts as long as the slowest remaining collector, and `pr-comments` makes network calls. Why it matters: a SIGKILL sent to an unrelated process group on the user's machine. Direction: in the normal loop, call `kill_group(pid)` before `os.waitpid(pid, 0)`. The child has already closed its pipe and is a zombie or about to exit, so its pid and group id cannot be reused while it is unreaped. Its status JSON is already read, so a SIGKILL there loses nothing. Record each reaped pid in a set right after `waitpid`, and in `except Interrupted` call `kill_group` and `waitpid` only on children not in that set. No new test is required (pid reuse cannot be forced deterministically). `test_a_process_a_failed_source_left_is_stopped` and `test_term_stops_every_collector_and_writes_no_manifest` must still pass.

2. `commands/upgrade.md:66-68` - invariant (Rules agree across agents) - (text) - The new clause says that without the `retro-gather.sh` rule the two calls "are denied". The retro pipeline is interactive only and never runs in a drive pass (`pipelines/retro.md` lines 3-5). A missing rule there makes the call stop for the owner's approval, not be denied. The sentence just before it says exactly that for the same retro session ("an interactive retro's cost call stops for the owner's approval"), and so does common.md's Shell commands. The ticket's Scope phrased the clause as "are denied", but that phrasing contradicts the pipeline it describes. Facts the replacement keeps: which rule is missing, and which two calls (the agent's `gather` and the pipeline's `record`) it affects. Replace
   `without the `retro-gather.sh` rule the retro agent's `gather` call and the retro pipeline's `record`` / `call are denied.`
   with:
   "without the `retro-gather.sh` rule the retro agent's `gather` call and the retro pipeline's `record` call each stop for the owner's approval."

3. `scripts/retro-gather.sh:51` and `:67-69` - contract - (text) - Ticket Scope requires the header to state, per subcommand, "every exit code and its meaning, and what the caller does on each" (the LESSONS.md script-contract rule says the same). The gather header gives the caller's action only for exits 0 and 1. The record header gives it only for exit 1. The prompts handle every non-zero exit the same way (`agents/retro.md` Gather: "On a non-zero exit ... write no retro and report the exit and the stderr reason"; `pipelines/retro.md` step 4: "On a non-zero exit, still commit the Apply stage's edits ..."), but the header does not say so. Facts kept: the reason goes to stderr, and no manifest is written; record's per-code meanings stay as they are.
   - Line 51: replace `#   Exit codes (non-zero ones print the reason on stderr and write no manifest):` with
     "#   Exit codes (non-zero ones print the reason on stderr and write no manifest; on any of them the caller writes no retro and reports the exit and the reason):"
   - Line 69: replace `#   unchanged (the caller tells the owner the window did not advance); 2 usage error; 4 interrupted.` with
     "#   unchanged; 2 usage error; 4 interrupted. On every non-zero exit the caller still commits the Apply stage's edits and tells the owner the reason and that the window did not advance."

## Acceptance criteria

1. Regression: record writes the pin, not a later HEAD; keeps other keys; a bundle without a manifest exits non-zero and leaves the checkpoint byte-identical. **pass**. `RecordTest` (T:191, T:206) and the record rows T:191/T:203 cover it. The base has no script, so at the base the test errors in setUp. The implementer instead reproduced the base behavior as a mutation (`record` writes `rev-parse HEAD`), which fails on the named assertion T:203. A base run cannot reach that assertion, because the base's behavior lives only in prose, so I accept this as the regression record (note 1).
2. Pin is pre-collector HEAD; a commit made during a collector is absent. **pass**. `PinTest` uses a fake `gh` that commits, plus the `log -p` wait shim; the mutation (pin taken after `run_collectors`) fails T:239.
3. Every state source reads at the pin, as one table over late commits and dirty working-tree edits. **pass**. `PinReadsTest` has rows for tickets, gate, rca, bug, issue, history, retro and lesson, plus the task-graph row (T:280). Each row has a HEAD-read or working-tree mutation recorded.
4. since-sha ranges; since-sha == pin is empty and ok; a non-ancestor or unresolvable sha exits 1 with no collector run. **pass**. `SinceShaTest` covers all three.
5. Window start from the checkpoint, overrides, rejected forms. **pass**. `WindowStartTest` covers it.
6. PR union, each fetched once. **pass**. `PrCommentsTest` covers it, including the concatenation alternative.
7. Collectors run concurrently. **pass**. `ConcurrencyTest` covers it; see note 4 on order dependence.
8. Failure isolation; a state dir that is not a git repo exits non-zero with no manifest. **pass**. `FailureTest` covers both.
9. No surviving process on the failure path and after TERM; exit non-zero with no manifest. **pass**. `test_a_process_a_failed_source_left_is_stopped` and `InterruptTest` check the pids. Finding 1 does not break this criterion; it is a pid-reuse hazard in the same code.
10. Effective window in manifest and stdout, `none` when absent, overrides not copied from the checkpoint. **pass**. `WindowStartTest.window` (T:329) is checked in every window test.
11. Cost argv. **pass**. T:336, T:351, T:363.
12. LESSONS `Retire when:` filter and per-project slug labels. **pass**. `LabelsTest` covers it.
13. allow.sh rule printed and written; `test_allow_coverage.py` passes. **pass** for `AllowRuleTest` (read). `test_allow_coverage` is **unverified** by review (no acceptance runs); the implementer recorded it passing at a tip whose prompt files are identical to this one.
14. Prose: `agents/retro.md`, `pipelines/retro.md`, init.md, upgrade.md, guide.md. **pass** for content against the header. Finding 2 (upgrade.md "denied") and finding 3 (header caller actions) are the deviations.
15. Pre-existing tests keep their assertions; lint and acceptance pass. Pre-existing tests: **pass** (the only test file in the diff is the new one). Lint: **pass** (I ran it with shellcheck present). `commands.acceptance`: **unverified** (acceptance-test's run).
16. No INVARIANTS.md regressions. **fail** on Rules agree across agents (finding 2); the others hold (below).

## Invariants touched

- Rules agree across agents: **does not hold** until finding 2 is fixed. Otherwise the window form, bundle, manifest-first read, exit handling and allow list agree across `agents/retro.md`, `pipelines/retro.md`, the script header, `allow.sh`, `init.md`, `upgrade.md` and `docs/guide.md`. `commands/manage.md` `next` still compares `retro.lastRun` as a date, and the record keeps that form.
- Merging stays gated: holds. The script calls only `gh pr list` (read) and `pr-comments.sh` (`gh api` reads).
- Plugin paths stay portable: holds. Prompts use `${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.sh`, and the script finds `pr-comments.sh` and `drive-cost.py` beside itself.
- State upgrades are never skipped: not touched. The `retro.lastRun` and `retro.sha` keys keep the form the live checkpoint already holds (`{"lastRun": "2026-11-21", "sha": "ea11c29"}`); no migration is needed.

## Mutation record check

`mutation-items.sh <task checkout> origin/main` printed 105 items. I checked every one against the table in `ENG-172-implementer-7.md` (the only implementer report). Every item, and every subTest row of the T:218, T:274, T:302, T:312, T:344, T:360, T:384, T:478 and T:530 tables, has a row with a break and a failing `file:line` that belongs to the item. Rows failing "via T:186" fail inside `assert_no_collector_ran`, the item's own helper. The T:341/T:344/T:365 rows fail on the row's own `ok_gather` exit check (T:153), and the break is a realistic misreading that exits 1. T:399 includes the rejected alternative (concatenation, which fetches 12 twice). No row is empty, and none points at setup or at another item.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

1. The Bug regression record at the base is a setUp error, because there is no script at the base. The implementer's reproduction of the base behavior as a mutation fails on the named assertion T:203. A literal base run cannot do better for a bug whose base lived in prose. I did not file it as a `test` finding.
2. `scripts/retro-gather.sh:155` `log_patch`: `added_runs` (line 186) needs `+++ b/<path>`. A user `diff.noprefix=true` in `~/.gitconfig` changes that to `+++ <path>`, which silently empties tickets, gate-reports and run-log issue lines while the manifest still says `ok`, and that is this ticket's own failure class. Adding `--src-prefix=a/ --dst-prefix=b/` to the `log -p` call would make it independent of config. Not set in this environment.
3. `scripts/retro-gather.sh:261` `--limit 1000`: with no since-date, "every merged PR" is capped at 1000 with no warning. The header states the cap. This repo is at about 230 PRs, so it is fine today. A warning when the list holds exactly 1000 PRs would make truncation visible.
4. `ConcurrencyTest` blocks `gh` until cost starts. That catches a sequential run in `SOURCES` order (pr-comments before cost), but not a sequential run that happens to start cost first. Also making the fake cost wait for a `gh` start marker would make it independent of order.
5. `scripts/retro-gather.sh:490-491`: an INT/TERM that lands between `os.replace` of the manifest and the stdout write exits 4 with a manifest present, which the header says cannot happen. The window is microseconds, and the agent writes no retro on exit 4, so `record` is not reached in practice.
6. `pipelines/retro.md` step 1 names the bundle `retro-<slug>-<YYYYMMDD>`. A second retro on the same day in the same session finds it non-empty, and gather exits 2. "Create a new, empty bundle dir" covers that if the manager picks another name, but the fixed name does not say so.
7. No collector has a timeout, so a hung `gh` hangs the gather until the agent's Bash call times out. The ticket does not ask for one.

## Coverage

- Read in full: `scripts/retro-gather.sh`, `tests/acceptance/test_retro_gather.py`, and the diffs of `agents/retro.md`, `pipelines/retro.md`, `scripts/allow.sh`, `commands/init.md`, `commands/upgrade.md` and `docs/guide.md`.
- Compared against: `scripts/discovery.sh` (exemplar shape: header, `set -euo pipefail`, python heredoc), `scripts/run-pass.py:727-738` (group kill before reap), `scripts/pr-comments.sh` (argument form), `scripts/drive-cost.py:371-374` (argv), `tests/acceptance/fixture.py` (`ScratchCase`, `stub_gh`, `commit`), `test_run_pass.py:787` (`fake_plugin` mechanism), `templates/TASK-GRAPH.md` (`pr` column), and the live `checkpoint.json` `retro` form.
- Grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` and `templates/` for `lastRun`, `retro.sha`, `retro-gather` and "bundle dir"; the only other reader is `commands/manage.md:993/999`, which is unchanged and still true.
- Lint: `commands.lint` passed, with shellcheck present. The embedded Python is not covered by `py_compile`; I read it by hand.
- Not run (by design): `commands.acceptance` and the spec file. There is no UI, so no inspection ran (`commands.preview` is empty). No LSP tool was available.
- REPO.md Review checklist: Every diff (no REPO.md field change; no migration needed; plugin paths ok; rule consistency, giving finding 2), Engine prompts (each new step traced: pipeline step 1 makes the dir and the agent gathers into it; step 4 records from the same dir; `$PROJECT_DIR` is used the way other manage.md script calls use it), Scripts (header against parsing and exit codes, giving finding 3; every git command runs `-C <factory>` after a directory check, and `take_pin` refuses a non-root dir; no systemd or bot use; no staging; no destructive step). Bot and Hook sections: not touched.

## Required fixes

- [ ] scripts/retro-gather.sh:392 - Call `kill_group(pid)` before `os.waitpid(pid, 0)` in the normal loop, record each reaped pid in a set right after `waitpid`, and in the `except Interrupted` path call `kill_group`/`waitpid` only on children not in that set, so no `killpg` ever targets a reaped (reusable) pid.
- [ ] commands/upgrade.md:66 - (text) Replace "without the `retro-gather.sh` rule the retro agent's `gather` call and the retro pipeline's `record` call are denied." with:
  "without the `retro-gather.sh` rule the retro agent's `gather` call and the retro pipeline's `record` call each stop for the owner's approval."
- [ ] scripts/retro-gather.sh:51 - (text) Replace "#   Exit codes (non-zero ones print the reason on stderr and write no manifest):" with:
  "#   Exit codes (non-zero ones print the reason on stderr and write no manifest; on any of them the caller writes no retro and reports the exit and the reason):"
- [ ] scripts/retro-gather.sh:69 - (text) Replace "#   unchanged (the caller tells the owner the window did not advance); 2 usage error; 4 interrupted." with:
  "#   unchanged; 2 usage error; 4 interrupted. On every non-zero exit the caller still commits the Apply stage's edits and tells the owner the reason and that the window did not advance."

## Verdict
verdict: REQUEST_CHANGES
tip: b4c24e95dda493816491f3e7aa6269f226f3a5a7
text-only: no
