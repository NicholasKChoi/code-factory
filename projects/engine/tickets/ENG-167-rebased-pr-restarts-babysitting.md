# ENG-167: Restart babysitting on each PR a Rebases push moves

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 150 (new `scripts/babysit-start.sh`, about 90 lines of bash with a short python read of `TASK-GRAPH.md` and `checkpoint.json`; one rule in `scripts/allow.sh`; prose in `commands/manage.md` Rebases, Batch gate step 4, Mode `babysit`, Mode `drive`, and the allow lists of `commands/init.md` and `commands/upgrade.md`; tests excluded)
- **Depends on**: ENG-166
- **On merge**: none
- **Source**: BACKLOG.md item "A milestone PR whose CI finishes after a rebase is never considered for Auto-merge again"

## Context

`commands/manage.md` Rebases records each rebased child's new `headSha` and then starts nothing. A Rebases run that no babysit walk or Auto-merge wait follows therefore leaves the rebased PRs with nothing to wait on their checks and merge them on GREEN. The open-PR pass takes only `milestone=none` rows, so a rebased milestone PR sits as a draft until a hand-run babysit. The fix moves the decision of whether, and where, to restart babysitting into a script that Rebases calls, so the decision has tests.

### Cause (from the RCA)

Not an RCA; traced here. `commands/manage.md` `### Rebases` names four callers (tech-lead update push, babysitter FIXED, Auto-merge exit 0, base-behind) and ends each path after "Record each `pushed <child> <sha> from <old>` line's `<sha>` ... before any launch" and "Record each tip the agent reports as its PR's `headSha`". Three of those callers already have a walk or wait that reaches the children: the Auto-merge exit 0 bullet "wait[s] on the next PR's checks before merging it", Mode `babysit` GREEN moves "to the next PR up the stack", and a FIXED verdict restarts the wait on the same PR and then walks up. The holes are:
- a Rebases run outside those callers, such as the rebase agent launched on an owner's answer, which no walk follows;
- Batch gate step 4, which starts babysitting before it rebases the open PRs above the batch ("start babysitting ... When an update push moved a branch that has open PRs above it outside the batch, rebase them"). In a pass run with `CODE_FACTORY_DRIVE_PASS=1` the walk runs in the foreground, so it reaches those children before they are rebased, and nothing waits on their new heads.

`### Open-PR pass` ("Candidates are the graph rows with `milestone=none`") never picks up a milestone row afterwards. No test caught this because the decision lives only in prose that no test runs.

### Evidence

