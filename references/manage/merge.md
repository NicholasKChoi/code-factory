# manage.md: Mode merge

Part of the manager prompt, `${CLAUDE_PLUGIN_ROOT}/commands/manage.md`, which the manager reads first (its Reference files section says when to read this file). Its sections, terms, and rules apply here, and a section named here without a file is one of manage.md's or of another reference file it lists.

## Mode: `merge`

Retries Auto-merge for the open PRs `next.py` names on `why:`. It runs only when
`next` step 2 picks it, so it is not a mode the user names (the argument hint does not list it).
Lock name `merge`.

**Log and close**: outside a drive pass (an interactive `next` that picks `merge`), Mode `merge`
keeps a run log (Run log: `runlog.py open` at its start), runs `checkout.py clean` (Checkouts) under the lock before step 1, since the
base-behind caller creates task checkouts, and never stops for a question (Question board). It is
the session's mode until the session ends: the `then:` mode of step 4 runs inside it, in the same run
log and under the same lock (the acquire only updates the lock's mode name), and the session ends
once, in the Final summary order (closing board check, `stale-body.py sweep`, the message from the
run log, `ended <HH:MM> <terminal condition>` with the condition the `then:` mode or the `wait` or
`drained` end gives, the state commit and push when `pushState` is true, `lock.py release`, the
message). That order replaces the `then:` mode's own close; for `milestone <id>`, whose own close is
the closing board check and the release, the Final summary order already holds both. Inside a drive
pass, the drive's run log and lock hold: Mode `merge` opens no log, runs no `checkout.py clean` (the
drive ran it at its start), and does not close; the drive pass ends as it does without it.

Steps, under phases `reconcile` and `open-pr #<n>`:

1. **Reconcile**: `run` step 0 with `--always-read` on the `reconcile.py run` call, so the batched
   read and the `behind` and `refresh` lines come every `merge` pass (Retire and `lastBaseSha` still
   follow only a moved base). Mode `merge` adds no selection of its own.
2. **Intake** (Backlog intake), once.
3. **Retry**: Open-PR pass step 2 (Mode: `drive`) over the PRs `why:` names, passed to its `start`
   call as `-- <n>...` (no skip arguments). Run no gate and launch no agent but the rebase
   agent where the Rebases base-behind or Auto-merge caller launches it. A
   `(rebase)` rework a caller sets is not run in this step: it waits for a later gate pass. Each
   decline is logged per Auto-merge (Decline line), with the PR's recorded head.
4. **Go on** with the pick `then:` names, as `next` step 3 would for it (the lock acquire only
   updates the mode name; in a drive the drive lock stays); `continue` goes on from "No active
   milestone". Reconcile and intake already ran this pass, so the mode reached does neither again: a
   `run` goes on from the ticket stage after step 0's intake, and a drive's terminal `retro` reached
   through `continue` runs its open-PR pass as that pass's step 2 says. `wait` and `drained` end the pass as they do from
   `next` (in a drive, the Drained end).

**Accepted cost**: a retryable decline that never clears (a check that never finishes, an unmerged
PR below, a `merge-failed` PR whose base-behind rebase keeps failing) logs no new line (repeat rule), so `merge` is
picked again at every pass start while it stands. When `then:` is `wait` or `drained`, that is one
unchanged session per loop start, and the loop ends after it (`forced: no`, Fresh-session loop);
when `then:` names other work, the pass goes on to it, and the retry adds one Auto-merge
consideration per such PR per pass (up to the `checks-evidence.py` bound for `checks-pending`). A
final-class decline converges: its retry at a new head logs a line carrying that head, and the PR
stops firing. A `checks-failed` decline keeps firing at the same head, since a rerun can turn its
checks green with no new head: one `checks-evidence.py` read per pass while it stands, and no new
line until the head moves. For a genuinely red PR, each base move costs one update-branch push
(`merge.py refresh`, `run` step 0.5), one `checks-evidence.py` wait, and the new `checks-failed`
line at that head (filed per Handoffs in a drive pass, as for a final class).
