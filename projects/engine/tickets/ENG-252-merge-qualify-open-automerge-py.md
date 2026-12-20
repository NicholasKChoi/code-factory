# ENG-252: Add merge.sh qualify and merge.sh open (scripts/automerge.py) to decide Auto-merge qualification

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M6
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/merge.sh`, `scripts/automerge.py`, and `commands/manage.md` Auto-merge are the gate's code: the new commands only decide and print, and never call `gh pr ready` or `gh pr merge`); Rules agree across agents (`commands/manage.md` Auto-merge restates rules other sections and `declines.py` cite); Plugin paths stay portable (the new manage.md prose calls the script as `${CLAUDE_PLUGIN_ROOT}/scripts/merge.sh`)
- **Unverified assumptions**: `gh pr view <pr> --json body` returns the PR body as one string in `.body` (tests use a stub `gh`); `stale-body.sh check` exits 3 exactly when a checked PR still has an open item and 0 otherwise (read from its header; its `gh` reads are stubbed); the PR body's `## Merge risk` first line is `**<low|medium|high>** - ...` as the tech-lead agent's PR body template writes it (a body edited by hand may differ, which the `risk` class covers)
- **LOC estimate**: 280 (new `scripts/automerge.py` ~240: qualify, open, REPO.md reads, merge-risk and stack reads; `scripts/merge.sh` dispatch, usage, header ~40; manage.md edits and tests excluded)
- **Depends on**: ENG-246
- **On merge**: none
- **Source**: design M6 Contracts (`merge.sh qualify` and `merge.sh open`) and Behavior rules, M6 plan outline D1 and DQ4; M6.3, M6.5

## Context

Auto-merge's qualification list, class order, head pin, and repeat rule exist only as prose in `commands/manage.md` Auto-merge, which every caller re-reads and re-applies by hand (10.4 KB), so a mis-applied class order or pin means a wrong merge decision. This ticket moves the decision into `scripts/automerge.py`, run as `merge.sh qualify` and `merge.sh open`, so the manager passes its judgment inputs and acts on one exit. It builds on `state.py` from ENG-246 (end state: `graph`, `deps`, `checkpoint`, `recorded_head`, `StateError`).

## Scope

New `scripts/automerge.py` (a new file; stdlib only, module docstring states the contract as `scripts/declines.py` does; never run directly), dispatched from `scripts/merge.sh` as two new subcommands. It imports `state`, `declines`, and `next` (for `max_merge_risk`, as `merge.sh run` already imports `next`) from the scripts directory.

`merge.sh qualify <host/owner/repo> <pr> <project-dir> <caller> <log> <gate> <checks>` (the `merge.sh` header and `usage()` gain both subcommands and their argument checks):

