# manage.md: The Batch gate, Auto-merge, Rebases, and Mode babysit

Part of the manager prompt, `${CLAUDE_PLUGIN_ROOT}/commands/manage.md`, which the manager reads first (its Reference files section says when to read this file). Its sections, terms, and rules apply here, and a section named here without a file is one of manage.md's or of another reference file it lists.

## Batch gate

`scripts/gate.py` runs the gate; its header is the contract: step 1's syncs and membership
(`batch.py`, `batch-risk.py`, the skipped-trim rule), simplify's proof check and its one relaunch,
the suite's routes, the update re-check, tech-lead's verdict routes, the pushed-head records, Record
origin's tip, the stale-body calls, the stack start, and the Auto-merge queue. Start it once per gate,
for one group (all standalone tasks, `none`, or one milestone; Graph rules), alone in its own Bash
call:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gate.py" start "$PROJECT_DIR" <log> <host>/<repo> <group>
```

Then loop as Mode `babysit` does: do the one `action:` line, run its `then:` line with `<report>`,
`<exit>`, and `<line>` filled in, until an action that ends the gate. File each `needs-you:` line it
prints under Needs you (filed on the board when `questionBoard` is true; a handoff item in a drive
pass); the script has logged it. Every launch passes `FACTORY_DIR`, `PROJECT_DIR`, the report path,
and its `brief:` lines verbatim, on the model the action names.

| Action | You |
|--------|-----|
| `launch simplify <model> <report>` | one `code-factory:simplify`, the `brief:` lines as its members, each line carrying the member's `base=<lower branch>` when it has one |
| `launch suite <model> <sha> <report>` | one `code-factory:suite` on that top-of-stack SHA |
| `launch tech-lead <model> <report>` | one `code-factory:tech-lead`, the `brief:` lines as its batch, task-to-branch-to-base list, and risks |
| `continue tech-lead <report> <reason>` | resume that tech-lead with the unparsed-report message and the reason |
| `wait foreground <cmd>` | run it with a Bash tool timeout of 360000 ms |
| `qualify <cmd>` | Auto-merge: your gate judgment for `<gate>`, then its exit table, then the `then:` line |
| `rebases update-push <args>...` | Rebases with those caller words; its `babysit` action makes the stack's start; the gate ends |
| `babysit <PR>` | Mode `babysit`'s `start` call for that PR; the gate ends |
| `done` | the gate ends |

Exit 2 from `gate.py`, or a denied call, stops the gate: one `issue:` line with its stderr; every
candidate stays `tested` and nothing more is pushed. One tech-lead run per batch. Tech-lead is the only
agent that pushes a task's rework commits; the implementer commits locally, and the rework reaches its
open PR only through an update run. A task the suite sends to rework or re-spec goes on through Gate
order (Rework in place, Re-spec route) from the status the script set.

**Recorded PR head**: `checkpoint.json` `openPRs.<PR>.headSha` is the PR's head commit SHA, a
string; absent means unknown. `gate.py` (each pushed head), `babysit.py` (FIXED), `merge.py refresh`
(`run` step 0.5), and `rebases.py` (each rebased tip, and each the rebase agent reports) write it. `batch.py order` and `babysit.py start` fill an absent one from GitHub; never fill it for a
merged PR. The row's `branchTip` cannot stand in for it: simplify's new tips are recorded there before
any push.

**Stale PR body**: when tech-lead's `pr.py body` cannot rewrite a PR body, it saves the body or
reports it unsaved. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/stale-body.py"` keeps every record of
these; its header is the contract. Never delete such a file, PATCH a body, or write a `needs-you:`
or `resolved:` line yourself. `gate.py` makes the gate's calls (its entry check and each tech-lead
return); the others:

- **Auto-merge** considering a PR, babysit GREEN included: `merge.py qualify` runs
  `stale-body.py check` for that PR itself and maps its open items to classes (Auto-merge).
- **Final summary**, after the closing board check and before Needs you is built:
  `stale-body.py sweep "$PROJECT_DIR" <log>`, then `stale-body.py open "$PROJECT_DIR"` for the open
  lines Needs you lists.
