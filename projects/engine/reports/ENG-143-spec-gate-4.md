# ENG-143 spec gate (report 4)

**Verdict: NEEDS_SPEC**

Lint: `ticket-lint.py --graph ... --spec` exited 0; one warning (open-question), judged under item 3: the owner question is
about unattended conflict resolution, an edge path, and the ticket says what happens meanwhile (Needs you). Not a gap.
Read at origin/main: `scripts/rebase.sh`, `scripts/checkout.sh` (`decide_reconcile`, `guard_replay`, `reconcile`, `cmd_task`),
`commands/manage.md` (run step 0, Open-PR pass, Rebases, Rework in place, Batch gate Sync, Recorded PR head, Mode babysit),
`agents/babysitter.md`, `agents/tech-lead.md`, `scripts/allow.sh`, `docs/guide.md`, `tests/acceptance/test_rebase.py` case list.
`gh pr list --json` lists `mergeStateStatus` (checked with the local gh).

## Earlier gaps (report 2)

1 (rebase agent handed `fork`): closed, no agent on any exit. 2 (trigger source): closed except the UNKNOWN problem below (gap 2).
3 (conflict path has no pusher): closed (goes to the human). 4 (checkout reset assumed): closed by the `decide_reconcile` change,
except the stale-checkout problem below (gap 1). 5 (stale statements): closed except `scripts/allow.sh` (note). 6 (unobservable
criterion): closed. 7 (no test for unpushed-commit refusal): closed for that case by `--expect`; the qualification part remains (gap 3).

Script half re-checked and sound: `fork` resolves after the fetch and before the step-3 loop, so the existing checks run on it.
The `decide_reconcile` change is correct as written: with local tip equal to `prev` and a diverged origin, `guard_replay` at the base
finds no local-only commit above `prev` and dies 4, so the regression test fails at the base; with one commit above `prev` the
guard still dies 4 on the old commits below `prev`, so the second test is meaningful.

## Gaps

1. **Scope, Rebases `--expect` source - a task checkout left behind by a babysitter fix makes the call fail.** The ticket passes
   `git -C <task checkout> rev-parse <branch>` as `--expect`. The babysitter pushes its FIXED commit from its own scratch checkout
   (`agents/babysitter.md`: "Never work in the head branch's task checkout"), and the Batch gate Sync that would fast-forward the
   task checkout runs only for `tested` rows, not `in_review` ones. So an `in_review` PR that had a babysitter FIXED push has a task
   checkout tip behind `origin/<branch>`; `rebase.sh` then sees tip != `origin/<child>`, exits 4, and a clean PR goes to Needs you
   every time. An implementer would not know whether to sync first, pass `headSha`, or accept it. Fix: state the rule. For example,
   the caller first runs `checkout.sh task` on the row (with the pre-call record and own-commit check) so the tip is origin's or a
   refusal, then passes that tip; or pass the recorded `headSha` as `--expect` and have the caller separately refuse a checkout
   holding commits not on `origin/<branch>`. Also say the `--expect` SHA is computed in its own Bash call and written literally into
   the `rebase.sh` call: a command substitution inside it breaks the allow-rule match (common.md Shell commands; manage.md Plugin
   script calls).

2. **Scope, Behind PRs trigger - `UNKNOWN` on the main path is dropped until the base moves again.** The Unverified assumptions field
   says GitHub may report `UNKNOWN` right after the base moves, and the sub-step runs only in the pass whose read saw the move
   (`lastBaseSha` is updated in 0.4, so the next pass does not read). A PR that reads `UNKNOWN` in that one pass is never retried,
   although that is exactly when a freshly conflicting PR is read. The repeat rule is written for a PR the script could not rebase,
   not for a PR whose state was not yet known. Fix: say what happens to an `UNKNOWN` row. For example, the sub-step also runs in the
   next pass for each row that read `UNKNOWN` (recorded in `checkpoint.json` or the run log, with a cap), or the mergeStateStatus read
   is made every pass for `in_review` standalone rows with the repeat rule keyed on the head SHA. Pick one; "neither trigger" alone
   loses the PR.

3. **Item 16 (high risk) - the qualification decision is prose only, with no failing test.** The decision that a force-with-lease
   push may touch this PR (row `in_review`, not `awaiting_merge`, `milestone=none`, state `DIRTY` or `BEHIND`, base tip moved, not
   babysitting in flight, record `headSha` before the checkout sync) lives only in manage.md. A defect here force-pushes a PR a
   human is reviewing (`awaiting_merge`), and a force push is not undone by a revert. `rebase.sh` itself checks only PR base and
   no PR above; the status and state conditions are nowhere tested, and the criterion for them ("`commands/manage.md` states ...")
   is met by a reviewer reading. Fix: move the selection into a small script the prose calls (for example one that reads the
   `gh pr list` JSON plus the graph rows and prints the branches to rebase), with a table test over status, milestone, and
   `mergeStateStatus` that fails when `awaiting_merge`, a milestone row, `CLEAN`, `UNKNOWN`, or `DRAFT` is selected; or add the
   status check to `rebase.sh`. The in-flight-babysit skip can stay prose if the ticket says it is a skip only, never a selection.

## Notes

- `scripts/allow.sh` header (line 15: "rebases and force-pushes the open PR branches of a stack") also states the stack-only rule and
  is outside the greps Scope names (`agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`). Add `scripts/` to
  the grep or name that line.
- The usage-error table lists four cases, but Scope also lists a malformed `<tip>`; add it as a row. Pin the argument order of
  `--expect` relative to `--merged`, so "`fork` with `--merged`" is one defined form.
- `agents/tech-lead.md` lines 101 and 116 name the rebase script as the only force-pusher; they stay true, as the ticket says.
- A criss-cross history gives an arbitrary merge base for `fork`; the existing step-3 checks and verify still hold, so this is
  edge behavior only.
- The mutation checks for the checkout test should include the realistic wrong implementation: reset when the local tip equals the
  fetched origin tip's ancestor, or reset whenever diverged.