- Validates arguments before any `gh` call or write: `<caller>` is `batch | babysit | open-pr`; `<gate>` is `pass | fail`; `<checks>` is `none` or `<exit>:<line>` with an integer exit; repo, pr, and project dir as the existing subcommands check them. A usage error, an unreadable `checkpoint.json` (`state.StateError`), an unreadable `TASK-GRAPH.md` (`mdtable.TableError`), or an unreadable REPO.md `autoMerge.maxMergeRisk` is exit 2 with nothing on stdout.
- REPO.md (`<project-dir>/../../REPO.md`): `autoMerge.maxMergeRisk` (reuse `next.max_merge_risk`; empty or absent is exit 4 with no output and no `gh` call) and `autoMerge.requireChecks` (absent reads as true). With `requireChecks` true `<checks>` must be `<exit>:<line>` and with it false must be `none`; a mismatch is exit 2.
- Evaluates the classes in the Decline line order, lazily, stopping at the first unmet one (so `stale-body.sh check`, which logs and may PATCH, runs only after `risk` and `gate` hold):
  1. `risk`: the merge risk is read from `gh pr view <pr> --repo <repo> --json body`: the bold word on the first non-empty line under the `## Merge risk` heading (the tech-lead agent's PR body template writes). Unmet when the word is above `maxMergeRisk` (low < medium < high). A failed read, a missing section, or a word that is not low, medium, or high is unmet with detail `merge risk unreadable`. The ticket's own risk tier is never read.
  2. `gate`: unmet when `<gate>` is `fail`.
  3. `stale-body`: runs `stale-body.sh check <repo> <project-dir> <log> <pr>`; exit 3 is unmet; any other non-zero exit, or a call that cannot run, is class `gate` with the script's message as detail (design Behavior rules).
  4. `stack`: the graph rows whose `pr` cell is `<pr>` (state.graph); their dependencies (state.deps) that are not themselves rows with that same `pr`; unmet while any such dependency row has a non-empty `pr` and a status other than `integrated`. A dependency row without a PR and a dependency with no row are ignored. Source of this rule: the M6 plan's DQ4, accepted and now in the design.
  5. The pin, then `no-head`: for `open-pr` with `requireChecks` true, the SHA after `qualified at` in `<line>` (taken only from `<line>`, the checks call that qualified the PR); otherwise `state.recorded_head` for the PR. The class is unmet when no pin can be read (no recorded head; or, for `open-pr` with checks, an exit 0 whose line has no `qualified at <sha>`), and also when `<checks>` carries exit 1 with a line naming `no current head`.
  6. `checks-pending` and `checks-failed`, from `<checks>`: exit 124 is `checks-pending`; exit 5 (the `autoMerge.requiredChecks` config exit) and any other non-zero exit are `checks-failed`; exit 0 and `none` hold. The detail of each is `<line>`. The manager still files the config handoff for exit 5 (prose, unchanged).
- Exit 0 prints `qualified #<pr> <pin>` (the pin is never empty). Exit 3 means a class is unmet: it prints exactly what `merge.sh decline <project-dir> <pr> <class> <detail> <head>` would print for the first unmet class (`<head>` the recorded head when one is recorded, never the pin), and prints nothing when the repeat rule (`declines.prints` over `declines.latest`) holds the line back; the exit stays 3 either way. The decline line's detail rule (a detail ending in ` head <hex>` is dropped with the `issue:` line) applies to `qualify` the same way. `merge.sh decline` keeps its behavior and stays the call for the `merge-failed` class.
- Writes nothing but what `stale-body.sh check` writes; it never calls `gh pr ready` or `gh pr merge`.

`merge.sh open <project-dir>`: prints one `open #<pr> <decline line>` line per PR whose latest decline (`declines.latest` over every PR number found in a `needs-you: #<n> not auto-merged:` line of `<project-dir>/reports/run-*.md`) is open under the Final summary rule: no task row with that `pr` is `integrated`, and no later `resolved: PR #<n> <file> (merged)` or `(closed)` line exists (`declines.latest` already clears the latter). `<decline line>` is that latest line as logged, without its time prefix. Order is by PR number ascending. Exit 0 (also for none open); exit 2 for a usage error or an unreadable state file. It reads no `gh`. `checkpoint.json` `openPRs` is not consulted.

`commands/manage.md`, Auto-merge section only (other sections that cite it by its labels are other tickets'): the qualification list, **Head pin**, the class list under **Decline line**, and the repeat rule become one `merge.sh qualify` call with its arguments and a short table of its exits (0 pin; 3 line to log, or nothing printed; 4 nothing qualifies; 2 `issue:` and no retry), plus pointers to the `automerge.py` and `merge.sh` headers as the contract. Keep unchanged in substance: the `merge.sh run` call and exit routing, **Failed merge**, the never-open rule of decline lines, the title-badge sentence, the "does not qualify keeps its state" paragraph, and the permission-denial paragraph (extended to name `qualify` and `open` denials as the same `merge.sh` denial). Keep the bold labels **Head pin**, **Decline line**, **Failed merge**, and the words "repeat rule", because other sections cite them. The Final summary text and Batch gate step 5, babysit, and Open-PR pass wording that calls Auto-merge belong to the follow-up ticket for those sections; this ticket does not edit them, and each statement they hold stays true because the rules did not change.

Docs and comments made untrue (searched in the agent, command, pipeline, reference, and docs directories, the top-level readme, and the scripts): only the `merge.sh` header (usage list, and its first lines saying the manager judges every condition) and `commands/manage.md` Auto-merge. `scripts/declines.py` docstring cites "manage.md, Auto-merge, Decline line", which stays a valid anchor. No other file restates the qualification list.

Tests: new `tests/acceptance/test_automerge.py` on `ScratchCase` (exemplar `tests/acceptance/test_lock.py`; `tests/acceptance/test_merge.py` is the nearest for `merge.sh` calls, and its `MergeDeclineTest` shows run logs), with `gh` stubbed (`stub_gh` prints one fixed output, so give it a stub that answers by subcommand, kept in the test file), a task graph with rows, and a run log. Existing tests that pin the `merge.sh` usage text or subcommand list (example: the `usage:` assertion in `test_merge.py`) get the new expected value; every other existing test keeps its assertions. `merge.sh run`, `decline`, and `refresh` change no behavior.

No new allow rule: `automerge.py` runs only through `merge.sh`, covered by the `--with-merge` rule; the new prose calls satisfy `test_allow_coverage.py` through it. No migration, no `stateVersion` bump: no state format changes.

**Out of scope:** Batch gate step 5, babysit On GREEN, Open-PR pass, and Final summary prose (the follow-up ticket); `merge.sh run`, `decline`, `refresh`; `checks-evidence.sh`, `ci-wait.sh`, and `stale-body.sh` themselves; `reconcile.py` and any call to it after a merge; the `gate` judgment (stays the manager's).

## Diagrams

```mermaid
flowchart LR
  M[manager] -->|"caller, gate, checks"| Q[merge.sh qualify]
  Q --> A[automerge.py]
  A -->|"REPO.md: maxMergeRisk, requireChecks"| R[(REPO.md)]
  A -->|"gh pr view --json body"| G[gh]
  A -->|"stale-body.sh check"| S[stale-body.sh]
  A -->|"rows, checkpoint.json via state.py"| T[(TASK-GRAPH.md, checkpoint.json)]
  A -->|"latest decline, repeat rule"| L[(reports/run-*.md)]
  A -->|"exit 0 qualified / 3 decline line / 4 / 2"| M
```

## Acceptance criteria

- [ ] With `maxMergeRisk` empty `qualify` exits 4 with no stdout and makes no `gh` call; a usage error (bad caller, gate, `<checks>`, a `<checks>` of `none` while `requireChecks` is true or an exit form while it is false) and an unreadable checkpoint, graph, or `maxMergeRisk` value exit 2 with no stdout and no `gh` call.
- [ ] A PR whose body's merge risk is at or below `maxMergeRisk`, gate `pass`, with no stale-body item, no unmerged dependency, a pin, and passing checks exits 0 printing `qualified #<pr> <pin>`. A test with a merge risk above the maximum fails if the ticket's risk tier or any other word in the body is read instead; a missing `## Merge risk` section, an unreadable `gh` read, and a word other than low, medium, or high each exit 3 with class `risk` and the `merge risk unreadable` detail.
- [ ] Class order: for each pair of simultaneously unmet adjacent classes in the Decline line order, both orders of the pair are exercised (set up so that only the earlier class could win), and the printed class is the earlier one; a test fails if the classes are checked in another order. Each class (`risk`, `gate`, `stale-body`, `stack`, `no-head`, `checks-pending`, `checks-failed`) has a case where it is the only unmet one and the exit 3 line carries it.
- [ ] `stale-body.sh check` runs only when `risk` and `gate` hold (a test with `risk` unmet sees no `stale-body.sh check` side effect in the log); exit 3 from it gives class `stale-body`; any other failure of it gives class `gate` with its message as detail.
- [ ] `stack` is unmet while a dependency row that has a `pr` is not `integrated`, holds when every such dependency is `integrated`, ignores a dependency row with no `pr` and a dependency id with no row, and does not count a dependency that shares the PR's own `pr` cell; a test fails if a dependency with no PR blocks, or if a dependency in `in_review` with a PR passes.
- [ ] Pin: for `open-pr` with `requireChecks` true the pin is the SHA after `qualified at` in `<line>` even when a different head is recorded in `checkpoint.json`; for `batch` and `babysit`, and for `open-pr` with `requireChecks` false, it is the recorded head even when `<line>` names another SHA after `qualified at`. An absent recorded head, or an `open-pr` exit 0 line without a `qualified at <sha>`, is class `no-head`; so is `<checks>` exit 1 with a `no current head` line, while exit 1 with another line is `checks-failed`.
- [ ] `<checks>` exit 124 is `checks-pending`; exit 5 and an arbitrary other non-zero exit are `checks-failed`; each carries `<line>` as the detail, and the pin is not read as passing evidence from any of them.
- [ ] Exit 3 prints exactly the line `merge.sh decline` prints for the same class, detail, and recorded head (a test calls both and compares), prints nothing when the repeat rule holds it back (same class at the same head for a headed class, same class for `stack`, `no-head`, and `checks-pending`), and prints again for a headed class at a new head, for a different latest class, and after a later `resolved: PR #<n> ... (merged)` line; the exit is 3 in all of these. A test fails if the repeat check is skipped or compares the pin instead of the recorded head.
- [ ] `qualify` never runs `gh pr ready` or `gh pr merge` (the stub `gh` records its calls and the test asserts none), and writes no file other than what the stubbed `stale-body.sh check` path writes; a repeat call at unchanged state gives the same output.
- [ ] `open` prints one `open #<pr> <decline line>` per PR whose latest decline is not followed by a `resolved:` merged or closed line and whose graph row is not `integrated`; it prints nothing for a PR with a later `resolved:` line, for a PR whose row is `integrated` while the log holds only the decline line, and for a PR with no decline line; a PR reopened (decline line later than its `(closed)` line) is listed; lines come by ascending PR number; `openPRs` in `checkpoint.json` changes nothing. A test fails if a PR whose row is `integrated` is listed. Exit 0 for none, exit 2 for an unreadable graph.
- [ ] `merge.sh run`, `decline`, and `refresh` behave as before: the existing `test_merge.py` cases for them pass with no assertion edited apart from a usage-text assertion that pins the subcommand list.
- [ ] `commands/manage.md` Auto-merge calls `merge.sh qualify` once per PR with its arguments (alone in its own call, per Plugin script calls) and an exit table, no longer restates the class list, Head pin sources, or repeat rule as its own rule, keeps `merge.sh run` routing, **Failed merge**, and the denial paragraph, and is at least 5,000 bytes smaller than at the base (the implementer reports before and after byte counts of the section from its heading to the next `###`). Another section's reference to Auto-merge's Head pin or Decline line still resolves to a labelled passage. `test_load_budget.py` and `test_allow_coverage.py` pass.
- [ ] The `merge.sh` header and `usage()` list `qualify` and `open`; the header states each argument and exit as above.
- [ ] No INVARIANTS.md regressions

## Open questions

none