Run logs of the project: `reports/run-20261125-1904.md` (#211 declined `checks-failed`, no checks reported) and `reports/run-20261125-2100.md` (#211 `DIRTY`, no checks); `reports/run-20261125-2238.md` (on owner answer Q159 the rebase agent rebased #211 and #212, pushed `9453b68` / `bfb8934`, "headSha recorded", and nothing started); `reports/run-20261125-2239.md` (#211 and #212 drafts, checks pending); `reports/run-20261127-1428.md` and `reports/run-20261127-150254.md` (both still open drafts; chores held by the chore budget); and `reports/run-20261127-165109.md`, where a hand-run `babysit #211, #212` reached GREEN and merged #211.

### Ruled out

- A bug in `scripts/rebase.sh` or `scripts/merge.sh`. Both do what their headers state; the missing step belongs to the manager.
- The base-behind caller (`run` step 0.5, Behind PRs). It takes only `milestone=none` rows, which the open-PR pass re-checks.
- The Auto-merge decline repeat rule, which is unrelated.

A milestone PR that falls behind the base has no automatic rebase at all (Behind PRs takes only `milestone=none`), which is why the owner was asked (Q159). That is a separate gap, out of scope here.

Docs: `commands/manage.md` Rebases; `commands/manage.md` Mode `babysit`; `docs/guide.md` PR row of the component table

## Scope

- **New `scripts/babysit-start.sh`**. It decides whether a Rebases run starts babysitting, and on which PR and head. Its header is the contract, in the shape of `scripts/rebase.sh` (usage, inputs, stdout lines, exit codes).
  - Usage: `babysit-start.sh <project-dir> <caller> [--in-flight <PR>]... <child>=<sha>...`. The children are bottom-up, as `rebase.sh` printed them in its `pushed` lines and then as the rebase agent reported its tips. Each child is listed once, with the last tip recorded for it.
  - `<caller>` is one of `update-push`, `fixed`, `merge`, `direct` (see the caller table below).
  - It reads `babysit` from `REPO.md` at `realpath <project-dir>/../..`, as `rebase.sh` does. It reads each child's PR from `<project-dir>/TASK-GRAPH.md` (the row whose `branch` is the child, via `graph.sh list`) and `openPRs.<PR>.headSha` from `<project-dir>/checkpoint.json`.
  - Decision, in this order:
    1. `babysit` false: skip.
    2. `update-push`, `fixed`, or `merge`: skip. The caller's own walk or wait reaches the children (table below).
    3. `direct` with an `--in-flight` PR given: skip. A walk on the stack is already in flight in this session.
    4. Otherwise, start once, at the lowest child (the first argument). Only a start reads the checkpoint, and it requires that child's recorded `openPRs.<PR>.headSha` to equal the `<sha>` given.
  - Stdout: one line. A start prints `start #<PR> <child> <sha>`. A skip prints `skip: <reason>`, where the reason names the rule that decided (babysit off, the caller's walk, or the in-flight PR). The implementer words each reason.
  - Exit codes:
    - 0: the line was printed.
    - 1: a read failed (no `REPO.md`, a `babysit` value other than `true` or `false`, an unreadable graph or checkpoint, or a child with no graph row or no PR), with a stderr message and no stdout line.
    - 2: a usage error (unknown caller, no child, a malformed `<child>=<sha>`, a sha that is not 7 to 40 hex digits, or a repeated child), reported before any file is read.
    - 3: on a start, the lowest child's recorded head is absent or differs from the given sha. Stdout names the PR and both values, and has no `start` line.
- **New `tests/acceptance/test_babysit_start.py`**, on `tests/acceptance/fixture.py`, following `tests/acceptance/test_lock.py` (table cases over one script's exit codes). The cases are the Acceptance criteria below.
- **`scripts/allow.sh`**: add `babysit-start.sh` to the base group (always allowed; it reads state and writes nothing), and add it to the header's list of always-allowed scripts. Update every list that names the base group's scripts:
  - `commands/init.md` (Rule groups, base);
  - `commands/upgrade.md` Permissions check: the "Always look up" list, the "none for ..." flag list, and the "What each missing rule costs" sentences.
  - `tests/acceptance/test_allow_coverage.py` then checks the new prompt call. No other test pins the rule list (searched `tests/acceptance/test_allow.py`; its counts are of network hosts).
- **`commands/manage.md` `### Rebases`**:
  - Add one step for every caller except base-behind. It runs after the step's last record of tips: the script's `pushed` lines on every exit, then the tips the rebase agent reports when one was launched. With at least one child recorded, call `babysit-start.sh` with the caller and those children. A Rebases run that is not one of the listed callers, such as one an owner answer asks for, is the `direct` caller. In a session that is not a drive pass, pass `--in-flight` for each PR of the stack whose babysitting started in this session and has not returned its verdict; that is the same notion as open-PR pass step 2 and `run` step 0.5. A drive pass has no walk in flight while Rebases runs, so it passes none.
  - By exit:
    - 0 with `start`: start Mode `babysit` at the printed PR, on the printed head, as the same call Mode `babysit` uses for every start. In a pass run with `CODE_FACTORY_DRIVE_PASS=1` that is the foreground `checks-evidence.sh` call, never a background command. The walk moves up the stack from there. On GREEN it merges only through Auto-merge, under its conditions and Head pin (the recorded `headSha`, which the script checked against the rebased tip).
    - 0 with `skip`: start nothing.
    - 1 or 3: log an `issue:` line with the output, start nothing, and list the PR under Needs you (a handoff item in a drive pass).
    - 2: the same as 1.
    - A denied call: handle it per Plugin script calls, Denied call (handoff naming `allow.sh`), and start nothing.
  - Edit the sentences this makes untrue: the exit 0 bullet "every child is rebased and pushed; launch no agent, except on the Auto-merge path" now also says that the babysitting step follows. The caller list gains the `direct` case.
- **Caller table**. This is the contract the script's decision and the prose follow:

  | Rebases caller | `<caller>` | Result | Why |
  |---|---|---|---|
  | tech-lead update push (Batch gate step 4, no-blockers and non-fast-forward paths) | `update-push` | skip | Step 4 starts its walk at the lowest PR the run pushed, below every rebased child, and the walk moves up the stack. This holds only once step 4 runs Rebases before it starts babysitting (next bullet). |
  | babysitter FIXED on a PR with open PRs above it | `fixed` | skip | The walk on the FIXED PR starts its wait again after Rebases, then moves up to the children at their recorded heads. |
  | Auto-merge exit 0, by `rebase.sh` or by the rebase agent | `merge` | skip | The Auto-merge exit 0 bullet already waits on the next PR's checks before merging it. Under babysit GREEN, the walk moves to the next PR up. |
  | any other Rebases run, such as one an owner answer directs | `direct` | start at the lowest child, unless a walk on the stack is in flight | Nothing else waits on the rebased PRs. |
  | base-behind (`run` step 0.5) | not called | none | It covers only `milestone=none` rows, which the open-PR pass re-checks. |

- **`commands/manage.md` Batch gate step 4**: on both the no-blockers path and the non-fast-forward path, rebase the open PRs above the batch (Rebases) before starting babysitting. The walk then reaches each rebased child at the head Rebases recorded. Today the text starts babysitting first, then rebases.
- **`commands/manage.md` Mode `babysit` FIXED bullet**: when open PRs are above the FIXED PR, the Rebases step runs before the wait starts again.
- **`commands/manage.md`, other statements of when babysitting starts** (all found by the search below). Edit each one the change makes untrue:
  - Mode `drive` intro: "start babysitting (below) for each batch that opens or updates PRs";
  - Mode `babysit` intro, which lists the starts of the CI wait as "the first, each restart after a babysitter verdict, and the restart from an update push"; it gains the Rebases start;
  - Mode `babysit` ESCALATE bullet, "restart babysitting from that push", which stays true and needs a check only;
  - the Auto-merge exit 0 bullet, "wait on the next PR's checks", which stays true for the `merge` caller and needs a check only;
  - open-PR pass step 2, "Skip in-flight babysitting": a walk the Rebases step started in a single session is now one more in-flight case. That step and `run` step 0.5 already skip "a PR whose babysitting started in this session", so they need a check only.
- **`scripts/pass-context.sh` header and the matching `commands/manage.md` sentence** "Never check ... at a Rebases step". I confirmed both at the base: they stay true. The restart belongs to the Rebases step, so no check sits between Rebases and the restart. A babysitter launch inside the restarted walk takes the existing `babysit` unit. Edit them only if the new Rebases text makes their list of what a Rebases step routes untrue.
- **`docs/guide.md` component table, `PR` row**: add `babysit-start.sh` to the scripts column. Read the row at ENG-166's end state, which may reword the row's `pr.sh` description.
- **`CHANGELOG.md` `## Unreleased`**: one entry covering:
  - the restart, and which Rebases runs start it;
  - the new Batch gate step 4 order;
  - the new script and its exits;
  - that owners re-run `allow.sh` to get its rule. Until then the call is denied and nothing starts, as today.
- **Searches done**:
  - `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md` for statements of when babysitting starts and for "launch no agent". The sites are those listed above. `agents/`, `pipelines/`, `references/`, and `README.md` hold none: `agents/tech-lead.md` mentions rebases moving `origin/<branch>` but nothing about babysitting starts.
  - `tests/` for tests of this behavior: only `tests/acceptance/test_checks_evidence.py` and `tests/acceptance/test_pass_context.py` mention babysit, and neither tests a babysitting start, so existing tests keep their assertions. No test asserts prompt wording (CLAUDE.md).
- `agents/rebase.md` is out of scope (ENG-166 changes it).

**Out of scope:**
- Letting the open-PR pass take milestone rows: a design change to its rule that it never auto-merges a milestone PR.
- A PR declined `checks-pending` or `checks-failed` that is never rebased, or a walk that ends at exit 124 or a denied call. Each is still re-checked only by a later gate or a hand-run babysit (Open questions).
- An automatic rebase of a milestone PR that fell behind the base.
- The `scripts/run-pass.py` chore budget count, and the Chore budget bullet in `commands/manage.md` Graph. It counts only rows "whose PR does not qualify for Auto-merge", so nothing in it becomes untrue.
- `babysit: false` behavior: the owner chose no automatic babysitting.

## Diagrams

The change crosses components (manager prose, the new script, Mode `babysit`, Auto-merge) and changes the Rebases step of the PR control loop.

```mermaid
flowchart LR
  subgraph read
    R1[rebase.sh pushed lines] --> R3[children bottom-up with tips]
    R2[rebase agent reported tips] --> R3
  end
  subgraph record
    R3 --> C1[openPRs headSha per child]
  end
  subgraph act
    C1 --> S{babysit-start.sh caller, in-flight, children}
    S -- "skip: babysit off / caller walk / in flight" --> N[start nothing]
    S -- "start #PR child sha" --> A2[Mode babysit wait on printed head, foreground in a drive pass]
    S -- "exit 1, 2, 3, or denied" --> H[issue line, Needs you, start nothing]
    A2 -- GREEN --> A4[Auto-merge with Head pin = recorded headSha]
    A2 -- GREEN --> L[run log: babysit GREEN at sha]
  end
```

Batch gate step 4 after the change: record pushed heads, then Rebases for the open PRs above the batch (records their tips), then babysitting starts at the lowest pushed PR and walks up.

## Acceptance criteria

- [ ] (respec 1) `tests/acceptance/test_babysit_start.py`, uncovered caller with `babysit` true, a stack of two or more rebased children, each with its recorded head equal to its tip: the script prints exactly one start, naming the lowest child's PR and that child's tip. A test fails if it starts at a higher child, prints more than one start, or prints a skip. A single-child case starts at that child.
- [ ] (respec 1) With `babysit` false, the script prints a skip and no start for every caller. A test fails if any caller gets a start.
- [ ] (respec 1) The callers whose walk or wait already reaches the children (tech-lead update push, babysitter FIXED, Auto-merge exit 0) each print a skip that names their walk, even with `babysit` true and recorded heads that match. One table row per caller; a test fails if any of them is moved to the start branch. The uncovered caller given an in-flight PR prints a skip naming it; a test fails if a second walk is started.
- [ ] (respec 1) Head pin: on a start, a lowest child whose recorded head is absent, or differs from its tip, exits with the head-mismatch code. Stdout has no start line and names both values. A test fails if a start is printed with a head that was not recorded. A mismatch on a higher child alone does not block the start.
- [ ] (respec 1) Usage errors (unknown caller, no child, a malformed child argument or sha, a repeated child) exit with the usage code before any file is read. A read failure (no `REPO.md`, a `babysit` value other than `true`/`false`, a child with no graph row or no PR) exits with the read-failure code and prints no stdout line. Each exit has a case that fails if a start is printed.
- [ ] (respec 1) `tests/acceptance/test_allow_coverage.py` passes with the new prompt call to the script. It fails if `allow.sh` gives the call no rule.
- [ ] (respec 1) `commands/manage.md` Rebases has every caller but base-behind call the script after the step's last tip record, on the script path and on the rebase agent path. The caller names match the caller table. A start begins Mode `babysit`'s wait at the printed PR on the printed head, through the same call Mode `babysit` uses (foreground `checks-evidence.sh` in a pass run with `CODE_FACTORY_DRIVE_PASS=1`). Its GREEN merges only through Auto-merge, pinned per Head pin. Each non-zero exit and a denied call start nothing and reach the owner as stated in Scope.
- [ ] (respec 1) Scenario: an owner answer has the rebase agent rebase a two-PR milestone stack, `babysit` true, in a drive pass. The tips are recorded. The corrected prose has the manager call the script as the uncovered caller and start one foreground walk at the lower PR on its recorded head.
- [ ] (respec 1) Scenario: a tech-lead update push in a drive pass moves a branch that has open PRs above the batch. The corrected Batch gate step 4 rebases those PRs before babysitting starts, on both the no-blockers path and the non-fast-forward path, so the walk judges each rebased PR at the head Rebases recorded. Mode `babysit` FIXED runs Rebases before restarting its wait.
- [ ] (respec 1) Every statement of when babysitting starts, or of what follows a Rebases exit 0, agrees with the caller table across `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md`. These are the sites Scope lists, plus any the implementer's own search finds. The `docs/guide.md` PR row names the new script.
- [ ] (respec 1) `CHANGELOG.md` `## Unreleased` has an entry for the restart, the Batch gate order, the new script, and the `allow.sh` re-run.
- [ ] No INVARIANTS.md regressions

## Open questions

- owner: this ticket restarts babysitting only after a Rebases push. A PR declined `checks-pending`/`checks-failed` that is never rebased, or whose walk ended at exit 124, is still never re-checked. Should reconcile reconsider `in_review` milestone PRs with green checks (a design change to the open-PR pass's `milestone=none` rule), as a follow-up?

## Re-spec 1 - 2026-11-27

- Underspecified: the restart decision lived only in untested prose on a `high` ticket. The cause claimed that the Auto-merge caller leaves rebased PRs unconsidered, which is wrong at the base. Scope left the uncovered callers unnamed, missed several statements of when babysitting starts, and had no CHANGELOG entry.
- Changed: the decision moves into a new `scripts/babysit-start.sh` with acceptance tests, called from Rebases for every caller but base-behind, under a caller table. The real holes are named: a Rebases run no walk follows (the owner-directed rebase in the evidence) and Batch gate step 4's babysit-before-rebase order. Added the missing prose sites, the `allow.sh` base rule and its lists, the guide row, and CHANGELOG. Dropped the Chore budget bullet. Criteria state end states only. Depends on ENG-166 (same `docs/guide.md` PR row).
- Branch work: none exists; the ticket was never implemented.
