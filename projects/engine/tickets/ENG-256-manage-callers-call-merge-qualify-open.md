# ENG-256: Make Batch gate step 5, babysit, Open-PR pass, and Final summary call merge.sh qualify and merge.sh open

- **Type**: Feature
- **Component**: commands
- **Milestone**: M6
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (the callers keep every merge going through `merge.sh run` after `merge.sh qualify` exits 0; none gains a `gh pr ready` or `gh pr merge` step); Rules agree across agents (the rules the callers restate move to the `automerge.py` and `merge.sh` headers, and other sections cite Auto-merge by its bold labels); Plugin paths stay portable (the new calls use `${CLAUDE_PLUGIN_ROOT}/scripts/merge.sh`)
- **Unverified assumptions**: `merge.sh qualify` and `merge.sh open` behave as the ENG-252 Scope states (arguments, the exit 0/2/3/4 table, what exit 3 prints and when it prints nothing); `reconcile.py run` behaves as design/M6.md `scripts/reconcile.py` states (ENG-257 builds it; its `integrated` line turns the merged row, and its `--skip-rebase-above <pr>` option drops the merged PR's `rebase-above` line); `gh pr merge --match-head-commit <pin>` refuses the merge when the PR's head is not `<pin>` (the chain test's `gh` is a stub, so this GitHub behavior is not exercised); the prose itself runs in no test, so a manager step that differs from the scripts' headers is found at review against those headers
- **LOC estimate**: 0 (prose only: four passages of `commands/manage.md`, net shrink; plus test cases in `tests/acceptance/test_automerge.py`, excluded)
- **Depends on**: ENG-252, ENG-257
- **On merge**: none
- **Source**: design M6 Contracts (`merge.sh qualify` and `merge.sh open`) and caller table, M6 plan outline D2 and DQ4, design M6 `scripts/reconcile.py` (after each `merge.sh run` exit 0); M6.3, M6.6

## Context

After ENG-252, `merge.sh qualify` decides Auto-merge qualification, the head pin, the decline class, and the repeat rule, and `merge.sh open` decides which decline lines Final summary lists. Four caller passages in `commands/manage.md` still restate those rules and each caller's checks evidence, so each caller re-applies them by hand and the section stays large (M6.1 budget). This ticket makes each caller pass its judgment inputs to the script and act on its exit, adds the one checks call Batch gate step 5 lacks, and replaces the restated checks-evidence and `babysit-start.sh` text with pointers to the script headers.

## Scope

Edit `commands/manage.md` in these passages only (stacked on the ENG-252 branch; ENG-257 must be integrated first for the calls to `scripts/reconcile.py` (a new script ENG-257 adds); end state of ENG-252: the Auto-merge section calls `merge.sh qualify` with an exit table and keeps the labels **Head pin**, **Decline line**, **Failed merge**; read that section as it stands once ENG-252 is integrated, and cite its table rather than copying it):

- **Batch gate step 5**: with `maxMergeRisk` set, each PR the batch opened gets one `merge.sh qualify` call (caller `batch`, the manager's gate judgment, the checks argument), then the Auto-merge exit table; with `requireChecks` true and no checks call having judged that PR's head this pass (a PR reached from the `auto-merge` handoff route, say), the manager first makes the one foreground `checks-evidence.sh` call Open-PR pass step 3 makes (Bash timeout above its bound) and passes its exit and output line as the checks argument, never a made-up value: exit 0 goes to `merge.sh run` with the printed pin, exit 3 logs the printed line, exit 4 and exit 2 as the table says. This call is new behavior: at the base step 5 makes no checks call.
- **Mode `babysit`, On GREEN** and the restatements around it: the same single call per GREEN PR (caller `babysit`). Cover the wait-exit-0 and the babysitter-GREEN branches: both reach `qualify` with the `<exit>:<line>` of the `checks-evidence.sh` or wait call that judged the head, with `requireChecks` false giving `none`. Keep the wait calls, their bounds and timeouts, the exit 124 and exit 5 handling that end babysitting before any GREEN, the denied-call paragraph, and the rule that a babysitter verdict is never itself checks evidence. Remove the restated checks-condition prose and the "decline class for that exit" mapping (the script owns it). Other babysit passages that restate the checks condition or Auto-merge's qualification (examples: the opening paragraph's pointer to the open-PR pass's checks step, the drive-pass wait paragraph's "as the open-PR pass's checks step does") become short pointers to `checks-evidence.sh`'s header and to Auto-merge.
- **Open-PR pass steps 3 to 5**: step 3 keeps what the manager must supply (the PR set and order, the gate judgment from the row, the ticket, and the run logs with open stale-body lines as `stale-body.sh open` prints them, and the foreground `checks-evidence.sh` call with its recorded head, bound, and Bash timeout) and then makes one `merge.sh qualify` call per candidate (caller `open-pr`). The bullets for merge risk, stale body, stack, and the pin source are removed: the script reads them. Exit 5 still files the `issue:` and handoff item the pass files today, and the call's exit and line still go to `qualify`. Step 4 reconciles a merged candidate with one `reconcile.py run` call (passing `--skip-rebase-above <the PR just given to merge.sh run>`, since the Auto-merge caller rebases) in place of "per `run` step 0 (Merges)", keeping its Rebases wording; step 5 logs the line `qualify` printed (nothing when it printed nothing) and keeps the `merge.sh run` decline and state rules.
- **After-merge reconcile** (every place that says to reconcile the row after a `merge.sh run` exit 0): Auto-merge's exit 0 bullet (a one-sentence edit in the section ENG-252 rewrites), Open-PR pass step 4 (above), and any Batch step 5 or babysit On GREEN wording that reconciles after a merge. Each becomes one `reconcile.py run` call per the design's contract of `scripts/reconcile.py` (new, added by ENG-257) (arguments, `integrated` line applying On merge as `run` step 0 does for an `integrated` line, exit 1 logs an `issue:` and the pass goes on), and each such call passes `--skip-rebase-above <the merged PR number>`, the PR just given to `merge.sh run`, so that PR's `rebase-above` line does not print. The one `run` step 0 sentence saying Auto-merge's reconcile of a PR it merged makes no reconcile call is untrue after this change; ENG-257's Scope replaces it, so this ticket edits it only when the integrated text still says so.
- **Final summary, Needs you** decline-line rule: with `maxMergeRisk` set, one `merge.sh open "$PROJECT_DIR"` call, run after the session's last reconcile and the stale-body sweep, gives one item per `open #<n> ...` line; with it empty, no call and no decline items (no decline line exists). Remove the restated not-open and open cases. Keep: judged with no new `gh` call, the two-items sentence for a PR with a stale-body line and a decline line, and the Handoffs rule that files decline items only from the session's own run log.

Pointer rule: where a passage restates what `checks-evidence.sh`, `babysit-start.sh`, `ci-wait.sh`, `stale-body.sh`, or `merge.sh` does, it names the script, says its header is the contract, and keeps only the manager's action per exit. Keep every sentence that is another section's only statement of a rule (check `Handoffs`, Mode `merge` step 3, Stale PR body, Rebases for what they cite before cutting).

Decisions the prose hands to tested code (the Review focus of this change; each has a criterion below):

- The pin `merge.sh run` gets is the pin field of `qualify`'s exit 0 line, taken verbatim; the pin source rule lives in `scripts/automerge.py` (new, added by ENG-252; its Pin cases in `tests/acceptance/test_automerge.py`, also new from ENG-252).
- The checks argument is the exit and line of a real `checks-evidence.sh` or wait call; `qualify` refuses a `none` while `requireChecks` is true and an exit form while it is false (ENG-252's usage-error cases), so a skipped call cannot qualify a PR.
- The reconcile after each merge is a `reconcile.py run` call; turning the merged row `integrated` once, and not again on a rerun, lives in `scripts/reconcile.py` (new, added by ENG-257; its merge cases in `tests/acceptance/test_reconcile.py`, also new from ENG-257).

Tests: add to `tests/acceptance/test_automerge.py` (created by ENG-252; follow its stub `gh` and fixtures) a chain case that runs the scripts in the order the new prose calls them, with `gh` stubbed: `checks-evidence.sh` for an `open-pr` candidate whose live head differs from the recorded head, its exit and stdout line passed as one `<exit>:<line>` argument to `merge.sh qualify`, and the pin field of `qualify`'s exit 0 line passed to `merge.sh run`. A further row passes a `checks-evidence.sh` exit 124 line and expects `qualify` exit 3 with class `checks-pending` and no `gh pr merge` call. No test asserts wording in `commands/manage.md`. Pre-existing tests keep their assertions; `test_load_budget.py` and `test_allow_coverage.py` must pass (each new call is through `merge.sh` or `reconcile.py`, covered by the `--with-merge` rule and ENG-246's `reconcile.py` rule).

Docs and comments made untrue (searched in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, the README, and `scripts/`): only the passages above. `scripts/declines.py` and `scripts/merge.sh` comments cite "manage.md, Auto-merge, Decline line", which stays a valid label. Statements elsewhere in `commands/manage.md` that cite Auto-merge, Head pin, or Decline line by label stay true because ENG-252 keeps the labels.

Sibling overlap: `ticket-lint.py --graph` warns `sibling-overlap` with ENG-247 to 250 and 253 to 255 on `commands/manage.md`; that file is a REPO.md `hubFiles` entry, so no Depends on is added, and the passages here are disjoint from theirs (ENG-247 Batch steps 2 to 4 and Stale PR body, ENG-250 step 1 and Recorded PR head, ENG-249 Mode drive outside the Open-PR pass, ENG-252 Auto-merge).

**Out of scope:** Auto-merge section except its exit 0 reconcile sentence, Batch gate steps 1 to 4, **Recorded PR head**, **Stale PR body** (its "Auto-merge considering a PR" bullet stays true, since the check now runs inside `qualify`), Open-PR pass steps 1 and 2 (ENG-257), Mode `merge`, Rebases, Handoffs, any script change, the scripts' headers, `reconcile.py` itself, `run` step 0 except the one sentence Scope names, and Mode `merge` step 1.

## Diagrams

```mermaid
flowchart LR
  E["checks-evidence.sh / wait call"] -->|"exit:line"| C
  C["caller: Batch step 5, babysit GREEN, Open-PR step 3"] -->|"caller, gate, checks exit:line"| Q[merge.sh qualify]
  Q -->|"0 pin"| R[merge.sh run]
  Q -->|"3 line, or nothing"| L[run log]
  Q -->|"4 / 2"| X[nothing qualifies / issue]
  R -->|"exit 0: PROJECT_DIR, repo, base"| RC[reconcile.py run]
  F[Final summary] -->|"PROJECT_DIR"| O[merge.sh open]
  O -->|"open #pr decline line"| N[Needs you items]
```

## Acceptance criteria

- [ ] Batch gate step 5, babysit On GREEN, and Open-PR pass step 3 each call `merge.sh qualify` once per PR considered, as a Bash call of its own, with the caller word `batch`, `babysit`, and `open-pr` respectively, the gate judgment, and the checks argument (`none` when `requireChecks` is false, otherwise the exit and output line of the call that judged the head); each routes by the exit table Auto-merge holds (0 to `merge.sh run` with the printed pin, 3 log what it printed or nothing, 4, 2) and calls neither `gh pr ready` nor `gh pr merge`.
- [ ] None of the four passages states the qualification list, the class order, the pin source rule, or the repeat rule as its own rule; each states only the manager's inputs (the gate judgment, the checks call and its bound) and how to act on each exit.
- [ ] The babysit and Open-PR step 3 checks-evidence calls keep their foreground form, bound, Bash timeout, recorded-head argument, the exit 5 `issue:` and handoff item, the denied-call handling, and the rule that a babysitter GREEN verdict is not evidence; every non-zero exit of such a call is passed to `qualify` as the checks argument instead of being mapped to a class in prose. Exit 124 still ends babysitting before any GREEN, as at the base.
- [ ] Final summary Needs you calls `merge.sh open "$PROJECT_DIR"` only when `maxMergeRisk` is set, lists one item per line it prints, and keeps the two-items sentence for a PR with both a stale-body line and a decline line and the "no new `gh` call" rule; with `maxMergeRisk` empty it lists no decline items and makes no call.
- [ ] (respec 1) With `requireChecks` true, Batch gate step 5 for a PR no checks call judged this pass first makes the foreground `checks-evidence.sh` call (recorded head argument, Bash timeout above its bound) and passes its exit and line to `qualify`; no passage tells the manager to pass a value it did not get from a call. At the base step 5 makes no such call.
- [ ] (respec 1, respec 3) After each `merge.sh run` exit 0 the manager makes one `reconcile.py run` call in Auto-merge's exit 0 bullet, Open-PR pass step 4, and any Batch step 5 or babysit On GREEN wording that reconciles; none still says to reconcile "per `run` step 0 (Merges)" for that case, the call passes `--skip-rebase-above <the merged PR>` so that PR's `rebase-above` line does not print, and `run` step 0 no longer says Auto-merge's reconcile makes no reconcile call.
- [ ] (respec 2) Pin hand-off: the new `test_automerge.py` chain case passes the `checks-evidence.sh` line to `qualify` and `qualify`'s exit 0 pin to `merge.sh run`, and asserts the stub's `gh pr merge` argv carries `--match-head-commit` equal to the live head `checks-evidence.sh` judged; it fails if `qualify` prints the recorded head as the pin for that `open-pr` candidate. Each passage hands `merge.sh run` only the pin field of `qualify`'s exit 0 line. ENG-252's Pin cases in `test_automerge.py` pass with their assertions unedited.
- [ ] (respec 2) Checks from a real call: the chain case's exit 124 row gives `qualify` exit 3 with class `checks-pending` and no `gh pr merge` call, and fails if a pending `checks-evidence.sh` result reaches `merge.sh run`; ENG-252's usage-error cases in `test_automerge.py` (a `none` checks argument while `requireChecks` is true, an exit form while it is false: exit 2, no `gh` call) pass with their assertions unedited, so a caller that skips the checks call cannot qualify a PR.
- [ ] (respec 2, respec 3) Reconcile after a merge: ENG-257's merge cases in `test_reconcile.py` (a PR reported merged turns its row `integrated` and prints one `integrated` line; a rerun changes no file and prints none; `rebase-above` prints only for PRs above it) and its `--skip-rebase-above` cases (the merged PR's `rebase-above` line does not print; other PRs' lines still do) pass with their assertions unedited, and every after-merge site this ticket edits calls `reconcile.py run` rather than restating the row and `openPRs` writes.
- [ ] Bold labels and phrases other sections cite (**Head pin**, **Decline line**, **Failed merge**, "repeat rule", "Batch gate step 5", "On GREEN", "Open-PR pass") still exist, and every reference elsewhere in the file to one of these passages still resolves to text that says what the reference expects.
- [ ] The edited passages (Batch gate step 5, babysit from its checks-evidence restatements through On GREEN, Open-PR pass steps 3 to 5, Final summary Needs you decline rule) total at least 4,000 bytes fewer than at the base; the implementer reports before and after byte counts per passage. `test_load_budget.py` and `test_allow_coverage.py` pass.
- [ ] (respec 2) Same decisions for the same inputs: for each caller, the PR set that merges and the declines logged equal those the base prose yields for the same inputs, except where the new Batch step 5 checks call or the `merge.sh qualify` contract differs; the implementer's report names each such case (review checks it against the `merge.sh` header). Pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-19

- Underspecified: Batch step 5's checks input when no call judged the head, and who switches the after-merge reconcile to `reconcile.py run`.
- Changed: step 5 first makes the Open-PR step 3 `checks-evidence.sh` call; after-merge reconcile sites and the `run` step 0 sentence moved into Scope; Depends on ENG-257 added; criteria tagged (respec 1).
- Stands: the first draft's passages, pointer rule, byte target, and diagram.

## Re-spec 2 - 2026-12-20

- Underspecified: Type was Chore though step 5 gains a checks call; Risk was standard though the change rewrites the gated merge path's routing; Out of scope contradicted the `run` step 0 sentence and listed Open-PR steps 1 and 2 twice.
- Changed: Type Feature, Risk high; the no-decision-change criterion now names its exceptions; the three Review-focus decisions (pin hand-off, checks from a real call, reconcile after a merge) point at tested criteria, with a new chain case in `test_automerge.py`; Out of scope fixed; sibling-overlap note added.
- Stands: no branch work yet.

## Re-spec 3 - 2026-12-20

- Underspecified: ENG-257 and the revised M6 design add `reconcile.py run --skip-rebase-above <pr>`, which this ticket called "ignoring" the line.
- Changed: every after-merge call passes `--skip-rebase-above <merged PR>`; criterion 6 says the line does not print; the Contracts criterion cites the flag's cases (respec 3).
- Stands: all other Scope and criteria; no branch work yet.