- **Owner replaced a body** (said in a message or a board answer): `stale-body.py resolve
  "$PROJECT_DIR" <log> <n> replaced`.

A head-moved item clears only when the owner deletes its file (the next check or sweep resolves it)
or a later tech-lead update rewrites the body; the manager does not start one for this.

### Auto-merge

Three callers: the Batch gate's merge queue (the PRs that batch opened), babysit GREEN (Mode `babysit`'s
`qualify` action), and the open-PR pass (Mode: `drive`) before a drive's terminal `retro`, whose step 2
Mode `merge` also runs for the PRs `next.py` names. With `autoMerge.maxMergeRisk` empty,
the factory never merges or un-drafts.

For each PR, bottom-up, decide with one call, alone in its own Bash call (Plugin script calls):

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge.py" qualify <host>/<repo> <n> "$PROJECT_DIR" <caller> <log> <gate> <checks>`

The `scripts/merge.py` and `scripts/automerge.py` headers are the contract. `<caller>` is `batch`,
`babysit`, or `open-pr`; `<log>` the current run log. Its conditions, one class each, in order:

- `risk`: the merge risk tech-lead wrote in the PR body is at or below `maxMergeRisk`; the ticket's
  risk tier does not count.
- `gate`, your judgment, passed as `pass` or `fail`: every gate passed it (review, acceptance-test or
  a logged skip, suite, tech-lead with no blockers), and no human-stop or other `needs-you:` line is
  open on it (a stale-body line is open while `stale-body.py open` prints it; a decline line never
  is); `qualify` adds an unsaved body.
- the `stale-body` condition: no stale-body file is left after `stale-body.py check`, which the
  script runs (Stale PR body, Batch gate) once `risk` and `gate` hold.
- the `stack` condition: every PR below it in the stack is merged.
- the checks condition (`no-head`, `checks-pending`, `checks-failed`): with `requireChecks` true,
  `<checks>` is `<exit>:<line>` from the call that judged the PR's head: the wait `babysit.py` named (it
  fills `<checks>` itself), or the call `open-pr.py` prints (Open-PR pass). A caller with none this pass makes that call
  first; never pass a made-up value. With `requireChecks` false, it is `none`.

| exit | meaning | you |
|------|---------|-----|
| 0 | `qualified #<n> <pin>` | `merge.py run` at that pin (below) |
| 3 | not qualified | log each line it prints with your time prefix (none: log nothing) |
| 4 | `maxMergeRisk` empty | nothing qualifies; no decline line or handoff item |
| 2 | usage, REPO.md value, or state file | one `issue:` with its stderr; no decline line or retry |

**Head pin**: the pin `qualify` prints is the head the qualifying evidence judged: for the open-PR
pass with `requireChecks` true, the SHA after `qualified at` in its step 3 line; otherwise the
recorded `openPRs.<PR>.headSha` (Recorded PR head, Batch gate; filled when absent by babysit before
its first CI wait and by the open-PR pass before `qualify`). It stays the pin when a wait passed on
a newer head; GitHub then refuses the merge (a failed merge).

Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge.py" run <host>/<repo> <n> "$PROJECT_DIR" <method> <pin> <admin> '<trailer>'`
(`autoMerge.method` and `autoMerge.admin`; `<trailer>` the co-author trailer your commit attribution
gives, single-quoted with each `'` as `'\''`, `''` for none). Its header defines every step (mark
the draft ready, then merge at `<pin>`; no retry); never run them yourself. By its exit:

- 0 (`merged #<n> at <pin>`): log the merge, reconcile with the `run` step 0 call plus
  `--skip-rebase-above <n>` (act on its lines as step 0 does; exit 1 logs an `issue:` and the pass
  goes on), then rebase the open PRs above it (Rebases, the Auto-merge caller; its `--walk` outside
  the open-PR pass and Mode `merge` ends in a `babysit` action at the lowest child it rebased, which
  waits on that PR's checks before merging it at the `openPRs.<PR>.headSha` Rebases recorded).
- 3 (`declined #<n> merge-failed: <detail>`): a Failed merge (below); PRs above it fail the `stack`
  condition.
- 5 (`stopped #<n>: <why>`): the manager lock is lost or could not be checked (manage.md, Manager lock);
  no decline line.
- any other exit: an `issue:` line with its output, then as exit 3 with its first line as the detail.

Log an `issue:` line either script prints as is. A title without the `feat:`/`fix:`/`chore:`/`docs:`
badge still merges: the badge is a style rule, not a condition.

A PR that does not qualify keeps its state (a draft stays a draft, a ready PR stays ready); list it
under Needs you with the reason. A failed merge, or a `merge state` detail, leaves the PR ready and
open; do not re-draft it. A failed preparation or `mark ready` ran no merge.

**Failed merge**: `merge.py run` exit 3: do not run it again for the PR this call, with or without
`--admin`; move on as for a PR that does not qualify. A head after `head moved from` in the detail is
a diagnostic, never a pin or an `openPRs.<PR>.headSha`. Log it with
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge.py" decline "$PROJECT_DIR" <n> merge-failed '<detail>' <head>`
(`<head>` the recorded head, omitted when none), each printed line as for `qualify` exit 3; a
non-zero exit or denial: one `issue:`, no retry.

**Decline line**: `needs-you: #<n> not auto-merged: <class>[ <detail>][ head <head>]`. The
`automerge.py` header maps each `<checks>` exit to its class (124 `checks-pending`; 1 naming `no
current head` `no-head`; other non-zero, config exit 5 included, `checks-failed`). The repeat rule
(`declines.py`; `merge.py` decline) prints a line only for a new class, a new recorded head for
`risk`, `gate`, `stale-body`, and `checks-failed`, or after a later `resolved: PR #<n> <file>
(merged)` or `(closed)` line. Handoffs (Mode: `drive`) decides which become handoff items. Such a
line is never open: no caller reads it as a human-stop or open `needs-you:` line, and every later
consideration re-checks the conditions.

When the permission check denies `merge.py` (`qualify`, `open`, `run`, or `decline`) or
`checks-evidence.py`, stop merging (for babysit's call, end babysitting for the pass, Mode
`babysit`), log an `issue:`, and put under Needs you (a handoff item in a drive pass) the handoff
Plugin script calls, Denied call, gives for the denied script. Name the PRs that qualified. When the
tech-lead, rebase, babysitter, or debugger agent reports `pr.py` or `push.py` denied, the debug
pipeline's own `push.py` call is denied, or your own `rebases.py` call (Rebases) is denied, do the
same for that script.

### Rebases

When a branch under an open stack moves (a tech-lead update push, a babysitter FIXED push, a merge
by Auto-merge or one `run` step 0.2 discovers, also by hand on GitHub), the open PRs above it (the
children) are rebased bottom-up; when a PR of any milestone with no open PR above it falls behind or
conflicts with `baseBranch` (reconcile's Behind PRs), that one PR is rebased onto it.
`scripts/rebases.py` decides every step; its header is the contract (the children it finds, the
retarget, the base-behind checkout and own-commit check, the merge or fork form, its `rebase.py`
call and head record, the `(rebase)` rework, the `behind:` log line, and the babysitting step). Each
Rebases run (phase label `rebase #41-#43`) is one call, in the foreground with a Bash tool timeout of
600000 ms, with `--lean` added in a lean pass:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rebases.py" start "$PROJECT_DIR" <log> <host>/<repo> <caller> <args>...
```

| caller | `<caller> <args>` |
|--------|-------------------|
| tech-lead update push | the Batch gate's `rebases` action words, as printed |
| babysitter FIXED | Mode babysit's `rebases` action words, as printed |
| Auto-merge exit 0 | `automerge <merged branch> <pin>`, plus `--walk` outside the open-PR pass and Mode `merge` |
| reconcile `rebase-above #<n> <branch> <old tip> <child>...` | `reconcile <n> <branch> <old tip> <child>...` |
| reconcile `behind #<n> <branch>` | `behind <n> <branch> <base tip>` (the tip on the `base` line) |
| any other run (an owner answer, a user's ask) | `direct <moved branch> <its tip before the move, or none> [--in-flight <PR>]... <child>...`; `--in-flight` for each PR of the stack whose babysitting started in this session and has not ended (none in a drive pass) |

Then loop as for Mode babysit: do the one `action:` line, and run its `then:` line with `<report>`
filled in, until an action ends the run. File each `needs-you:` line it prints under Needs you (a
handoff item in a drive pass).

| Action | You |
|--------|-----|
| `launch rebase <model> <report>` | one `code-factory:rebase` with `FACTORY_DIR`, `PROJECT_DIR`, the `brief:` lines, and the report path |
| `continue rebase <report> <reason>` | resume that agent: its report did not parse for `<reason>`; it rewrites the report with a valid verdict block |
| `babysit <PR>` | Mode babysit's `start` call at that PR; the run ends |
| `done` | the run ends |

A permission denial of `rebases.py`, or exit 2 from it (stderr says why), logs an `issue:` and adds
the handoff item Plugin script calls, Denied call, gives; nothing is rebased or babysat for that run.
A `(rebase)` rework it sets is no human-stop and waits for a gate step (`run` step 2 of the same pass
when the pass reaches it), where the agent the Gate order `ready, rework` row names runs it.

## Mode: `babysit <PR>`

When `REPO.md` `babysit` is false, the factory starts no babysitting on its own after a push, so
CI failures reach the owner through GitHub; Auto-merge still judges checks (`checks-evidence.py`, its
header is the contract). This mode still runs when the user asks for it by name.

`scripts/babysit.py` decides every step; its header is the contract (which wait, each exit and
verdict route, GREEN's evidence rule, the walk up the stack, the `headSha`, `rerunTally`, and run-log
writes). Every start of babysitting (this mode, the Batch gate's `babysit` action, a Rebases
`babysit` action, a driver `ci` route, and Auto-merge exit 0's wait on the next PR) is
one call, alone in its own Bash call:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/babysit.py" start "$PROJECT_DIR" <log> <host>/<repo> <PR>
```

Then loop: do the one `action:` line it printed, and run its `then:` line with the outcome filled in
(`<exit>` the integer exit, `<line>` the last non-empty output line, single-quoted, `''` for none;
`<report>` the report path), until `action: done`. File each `needs-you:` line it prints under Needs
you (a handoff item in a drive pass). No model runs while CI is in flight.

| Action | You |
|--------|-----|
| `wait foreground <cmd>` | run it in the foreground with a Bash tool timeout of 360000 ms; in a drive pass do not end the turn while it runs |
| `wait background <cmd>` | run it as a background command and take its exit when notified |
| `launch babysitter <pr> <head> <tally> <report>` | first the `check babysit` context check (Files); then one `code-factory:babysitter` with `FACTORY_DIR`, `PROJECT_DIR`, the PR, the head, the tally, the `brief:` lines, and the report path |
| `rebases fixed <branch> <old head>` | Rebases with those caller words; the wait restarts only through its `babysit` action |
| `rework <task id> <report>` | Rework in place: append a `## Rework N` with the failing check from the report, set `in_review → rework`, relaunch the implementer; the fix reaches the PR only through a tech-lead update push, which starts babysitting again |
| `qualify <cmd>` | Auto-merge: replace `<gate>` with your gate judgment and run it, then its exit table; on any exit but 0, run the `then:` line; on 0, Auto-merge's exit 0 bullet continues the walk |
| `done` | babysitting of this stack ends for this pass |

A permission denial of a wait, `babysit.py`, or `merge.py` ends babysitting of the PR and every PR
above it for this pass: log an `issue:` and add the handoff item Plugin script calls, Denied call,
gives. Exit 2 from `babysit.py` does the same with its stderr line. Never merge or un-draft outside
Auto-merge.
