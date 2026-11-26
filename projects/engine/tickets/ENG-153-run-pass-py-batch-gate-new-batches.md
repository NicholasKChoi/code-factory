# ENG-153: Add run-pass.py's Batch gate for new one-row batches

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M4
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**` matches `scripts/run-pass.py`; the driver opens PRs only through the tech-lead agent, keeps them draft, and never un-drafts or merges; Auto-merge hands off); Rules agree across agents (the batch selection, suite and tech-lead routing, `openPRs.<n>.headSha` recording, and the "Record origin's tip" step must match `commands/manage.md` Batch gate and its Recorded PR head rule)
- **Unverified assumptions**: a headless tech-lead session pushes and opens draft PRs as it does as a subagent and reports each in its `pr:` lines (ENG-150); `ci-wait.sh` blocks in the foreground until a PR's checks settle (the tests stub `gh`); the suite agent resolves a task branch tip with `checkout.sh scratch` as it does for a manager launch (the branch is a listed task branch)
- **LOC estimate**: 170 (`scripts/run-pass.py`: batch selection ~35, suite launch and routing ~50, tech-lead launch and `pr:` recording ~50, ci-wait with its timeout and the record-origin step ~35; tests and CHANGELOG excluded)
- **Depends on**: ENG-152
- **On merge**: none
- **Source**: MILESTONES.md M4.1 (suite, tech-lead, CI wait); design/M4.md Behavior rules "Stage groups" 4, Contracts "Verdict block" (suite, tech-lead), Owner decisions default (d) and (i); plans/M4.md outline D

## Context

ENG-152 hands every `tested` row to the manager. Most batches in this repo are one standalone task with
no open PR and no simplify step; for those the Batch gate is a fixed sequence (suite, tech-lead, record
the PR, wait on CI) that needs no judgment. This ticket adds that sequence to `scripts/run-pass.py` as
stage 4 for one-row batches only (Owner decision (i): a several-row batch needs a merged top SHA that
lives only in the driver's scratch, which the suite agent cannot resolve) and keeps handing off every
other batch.

## Scope

All in `scripts/run-pass.py` (new in ENG-152; its header gains stage 4), `tests/acceptance/test_run_pass.py` (new in ENG-152), and `CHANGELOG.md`. Stage 4 runs after
stage 3 and before the End step, using ENG-152's launch layer, model table, run log, handoff, and
headline. Batch id (manage.md Files): `<first id>-<last id>`, so a one-row batch of ENG-7 is
`ENG-7-ENG-7`; report paths come from `next.sh <PROJECT_DIR> report <batch id> <agent>`, the suite and
tech-lead prompts name that batch id (their scratch names follow from it), and every handoff line of
this stage (`return`, `error`, `ci`, `auto-merge`) carries the row's task id as `<id>`.

1. **Fast-path batch** (design stage 4, decision (i)): exactly one live row is `tested`, it has no PR
   (its `pr` column is empty; `openPRs` entries hold no branch, so the column is the test), every `dependsOn` row is
   `integrated`, and `batch-risk.sh <branch> <risk>` exits 0 and prints `simplify: none`. Any other
   `tested` set (two or more rows, a row with a PR, a dependency not `integrated`, `simplify: run`, a
   `batch-risk.sh` non-zero exit) writes one handoff line per `tested` row of kind `state` (ENG-152
   Scope 13), its why naming the first failing condition, and launches nothing. ENG-152's `tested, awaiting Batch gate`
   line goes.
2. **Suite**: `code-factory:suite` on the row's `branchTip`, model: the suite agent's frontmatter model,
   then `REPO.md` `models` (`suite`). `LAUNCH_INPUTS` gains a `suite` entry: the batch `<id>`, the SHA,
   the branch as top branch, and the task id with its branch (the suite's `fail:` lines name it), plus
   ENG-152's fixed lines.
   - Any word with a `sha:` other than the row's `branchTip`: a `return` line (agent `suite`, the
     report, the word, why naming the mismatch), no routing of the word, no tech-lead.
   - `PASS`: go on. An `environment: mismatch` key also writes an `issue:` line (it does not block).
   - `FAIL`: the one `fail:` line (verdict.py rejects a FAIL with none) is routed: `stale-test` and
     `impl-defect` write the Rework from the fixes under its `### <id>` group (ENG-152 Scope 10, gate
     `suite`, its Source line `passed tips: none; bounced tip: <the suite's sha:>`), set `rework`, and bump `reworkCount` under ENG-152's cap and threshold checks (a check
     that fails writes a `return` line and nothing else); `spec-gap` sets `needs_spec` and also writes a
     `return` line (agent `suite`, the report, word `FAIL`, why naming `spec-gap`) so the manager runs
     the Re-spec route with the suite's finding (a `low` row would otherwise relint clean and lose
     it); `environmental`,
     or a `fail:` naming another task, writes a `return` line (agent `suite`, the report, word `FAIL`,
     why naming the case) and changes no row. No tech-lead.
   - `BLOCKER`: a `return` line (agent `suite`, the report, word `BLOCKER`); the row stays `tested`
     (the manager applies manage.md Batch gate's `blocked` route).
3. **Tech-lead**: one launch for the batch, the task marked new with its branch and base
   `<baseBranch>`, and its risk; model from `batch-risk.sh`'s `tech-lead:` line, then `REPO.md`
   `models` (`tech-lead`). `LAUNCH_INPUTS` gains a `tech-lead` entry with these.
   - **No rerun**: the tech-lead may have pushed or opened a PR before it failed, so ENG-152's
     rerun-once rule does not apply to it. An error result, a timeout, a missing or unparsed report,
     or a usage-limit stop during its session writes one `error` line (agent `tech-lead`, the report
     path or `-`, why naming the case and `PR state unknown`), the row stays `tested`, and no CI wait
     or auto-merge step runs. A usage-limit stop also ends the pass as ENG-152 Scope 11 says
     (`result: error`, `reason: usage-limit`, a `limit:` line, exit 1); the other cases end as a
     handoff pass (exit 10).
   - `OPENED` with exactly one `pr: <id> <n> <sha> new` line naming this row: first verify it with
     `gh pr view <n> --repo <host>/<repo> --json headRefOid,isDraft,state` (state `OPEN`, `isDraft`
     true, `headRefOid` equal to `<sha>`, and `<sha>` equal to the row's `branchTip`). A mismatch or a
     failed `gh` call writes an `error` line naming `#<n> <sha>` and what failed, records nothing,
     and leaves the row `tested`. Then, in this order: (1) add (creating the `openPRs` object when the key is absent)
     `openPRs.<n>` as exactly `{"headSha": "<sha>"}` to `checkpoint.json` (every other key and value
     kept, same 2-space JSON layout and key order plus the new entry), written atomically (a temp file
     in the same directory, then `os.replace`); (2) set the row `in_review pr=<n> branchTip=<sha>`;
     (3) run `checkout.sh task <PROJECT_DIR> <branch>` (manage.md "Record origin's tip"). A failure at
     (1) or (2) writes an `issue:` line and an `error` line whose why names `#<n> <sha>` and the step,
     and the later steps do not run (the step already done stays). At (3) a non-zero exit, or a
     printed tip other than `<sha>`, adds an `issue:` line and an `error` line; the row stays
     `in_review` with its `pr` and `branchTip`, and the `openPRs` entry stays.
   - `OPENED` with no `pr:` line for this row, an `update` line, or a line naming another task: a
     `return` line (agent `tech-lead`, the report, word `OPENED`, why naming the case); a matching
     `new` line among them is still recorded first as above.
   - `NEEDS_HUMAN_REVIEW`, `NEEDS_SPEC`, `NOT_LINEAR`, `EMPTY`: the row stays `tested`, no PR is
     recorded, and one `return` line carries agent `tech-lead`, the report, and the word.
4. **CI wait**: with `REPO.md` `babysit` true and a PR recorded, run `ci-wait.sh <host>/<repo> <n>` in
   the foreground, `<host>` and `<repo>` from `REPO.md` (ENG-152 Scope 3), killed after
   `CODE_FACTORY_DRIVER_CI_TIMEOUT` seconds (default 3600; a kill counts as exit 124). It runs in its
   own process group (`start_new_session=True`) and the timeout kills the whole group, so `gh` dies
   with it. Exit 0 logs `ci
   <n>: green`. Any other exit writes a `ci` line: agent `babysitter`, report `-`, word the exit, why
   `#<n>`.
5. **Auto-merge**: with `REPO.md` `autoMerge.maxMergeRisk` set (the nested `autoMerge:` block's
   two-space-indented `maxMergeRisk:` line; empty or absent is unset), a recorded PR writes an
   `auto-merge` line, why `#<n>` (design: the manager's Auto-merge decides it).
6. **Usage limit**: a limit stop (ENG-152 Scope 11) from the suite session launches no tech-lead; the
   row stays `tested` with a `state` line (why `usage-limit`).
7. **Dry run**: when stage 4 is the first stage group with work, `--dry-run` prints `plan: batch
   suite <id> (<model>)` and stops (ENG-152 Scope 1); it does not plan the tech-lead, which depends on
   the suite's result.
8. **Headline**: an opened row shows as `<id> in_review #<n>`.
9. **Existing tests**: the `test_run_pass.py` cases ENG-152 adds (new there) keep their assertions. A case whose run ends
   with a `tested` row either gives it a non-fast-path shape (a second `tested` row, or a `tested`
   dependency) or stubs suite and tech-lead reports for it; the `tested, awaiting Batch gate`
   assertions are replaced by the stage-4 outcome.
10. **Tests**: new cases in `tests/acceptance/test_run_pass.py` with ENG-152's `claude` stub (suite and
   tech-lead reports by table; the tech-lead stub pushes the branch to the fixture's bare origin) and a
   `gh` stub for `ci-wait.sh` that records the PR numbers it is asked about.
11. **CHANGELOG.md** `## Unreleased`: one entry.

**Out of scope:** several-row batches, simplify and its proof check, update batches, stacked batches,
base-only branches, the Sync and re-check of open PRs, Rebases, the babysitter, Auto-merge, and the
Stale PR body steps (all hand off); the second suite run manage.md allows after a moved top task. The
design/M4.md Stage groups 4 text is updated by the session, not this ticket.

## Diagrams

```mermaid
flowchart TD
  T[tested rows] --> Q{one row, no PR, deps integrated, simplify none}
  Q -->|no| H[state line per row]
  Q -->|yes| S[suite on branchTip]
  S -->|FAIL| RW[Rework / needs_spec / return line]
  S -->|BLOCKER| H2[return line]
  S -->|PASS| TL[tech-lead on batch-risk model]
  TL -->|other word| H2
  TL -->|OPENED| R[openPRs headSha, row in_review, checkout.sh task]
  R --> CI{babysit}
  CI -->|true| W[ci-wait.sh, bounded]
  W -->|non-zero| C[ci line]
  R & W --> AM{maxMergeRisk set}
  AM -->|yes| A[auto-merge line]
```

## Acceptance criteria

- [ ] (respec 1) One standalone `tested` row with no PR: suite PASS then tech-lead OPENED with `pr:
  <id> 301 <sha> new` leaves the row `in_review` with `pr` 301 and `branchTip` `<sha>`,
  `checkpoint.json` `openPRs.301.headSha` equal to `<sha>` with every other key and the 2-space layout
  byte-identical apart from the added entry, the task checkout's `origin/<branch>` at `<sha>`, and
  headline `<id> in_review #301`. The suite prompt names the id, SHA, and branch; the report paths are
  `<id>-<id>` batch ones. The fixture's `checkpoint.json` starts in 2-space layout.
- [ ] (respec 1) Models: tech-lead runs on `batch-risk.sh`'s `sonnet` for a `standard` and a `low` row;
  `REPO.md` `models: {tech-lead: haiku, suite: sonnet}` wins for both agents (the stub's recorded
  `--model`); suite otherwise runs on the suite agent's frontmatter model.
- [ ] (respec 1) Each of these writes a `state` line per `tested` row, launches no suite or tech-lead,
  and keeps the rows `tested`: two `tested` rows; a row with a `pr` value; a row with a `tested` dependency; a `high` row (`simplify: run`); a
  `batch-risk.sh` stub exiting 1.
- [ ] (respec 1) Suite FAIL: `impl-defect` and `stale-test` each write the Rework (gate `suite`) from
  the `### <id>` group and set `rework`, the Source line reading `passed tips: none; bounced tip:
  <suite sha>`; `spec-gap` sets `needs_spec` and writes a `return` line, and the next pass exits 10
  at the prescan; `environmental` and a `fail:` naming another task each write a `return` line and
  leave the row `tested`; a bump past `reworkCap`, and a rework that would reach `respecThreshold`,
  each write a `return` line and no Rework. A suite report whose `sha:` differs from `branchTip`
  writes a `return` line and launches no tech-lead. No tech-lead runs in any of them.
- [ ] (respec 1) Suite BLOCKER writes a `return` line and the row stays `tested`; suite PASS with
  `environment: mismatch` logs `issue:` and tech-lead still runs.
- [ ] (respec 1) Tech-lead `NEEDS_HUMAN_REVIEW`, `NEEDS_SPEC`, `NOT_LINEAR`, and `EMPTY` (a table) each
  keep the row `tested`, record no PR, and write one `return` line with the report path and word.
- [ ] (respec 1) After the PR opens: OPENED with no `pr:` line, with an `update` line, and with a line
  naming another task each write a `return` line; a `checkout.sh task` stub exiting 1, and one printing
  another tip, each write `issue:` and `error` lines while the row stays `in_review` with its `pr` and
  the `openPRs` entry stays.
- [ ] With `babysit` true, a `gh` stub whose checks pass logs `ci <n>: green`; one whose checks fail
  writes a `ci` handoff line and the run exits 10; with `CODE_FACTORY_DRIVER_CI_TIMEOUT=2` and a `gh`
  stub that sleeps and records its PID, the wait is killed, a `ci` line with word `124` is written,
  and the stub's PID is no longer running. With
  `autoMerge.maxMergeRisk` set, the opened PR gets an `auto-merge` line.
- [ ] (respec 2) Tech-lead is never rerun: an error result, a missing report, and a usage-limit
  stop during its session each make one tech-lead launch, one `error` line naming `PR state
  unknown`, and leave the row `tested` with no CI wait; the error result and missing report exit 10,
  the usage-limit stop prints `reason: usage-limit` and exits 1. A `checkpoint.json` with no
  `openPRs` key gains one holding the new entry. After OPENED, a fake `graph.sh` failing on
  `set` leaves the `openPRs` entry, writes an `error` line naming `#<n> <sha>`, and runs no
  `checkout.sh task`; the recorded order is entry, row, checkout (stubs log their calls).
- [ ] (respec 3) OPENED whose `gh pr view` stub reports the PR not draft, closed, or at another
  head writes an `error` line naming `#<n> <sha>`, records no `openPRs` entry, and leaves the row
  `tested`. A `checkpoint.json` write that fails at step (1) (the directory made read-only, or the
  replace forced to raise) leaves the file byte-unchanged, writes `issue:` and `error` lines naming
  `#<n> <sha>`, and makes no `graph.sh set` or `checkout.sh task` call.
- [ ] (respec 4) With a fast-path `tested` row and no earlier stage work, `--dry-run` prints one
  `plan: batch suite <id> (<model>)` line and no tech-lead plan line, launches nothing, and leaves
  the state dir unchanged (no run log, handoff, or `checkpoint.json` change).
- [ ] (respec 1) A suite session reporting the usage limit launches no tech-lead and leaves a `state`
  line for the row.
- [ ] (respec 1) ENG-152's `test_run_pass.py` cases still pass, and none asserts the `tested, awaiting
  Batch gate` line.
- [ ] No stub call or script call in any case runs `gh pr ready` or `gh pr merge`.
- [ ] `python3 -m py_compile scripts/run-pass.py` and the acceptance suite pass.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-23

- Gaps (spec-gate 1): the suite could not resolve a merged batch SHA; an unreachable opus model case; suite inputs, model, report ids, and handoff fields unstated; a wrong `host/repo` source; only one PR's CI awaited; untested hotspots; ENG-152's tests would break; a contradictory "changes no row".
- Changed: decision (i) restricts the fast path to one-row batches (gaps 1, 5, 9 fall away); Scope rewritten with suite and tech-lead inputs, `REPO.md` host/repo, a bounded CI wait, the usage-limit and existing-test rules; criteria extended.
- No branch work exists yet.

## Re-spec 2 - 2026-11-23

- Gate 2: batch id form, `openPRs` holding no branch, tech-lead reruns after a possible PR open, write order and atomicity after OPENED, the suite Rework Source line, the CI timeout leaving `gh` alive, and over-specified criteria wording.
- Changed: Scope preamble, 1, 2, 3 (no rerun; ordered, atomic recording), 4 (process-group kill); criteria updated and one added.
- No branch work exists yet.

## Re-spec 3 - 2026-11-23

- Gate 3: a suite `spec-gap` on a `low` row lost its finding; suite `sha:` and the tech-lead's PR were trusted unverified; the failed `checkpoint.json` write and suite `respecThreshold` cases had no criteria; the batch-level handoff id disagreed with ENG-152.
- Changed: Scope 2 (sha check, spec-gap return line), Scope 3 (PR verified with `gh pr view` before recording); ENG-152 Scope 13 now says batch-level lines carry the row id; criteria extended and one added.
- No branch work exists yet.

## Re-spec 4 - 2026-11-23

- Gate 4: a usage-limit stop in the tech-lead session had no stated exit; an absent `openPRs` key and stage-4 `--dry-run` output were unstated.
- Changed: Scope 3 (limit stop exits 1 per ENG-152 Scope 11; `openPRs` created when absent), new Scope 7 (dry run) with its criterion (gate 5); the no-rerun criterion states each exit.
- No branch work exists yet.

## Rework 1 - 2026-11-25 (review)

Bounced by review (reports/ENG-153-review-7.md) at `854037d7fb3ffdf2514a709ce2dd80b3020f3e62`. No gate had passed the task before.

Findings:

- `reports/ENG-153-implementer-1.md:13`: the mutation record names 4 breaks for about 60 added test items, and none names the test or assertion that failed (review-7 finding 1 lists every uncovered item).
- `tests/acceptance/test_run_pass.py:1185` (`test_not_fast_path`, row `"tested dependency"`): the row stops at the row-count check (`scripts/run-pass.py:1141`) and never reaches the dependency loop (`scripts/run-pass.py:1146-1148`); no test reaches that loop.

Required fixes:

- [x] In a `mutate-ENG-153` scratch (common.md Tests), make one break per test item review-7 finding 1 lists, run that test alone, and record the test, the row, the assertion that failed, and the break in the implementer report. Where a test name states a choice, use the rejected alternative as the break (review-7 lists examples).
- [x] Add a `test_not_fast_path` row with ENG-4 `in_review`, `pr=12`, `openPRs {"12": {"headSha": "abc"}}`, and ENG-5 `tested` depending on ENG-4; assert the handoff is exactly `["h1 ENG-5 state - - - Batch gate not fast path: dependency ENG-4 not integrated"]` and that no suite is called. Check it fails with the `for d in r["deps"]` loop deleted.
- [x] In every `test_not_fast_path` row, assert the full why, not only the `Batch gate not fast path: ` prefix. Keep the `2 tested rows` row.

## Rework 2 - 2026-11-25 (review, text)

Bounced by review (reports/ENG-153-review-9.md) at `56457bb0ef441d827231bbb01aa1c93a7003d7bd`. Review-9 found all three Rework 1 fixes met; no other gate has passed the task.

Findings:

- `scripts/run-pass.py:1080`, `:1231`, `:283` and `tests/acceptance/test_run_pass.py:1017` (text): docstrings point into the ticket ("Scope 10", "Scope 3", "Scope 6") or name it ("(ENG-153)"); the rebase below conflicts on these docstrings anyway.

Required fixes:

- [x] Rebase `eng-153-run-pass-batch-gate` onto local `eng-152-run-pass-fast-path` (tip ceac652; this branch has no PR, so a rebase is allowed), resolving the conflicts in `scripts/run-pass.py` and `tests/acceptance/test_run_pass.py` toward ENG-152's reworded docstrings plus this branch's additions. Re-check that the mutation record's line numbers match the new tip.
- [x] Apply these replacements verbatim (text-only), after the rebase:

   - `scripts/run-pass.py:1080-1081` (`bounce`). Replace with:
     ```
             """Writes the Rework section from the gate's Required fixes, then sets rework. The suite passes
             its own `### <id>` group's fixes, no passed tips, and its sha: as the bounced tip."""
     ```
     Facts kept: the driver writes the Rework from the fixes, then sets `rework`; the suite passes its own
     `### <id>` group's fixes, no passed tips, and its `sha:` as the bounced tip. Dropped (the defect):
     "Scope 10".
   - `scripts/run-pass.py:1231` (`record_pr`). Replace with:
     ```
             """Verifies the opened PR with gh pr view, then records it: the openPRs entry, the row, and
             the task checkout's origin tip. True when every step held."""
     ```
     Facts kept: it verifies and records an opened PR, and it returns True when every step held.
     Dropped (the defect): "Scope 3". Checked against the code: `gh pr view` at 1244, `add_open_pr` at
     1261, `set_row` at 1266, and `checkout.sh task` at 1270.
   - `scripts/run-pass.py:283-284` (`choose_model`). This branch edits the docstring and keeps "Scope 6".
     Replace with:
     ```
         """Model for one launch (manage.md Risk and model choice). rework_text: None (not a rework), True
         (latest heading text-only), False. table: the model a script decided (tech-lead from
         batch-risk.sh). Returns (model, overridden)."""
     ```
     This is ENG-152's reworded docstring plus this branch's `table:` sentence. Facts kept: what
     `rework_text` and `table` mean, and that it returns `(model, overridden)`. Dropped (the defect):
     "Scope 6 model table".
   - `tests/acceptance/test_run_pass.py:1017-1018` (`BatchGateTest`). Replace with:
     ```
         """Stage 4, the Batch gate fast path. Subtests each use their own row id, since a task branch
         name follows from it."""
     ```
     Facts kept: stage 4, the Batch gate fast path, one row id per subtest, and the reason for it.
     Dropped (the defect): "(ENG-153)".
- [x] Reword the subject of the Batch gate commit so it carries no ticket id (`(ENG-153)`) during the rebase.
