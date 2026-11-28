# ENG-167: Restart babysitting on each PR a Rebases push moves

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 220 (new `scripts/babysit-start.sh`, about 120 lines of bash with a short python read of `REPO.md`, `TASK-GRAPH.md`, and `checkpoint.json`; one rule in `scripts/allow.sh`; prose in `commands/manage.md` Rebases, Batch gate step 4, Mode `babysit`, Mode `drive`, and the allow lists of `commands/init.md` and `commands/upgrade.md`; tests excluded)
- **Depends on**: ENG-166
- **On merge**: none
- **Source**: BACKLOG.md item "A milestone PR whose CI finishes after a rebase is never considered for Auto-merge again"

## Context

`commands/manage.md` Rebases records each rebased child's new `headSha` and then starts nothing, and Batch gate step 4 starts its babysitting walk before it rebases the open PRs above the batch, so rebased PRs are left with nothing waiting on their checks or are judged at heads Rebases has not yet recorded. The fix makes the babysitting start after every Rebases run that needs one a single call of a new script, `scripts/babysit-start.sh`, made as the Rebases step's last action. Its arguments are the tips Rebases recorded, so the start cannot be formed before Rebases, and the script starts only when every PR the walk covers has its recorded head equal to the tip passed for it, so the order and the head pins have tests.

### Cause (from the RCA)

Not an RCA; traced here. `commands/manage.md` `### Rebases` names four callers (tech-lead update push, babysitter FIXED, Auto-merge exit 0, base-behind) and ends each path after "Record each `pushed <child> <sha> from <old>` line's `<sha>` ... before any launch" and "Record each tip the agent reports as its PR's `headSha`". Only the Auto-merge exit 0 bullet has its own wait that reaches the children afterwards ("wait on the next PR's checks before merging it"). The holes are:
- a Rebases run outside the named callers, such as the rebase agent launched on an owner's answer, which no walk follows;
- Batch gate step 4, which starts babysitting before it rebases the open PRs above the batch ("start babysitting ... When an update push moved a branch that has open PRs above it outside the batch, rebase them"), on both its no-blockers and non-fast-forward paths. In a pass run with `CODE_FACTORY_DRIVE_PASS=1` the walk runs in the foreground, so it reaches those children before they are rebased, and nothing waits on their new heads;
- Mode `babysit` FIXED, which says to "start the wait again" without saying that the Rebases step for the PRs above the FIXED PR comes first, so the walk can move up to children at heads from before the rebase.

`### Open-PR pass` ("Candidates are the graph rows with `milestone=none`") never picks up a milestone row afterwards. No test caught this because the decision and its order live only in prose that no test runs.

### Evidence

Run logs of the project: `reports/run-20261125-1904.md` (#211 declined `checks-failed`, no checks reported) and `reports/run-20261125-2100.md` (#211 `DIRTY`, no checks); `reports/run-20261125-2238.md` (on owner answer Q159 the rebase agent rebased #211 and #212, pushed `9453b68` / `bfb8934`, "headSha recorded", and nothing started); `reports/run-20261125-2239.md` (#211 and #212 drafts, checks pending); `reports/run-20261127-1428.md` and `reports/run-20261127-150254.md` (both still open drafts; chores held by the chore budget); and `reports/run-20261127-165109.md`, where a hand-run `babysit #211, #212` reached GREEN and merged #211.

### Ruled out

- A bug in `scripts/rebase.sh` or `scripts/merge.sh`. Both do what their headers state; the missing step belongs to the manager.
- The base-behind caller (`run` step 0.5, Behind PRs). It takes only `milestone=none` rows, which the open-PR pass re-checks.
- The Auto-merge decline repeat rule, which is unrelated.

A milestone PR that falls behind the base has no automatic rebase at all (Behind PRs takes only `milestone=none`), which is why the owner was asked (Q159). That is a separate gap, out of scope here.

Docs: `commands/manage.md` Rebases; `commands/manage.md` Mode `babysit`; `docs/guide.md` PR row of the component table

## Scope

- (respec 2) **New `scripts/babysit-start.sh`**. It decides whether a Rebases run starts or restarts babysitting, and at which PR and head. Its header is the contract, in the shape of `scripts/rebase.sh` (usage, inputs, read order, stdout lines, exit codes).
  - Usage: `babysit-start.sh <project-dir> <caller> [--in-flight <PR>]... <branch>=<sha>...`.
  - `<caller>` is one of `update-push`, `fixed`, `direct` (caller table below). The Auto-merge and base-behind callers do not call the script, so any other value is a usage error.
  - The `<branch>=<sha>` list is the walk, bottom-up. Its first entry is where the walk starts, and the rest are the PRs above it whose heads Rebases just recorded:
    - `update-push`: the PRs of the stack that tech-lead pushed, at their pushed heads, then the rebased children.
    - `fixed`: the FIXED PR at its FIXED SHA, then the rebased children.
    - `direct`: the rebased children.
  - Each listed branch appears once, with the last tip recorded for it.
  - `--in-flight` is accepted only with `direct`.
  - It reads `babysit` from `REPO.md` at `realpath <project-dir>/../..`, as `rebase.sh` does. It reads each listed branch's PR from `<project-dir>/TASK-GRAPH.md` (the row whose `branch` is the listed branch, via `graph.sh list`) and `openPRs.<PR>.headSha` from `<project-dir>/checkpoint.json`.
  - Order of checks and reads:
    1. Arguments. A usage error exits before any file is read.
    2. `REPO.md` and its `babysit` value, read on every call.
    3. Skip rules, decided from the arguments and `babysit` alone, before the graph or checkpoint is read:
       - `babysit` false, with `update-push` or `direct`: skip, because the owner chose no automatic babysitting. `fixed` is not skipped on `babysit` false: it continues a walk already running, which Mode `babysit` runs by name even then.
       - `direct` with an `--in-flight` PR: skip, because a walk on the stack is in flight in this session and reaches the children (Rebases prose below).
       - A skip exits 0 without reading the graph or the checkpoint. So a listed branch with no graph row, or a missing or unreadable graph or checkpoint, still gives the skip.
    4. Otherwise, read the graph and the checkpoint. For every listed entry, the recorded `openPRs.<PR>.headSha` must equal its `<sha>`, not only for the first entry. When all match, print the start for the first entry.
  - Stdout: one line. A start prints `start #<PR> <branch> <sha>` for the first listed entry. A skip prints `skip: <reason>`, where the reason names the rule that decided (babysit off, or the in-flight PR). The implementer words each reason.
  - Exit codes:
    - 0: the line was printed.
    - 1: a read failed (no `REPO.md`, a `babysit` value other than `true` or `false`, and, on the start path only, an unreadable graph or checkpoint or a listed branch with no graph row or no PR). It prints a stderr message and no stdout line.
    - 2: a usage error (unknown caller, no entry, a malformed `<branch>=<sha>`, a sha that is not 7 to 40 hex digits, a repeated branch, or `--in-flight` with a caller other than `direct` or with a value that is not a PR number). It is reported before any file is read.
    - 3: on the start path, a listed entry's recorded head is absent or differs from its sha. Stdout names each such PR and both values, and has no `start` line.
- (respec 2) **New `tests/acceptance/test_babysit_start.py`**, on `tests/acceptance/fixture.py`, following `tests/acceptance/test_lock.py` (table cases over one script's exit codes). The cases are the Acceptance criteria below.
- **`scripts/allow.sh`**: add `babysit-start.sh` to the base group (always allowed; it reads state and writes nothing), and add it to the header's list of always-allowed scripts. Update every list that names the base group's scripts:
  - `commands/init.md` (Rule groups, base);
  - (respec 2) `commands/upgrade.md` Permissions check: the "Always look up" list, the "none for ..." flag list, and the "What each missing rule costs" sentences. The new cost sentence says that without the rule, the babysitting start after an update push or FIXED push that rebased PRs above it, and after a `direct` Rebases run, is denied, so nothing starts there.
  - `tests/acceptance/test_allow_coverage.py` then checks the new prompt call. No other test pins the rule list (searched `tests/acceptance/test_allow.py`; its counts are of network hosts).
- (respec 2) **Caller table**. The script's decision and the prose both follow this contract:

  | Rebases caller | `<caller>` | Walk list | Result | Why |
  |---|---|---|---|---|
  | tech-lead update push (Batch gate step 4, no-blockers and non-fast-forward paths) | `update-push` | pushed PRs of the stack, then rebased children | start at the lowest pushed PR, unless `babysit` is false | Step 4 makes no start of its own for a stack whose update push runs Rebases. The start is the Rebases step's call. |
  | babysitter FIXED on a PR with open PRs above it | `fixed` | the FIXED PR, then rebased children | restart the wait at the FIXED PR, whatever `babysit` is | The walk on the FIXED PR restarts only after Rebases recorded the children, then moves up to them at those heads. |
  | Auto-merge exit 0, by `rebase.sh` or by the rebase agent | not called | none | none | The Auto-merge exit 0 bullet already waits on the next PR's checks before merging it. A call here would only ever skip, and on a machine without the new rule it would raise a handoff for nothing. |
  | any other Rebases run, such as one an owner answer directs or one the user asks for in a session | `direct` | rebased children | start at the lowest child, unless `babysit` is false or a walk on the stack is in flight | Nothing else waits on the rebased PRs. |
  | base-behind (`run` step 0.5) | not called | none | none | It covers only `milestone=none` rows, which the open-PR pass re-checks. |

  The `rebase #41-#43` example in Manager lock is the phase label of any Rebases run. It adds no caller: a run the user asks for by name is `direct`.
- (respec 2) **`commands/manage.md` `### Rebases`**: add one babysitting step for the `update-push`, `fixed`, and `direct` callers only. The step comes after the step's last record of tips: the script's `pushed` lines on every exit, then the tips the rebase agent reports when one was launched. The Auto-merge and base-behind callers make no call.
  - Children passed: each child whose new tip this run recorded, bottom-up, up to the first child that was not rebased (one the script left unprocessed or the agent aborted or reported no tip for). A child above that one is not passed. `rebase.sh` and the rebase agent go bottom-up and stop at the first failure, so the children passed are an unbroken run from the bottom of the children.
  - When the call is made:
    - `update-push` and `fixed`: always, with their walk lists as in the table, even when no child was recorded, since the pushed or FIXED PR still needs its walk.
    - `direct`: only when at least one child was recorded. When none was, the stack's lowest child was not rebased, it is with the human, and nothing starts.
  - `--in-flight`, `direct` only: pass each PR of the same stack (the moved branch, a PR below it, or a rebased child) whose babysitting started in this session and whose walk has not ended. This is the same notion as open-PR pass step 2 and `run` step 0.5. Why a walk in flight reaches the children: the top child is the top of the stack (`rebase.sh`'s stack check refuses an open PR based on the top child), so the walk has not moved past them. Outside a drive pass its wait is `ci-wait.sh` on the PR, which Auto-merge already counts as judging the PR's current head. Each GREEN merges only through Auto-merge, pinned to the recorded `headSha`. A drive pass has no walk in flight while a `direct` Rebases run happens, so it passes none.
  - By exit:
    - 0 with `start`: start Mode `babysit`'s wait at the printed PR, on the printed head. For `fixed` this is the FIXED PR's restarted wait. Use the same call Mode `babysit` uses for every start: in a pass run with `CODE_FACTORY_DRIVE_PASS=1` the foreground `checks-evidence.sh` call, never a background command. The walk moves up the stack from there. On GREEN it merges only through Auto-merge, under its conditions and Head pin (the recorded `headSha`, which the script checked against each passed tip).
    - 0 with `skip`: start nothing.
    - 1, 2, or 3: log an `issue:` line with the output, start nothing, and list the PRs of the walk list under Needs you (a handoff item in a drive pass). For `fixed`, this ends babysitting of the FIXED PR and the PRs above it for this pass.
    - A denied call: handle it per Plugin script calls, Denied call (the handoff names `allow.sh` when the rule is absent), log an `issue:`, and start nothing. For `fixed`, end babysitting as for exit 1. Every denial is a start the walk needed, because only callers whose start the script decides make the call.
  - Edit the sentences this makes untrue: the exit 0 bullet "every child is rebased and pushed; launch no agent, except on the Auto-merge path" now also says the babysitting step follows for the callers that make the call. The caller list gains the `direct` case.
- (respec 2) **`commands/manage.md` Batch gate step 4**, on both the no-blockers path and the non-fast-forward path:
  - For a stack where an update push moved a branch that has open PRs above it outside the batch, step 4 records the pushed heads and then runs Rebases (`update-push`). It makes no babysitting start of its own: the start is the Rebases babysitting step's call, with the stack's pushed PRs first in the walk list.
  - For a stack with no such PRs above it, step 4 keeps today's direct start (when `babysit` is true, once per stack, at the lowest pushed PR, on its pushed head).
  - Today the text starts babysitting first and then rebases; that order goes.
- (respec 2) **`commands/manage.md` Mode `babysit` FIXED bullet**: when open PRs are above the FIXED PR, record the FIXED SHA (keeping the old tip for Rebases), run Rebases (`fixed`), and let the Rebases babysitting step restart the wait. Do not restart the wait directly. With no open PRs above, the wait restarts directly as today.
- **`commands/manage.md`, other statements of when babysitting starts** (all found by the search below). Edit each one the change makes untrue:
  - Mode `drive` intro: "start babysitting (below) for each batch that opens or updates PRs";
  - (respec 2) Mode `babysit` intro, which lists the starts of the CI wait as "the first, each restart after a babysitter verdict, and the restart from an update push". It gains the start a Rebases babysitting step prints, which is the same call;
  - Mode `babysit` ESCALATE bullet, "restart babysitting from that push, on the pushed head": check it against the new Batch gate step 4, where the start of a stack whose push runs Rebases comes from the Rebases step, and edit it if it becomes untrue;
  - (respec 2) the Auto-merge exit 0 bullet, "wait on the next PR's checks": it stays true, since the Auto-merge caller makes no call. Check only;
  - open-PR pass step 2, "Skip in-flight babysitting", and `run` step 0.5's skip of "a PR whose babysitting started in this session": a walk the Rebases step started in a single session is one more in-flight case. Check only.
- **`scripts/pass-context.sh` header and the matching `commands/manage.md` sentence** "Never check ... at a Rebases step". I confirmed both at the base. They stay true: the start belongs to the Rebases step, so no check sits between Rebases and the start, and a babysitter launch inside the started walk takes the existing `babysit` unit. Edit them only if the new Rebases text makes their list of what a Rebases step routes untrue.
- **`docs/guide.md` component table, `PR` row**: add `babysit-start.sh` to the scripts column. Read the row at ENG-166's end state, which may reword the row's `pr.sh` description.
- **Searches done** (repeated for this re-spec, at `origin/main`):
  - `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md` for statements of when babysitting starts, "start the wait again", and "launch no agent". The sites are those listed above. `agents/`, `pipelines/`, `references/`, and `README.md` hold none: `agents/babysitter.md` returns FIXED with the new SHA but says nothing about when the wait restarts, and `agents/rebase.md` reports tips but starts nothing.
  - `tests/` for tests of this behavior: only `tests/acceptance/test_checks_evidence.py` and `tests/acceptance/test_pass_context.py` mention babysit, and neither tests a babysitting start. `test_pass_context.py` pins only its own rules, not the allow set. So existing tests keep their assertions. No test asserts prompt wording (CLAUDE.md).
- `agents/rebase.md` is out of scope (ENG-166 changes it). It already reports each tip and each aborted branch, which is all the Rebases step needs.

**Out of scope:**
- Letting the open-PR pass take milestone rows: a design change to its rule that it never auto-merges a milestone PR.
- A PR declined `checks-pending` or `checks-failed` that is never rebased, or a walk that ends at exit 124 or a denied call. Each is still re-checked only by a later gate or a hand-run babysit (Open questions).
- An automatic rebase of a milestone PR that fell behind the base.
- The `scripts/run-pass.py` chore budget count, and the Chore budget bullet in `commands/manage.md` Graph. It counts only rows "whose PR does not qualify for Auto-merge", so nothing in it becomes untrue.
- `babysit: false` behavior for automatic starts: the owner chose no automatic babysitting.

## Diagrams

The change crosses components (manager prose, the new script, Mode `babysit`, Auto-merge) and changes the Rebases step of the PR control loop.

```mermaid
flowchart LR
  subgraph read
    R0[update-push pushed heads / FIXED SHA] --> R3[walk list bottom-up with tips]
    R1[rebase.sh pushed lines] --> R3
    R2[rebase agent reported tips, up to first abort] --> R3
  end
  subgraph record
    R3 --> C1[openPRs headSha per PR]
  end
  subgraph act
    C1 --> S{babysit-start.sh caller, in-flight, walk list}
    S -- "skip: babysit off / in flight, graph and checkpoint unread" --> N[start nothing]
    S -- "exit 3: a recorded head is not its tip" --> H[issue line, Needs you, start nothing]
    S -- "exit 1, 2, or denied" --> H
    S -- "start #PR branch sha" --> A2[Mode babysit wait on printed head, foreground in a drive pass]
    A2 -- GREEN --> A4[Auto-merge with Head pin = recorded headSha]
    A2 -- GREEN --> L[run log: babysit GREEN at sha, walk moves up]
  end
  M[Auto-merge exit 0 Rebases] -. no call; its own wait on the next PR .-> A2
```

Batch gate step 4 after the change: record the pushed heads. A stack with open PRs above the batch then runs Rebases, whose babysitting step makes the stack's only start. A stack with none starts directly at its lowest pushed PR. Mode `babysit` FIXED with PRs above runs Rebases and restarts its wait through the same step.

## Acceptance criteria

- [ ] (respec 2) `tests/acceptance/test_babysit_start.py`, `direct` with `babysit` true, a stack of two or more rebased children, each with its recorded head equal to its tip: the script prints exactly one start, naming the lowest child's PR and tip. A test fails if it starts at a higher child, prints more than one start, or prints a skip. A single-child case starts at that child.
- [ ] (respec 2) `update-push` and `fixed`, with `babysit` true and every listed head recorded: the script starts at the first listed entry (the pushed or FIXED PR), not at a child. A case where the walk list holds only that first entry also starts. A test fails if either caller skips, or starts at a rebased child.
- [ ] (respec 2) Head check on every entry: on the start path, a walk list where any one entry's recorded head is absent or differs from its tip exits with the head-mismatch code. Stdout has no start line and names that PR and both values. Cases put the stale entry first and in a higher position. A test fails if the script checks only the first entry, which is how a start formed before Rebases recorded the children's tips would pass.
- [ ] (respec 2) With `babysit` false, `update-push` and `direct` print a skip and no start, and `fixed` still starts. A test fails if either automatic caller gets a start or if `fixed` is skipped.
- [ ] (respec 2) Read order: a skip reads neither the graph nor the checkpoint. Cases: `babysit` false with a listed branch that has no graph row, and with no `TASK-GRAPH.md` at all, each exit 0 with the skip; `direct` with an `--in-flight` PR and a missing graph row does the same. The same missing row on the start path exits with the read-failure code and no stdout line. A test fails if a skip case exits non-zero or a start-path case prints a line.
- [ ] (respec 2) `direct` given an `--in-flight` PR prints a skip naming it; a test fails if a start is printed.
- [ ] (respec 2) Usage errors exit with the usage code before any file is read: an unknown caller (the Auto-merge caller's absent name among them), no entry, a malformed entry or sha, a repeated branch, and `--in-flight` with a caller other than `direct`. A read failure (no `REPO.md`, a `babysit` value other than `true`/`false`) exits with the read-failure code and prints no stdout line. Each exit has a case that fails if a start is printed.
- [ ] (respec 1) `tests/acceptance/test_allow_coverage.py` passes with the new prompt call to the script. It fails if `allow.sh` gives the call no rule.
- [ ] (respec 2) `commands/manage.md` Rebases has the update-push, FIXED, and direct callers call the script after the step's last tip record, on the script path and on the rebase agent path, passing children only up to the first that was not rebased. The Auto-merge and base-behind callers make no call. The caller names match the caller table. A start begins Mode `babysit`'s wait at the printed PR on the printed head, through the same call Mode `babysit` uses (foreground `checks-evidence.sh` in a pass run with `CODE_FACTORY_DRIVE_PASS=1`). Its GREEN merges only through Auto-merge, pinned per Head pin. Each non-zero exit and a denied call start nothing and reach the owner as Scope states.
- [ ] (respec 2) Scenario: an owner answer has the rebase agent rebase a two-PR milestone stack, `babysit` true, in a drive pass. The tips are recorded. The corrected prose has the manager call the script as `direct` with both children and start one foreground walk at the lower PR on its recorded head. If the agent aborted the lower PR, the prose makes no call.
- [ ] (respec 2) Scenario: a tech-lead update push in a drive pass moves a branch that has open PRs above the batch. The corrected Batch gate step 4, on both the no-blockers and non-fast-forward paths, makes no start of its own for that stack. Rebases runs and its step calls the script as `update-push` with the pushed PRs first and the rebased children after, so the one walk judges each rebased PR at the head Rebases recorded. Mode `babysit` FIXED with PRs above it runs Rebases and restarts its wait only through the script's `start`.
- [ ] (respec 1) Every statement of when babysitting starts, or of what follows a Rebases exit 0, agrees with the caller table across `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md`. These are the sites Scope lists, plus any the implementer's own search finds. The `docs/guide.md` PR row names the new script.
- [ ] No INVARIANTS.md regressions

## Open questions

- owner: this ticket restarts babysitting only after a Rebases push. A PR declined `checks-pending`/`checks-failed` that is never rebased, or whose walk ended at exit 124, is still never re-checked. Should reconcile reconsider `in_review` milestone PRs with green checks (a design change to the open-PR pass's `milestone=none` rule), as a follow-up?

## Re-spec 1 - 2026-11-27

- Underspecified: the restart decision lived only in untested prose on a `high` ticket. The cause claimed that the Auto-merge caller leaves rebased PRs unconsidered, which is wrong at the base. Scope left the uncovered callers unnamed, missed several statements of when babysitting starts, and had no CHANGELOG entry.
- Changed: the decision moves into a new `scripts/babysit-start.sh` with acceptance tests, called from Rebases for every caller but base-behind, under a caller table. The real holes are named: a Rebases run no walk follows (the owner-directed rebase in the evidence) and Batch gate step 4's babysit-before-rebase order. Added the missing prose sites, the `allow.sh` base rule and its lists, the guide row, and CHANGELOG. Dropped the Chore budget bullet. Criteria state end states only. Depends on ENG-166 (same `docs/guide.md` PR row).
- Branch work: none exists; the ticket was never implemented.

## Re-spec 2 - 2026-11-27

- Underspecified: the `update-push` and `fixed` rows were fixed skips whose correctness rested on an untested prose order. Calling the script for callers that always skip would raise a denial handoff for nothing, and the CHANGELOG said nothing changes until `allow.sh` is re-run. The read order when a skip rule fires, the `--in-flight` scope, a partial rebase-agent abort, and the user-requested rebase were not stated.
- Changed: the script now decides the start for `update-push` and `fixed` too. It takes the whole walk list from Rebases' recorded tips and checks every entry's recorded head, so a start formed before Rebases, or with a stale head, cannot pass, and tests cover it. Batch gate step 4 makes no start of its own for a stack whose push runs Rebases, and FIXED restarts through the script. Auto-merge makes no call, so every denial is a needed start. Skips are decided before the graph is read, with test rows for it. `--in-flight` and the children passed after an abort are defined, the user-requested rebase is `direct`, and the CHANGELOG and `upgrade.md` cost wording are fixed.
- Branch work: none exists; the ticket was never implemented.

## Rework 1 - 2026-11-28 (review, text)

Findings: `commands/manage.md:250-252` and `scripts/pass-context.sh:15-17` say every Rebases step ends in its babysitting step, but the Babysitting step makes no call for the Auto-merge and base-behind callers.

### Required fixes

- [ ] (text) `commands/manage.md`: replace `(each routes a push, a babysitter FIXED, a merge whose open PRs are not yet rebased, a standalone PR behind the base, or a rebase an owner answer or the user directs, and ends in its babysitting step)` with `(each routes a push, a babysitter FIXED, a merge whose open PRs are not yet rebased, a standalone PR behind the base, or a rebase an owner answer or the user directs; the push, FIXED, and directed ones end in its babysitting step)`.
- [ ] (text) `scripts/pass-context.sh` header: replace `(each one routes a push, a babysitter FIXED, a merge, a standalone PR behind the base, or a rebase an owner answer or the user directs, and ends in its babysitting step)` with `(each one routes a push, a babysitter FIXED, a merge, a standalone PR behind the base, or a rebase an owner answer or the user directs; the push, FIXED, and directed ones end in its babysitting step)`. Keep the `#   ` comment wrapping (about 100 columns).
