# ENG-251: rebase.sh --caller prints the next action and records pushed heads

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M6
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/rebase.sh` and `commands/manage.md` match its `Paths:`; the change opens, un-drafts, and merges nothing, and still force-pushes only through `push.sh` with the lease); Plugin paths stay portable (the edited `manage.md` call keeps `${CLAUDE_PLUGIN_ROOT}`); Rules agree across agents (`commands/manage.md` Rebases and `agents/rebase.md` state the exit routing)
- **Unverified assumptions**: none (the script is exercised for real by `tests/acceptance/test_rebase.py` against a bare origin and a `gh` stub; `state.py` is a stdlib module of this repo)
- **LOC estimate**: 130 (`scripts/rebase.sh`: argument parse with the `behind`/fork pairing, the `action:` mapping in the exit path, a `python3` heredoc that writes the head; `commands/manage.md` and doc edits are prose; business logic only, tests excluded)
- **Depends on**: ENG-246, ENG-250
- **On merge**: none
- **Source**: `design/M6.md` `scripts/rebase.sh` (changed) and Behavior rules, `plans/M6.md` outline C, S1 and DQ2 (accepted default now in the design); M6.3, M6.5

## Context

`commands/manage.md` Rebases restates `rebase.sh`'s exit codes as per-caller routing prose and tells the manager to record each `pushed` line's SHA into `checkpoint.json` by hand, which is the largest hand-run bookkeeping in that section and a cause of its size. This ticket moves both into `rebase.sh`: with `--caller` it writes each pushed child's head and prints one `action:` line the manager follows. Without `--caller` the script behaves exactly as today. The script stays shell (the Python port is a later milestone).

## Scope

`scripts/rebase.sh`:

- Parse `--caller <update-push|fixed|automerge|reconcile|behind|direct>` right after `<project-dir>` and before `<parent>` (S1): `rebase.sh <project-dir> [--caller <name>] <parent> <old-tip> ...`. Update the header's Usage lines, argument list, Stdout, and Exit codes for it. A `--caller` value outside the six, or `--caller` with no value, is a usage error (exit 2, stderr message, nothing on stdout, before any checkout or `gh` call). `--caller behind` is accepted only with the fork form (`<old-tip>` is `fork`, which the existing validation already limits to one child), and the fork form with `--caller` accepts only `behind` (manage.md's only fork-form caller is base-behind); either mismatch is a usage error after the caller parsed (exit 2, stderr message, `action: needs-you`, before any checkout or `gh` call), so `<branch>` in the `behind` rows is always the fork form's one child. Existing argument validation and its messages are unchanged.
- Without `--caller`: stdout, stderr, exit codes, and `checkpoint.json` are byte-for-byte what they are at the base.
- With `--caller`, after each `pushed <child> <sha> from <old>` line (the line is still printed first) write `openPRs.<PR>.headSha = <sha>` for the child: import `state.py` (new in ENG-246) from the script directory in a `python3` heredoc (shape of `scripts/discovery.sh`), find the child's PR from the graph (`state.graph`, the single row whose `branch` is the child; its `pr` cell), and write through `state.update_checkpoint`. A child with no graph row, more than one row, or a `pr` cell that is not a bare PR number (empty, or anything other than digits with no leading zero, the rule `babysit-start.sh` applies to the same cell), or a graph or checkpoint that cannot be read or written (`mdtable.TableError`, `StateError`, `OSError`), prints one stderr line naming the child and the cause, writes nothing for it, does not change the exit code, and does not change the `action:` line. The heredoc prints nothing to stdout. Other keys of `checkpoint.json` and other PRs' entries are kept.
- With `--caller`, stdout ends with exactly one `action:` line, after every `pushed`, outcome, and `cleanup:` line, on every exit path: success, `stop` exits, usage errors after the caller parsed, and a signal exit (the `trap 'exit 1' INT TERM` path). Mapping, from the design:

  | exit | caller | line |
  |------|--------|------|
  | 0 | automerge, reconcile | `action: bookkeeping` |
  | 0 | behind | `action: resync <branch>` (the fork form's one child) |
  | 0 | update-push, fixed, direct | `action: babysit-start` |
  | 3 | behind | `action: rebase-agent one-pr <branch>` (the same child) |
  | 3 | other | `action: rebase-agent from <child>` (the child the outcome line names) |
  | 4 | behind, a refusal (owner answer Q219 A) | `action: needs-you` (the PR's merge state is not DIRTY or BEHIND, its graph rows are not one `in_review` row, or `origin/<branch>` is missing or not the `--expect` tip) |
  | 4 | behind, other causes | `action: rebase-agent whole-stack` (owner decision Q218: the one-PR launch below) |
  | 4 | other | `action: rebase-agent whole-stack` |
  | 1, 2, other | any | `action: needs-you` |

  Print the line from the exit path (the `EXIT` trap's cleanup runs after `stop` prints its outcome line, so the `action:` line comes last). Do not duplicate the exit-code decision: derive the line from the code the script exits with.

Base-behind exit 4 (owner decision, board Q218 answered B; the design table row stays `action: rebase-agent whole-stack`): the base-behind caller's exit 4 launches `code-factory:rebase`, where the base text sends it to Needs you with a `failed` result. Launch arguments: the fork form's one PR, `baseBranch` as the parent, the PR's branch as the child, and the script's output; no old tip is passed (the fork form never printed one as a SHA) and the agent derives it as for any whole-stack launch without one, the same arguments the exit 3 launch uses. The lean-pass deferral (`sonnet`/`haiku` launches, `opus` defers with `lean: deferred`) and the outcomes (Pushed, Aborted, Failed or no outcome) apply as for exit 3. The `behind:` line's `<call>` stays `exit 4` and its `<result>` follows the outcome as for exit 3 (`pushed`, `aborted`, `deferred`, or `failed`); it is no longer `failed` by exit code alone, and manage.md's description of `failed` (exit 1, 4, or any other exit) is corrected to match. The refusal cases of exit 4 in the fork form are the implementer's to state, in `commands/manage.md` and `agents/rebase.md`: the script refuses, before any push, a PR not reading `DIRTY` or `BEHIND`, a graph row that is not `in_review` (including `awaiting_merge`, which reconcile relies on the script refusing), and an expected tip that is not `origin/<branch>`. The launched agent must push nothing for these (the base-mismatch rule "find the cause, push nothing, report it" already holds; a refused PR is reported `failed`, so no `(rebase)` rework is set and the row is untouched), and the text names that for the `awaiting_merge` refusal explicitly. `agents/rebase.md` gains the base-behind exit 4 case in its launch-case list (opening bullets) and its Base-mismatch bullet states the one-PR form.

`commands/manage.md` Rebases (all of it except the reconcile caller's Cases list, which another M6 ticket owns): the `rebase.sh` call forms gain `--caller <name>`; the per-caller bullets that give `<parent>`, `<old tip>`, and the children stay as the caller's inputs, each naming its `--caller` value (`update-push`, `fixed`, `automerge`, `reconcile`, `behind`, `direct`); the base-behind exit bullets (including its "launches the rebase agent only on exit 3" and "1, 4, or any other exit" statements) and "other callers, by exit" exit-routing prose and the "Record each `pushed` line" rule are replaced by one table keyed by the `action:` line (what the manager does for each: `bookkeeping` is the rebase agent for Bookkeeping only, and the Babysitting step still follows for the callers that make its call (the reconcile caller, a direct caller of it; not the Auto-merge caller), as the base exit 0 bullet says; `babysit-start` is the Babysitting step; `resync` is the `checkout.sh task` re-sync with the pre-call record and own-commit check; `rebase-agent ...` is the launch with the arguments the existing text gives, and for the behind caller's exit 4 the arguments above; `needs-you` is the Needs you handoff). Keep every existing rule the script does not decide: the retarget step before `--merged` calls, no call when there are no children or the old tip is unknown, the merge-form and lean-deferral rules, the outcomes after a rebase-agent launch, the `behind:` log line, recording the tips the rebase agent reports, the Babysitting step, and the permission-denial paragraph. Say that the script now records pushed heads and the manager re-reads `checkpoint.json` after the call. Target for the section is about 6 KB smaller; it only shrinks, so `tests/acceptance/test_load_budget.py` stays green.

`commands/manage.md` **Recorded PR head** paragraph (outside Rebases; ENG-250 rewrites it, so this ticket edits its end state from ENG-250's Scope: it still lists when the manager writes the head, including after each rebase of the PR's branch, and names `merge.sh refresh` as writing it itself): the statement that the manager writes the head for the tips `rebase.sh` pushes becomes untrue (at the base, the parenthetical "each tip `rebase.sh` prints"); after this ticket the manager's rebase writes are only the tips the rebase agent reports, and the sentence on scripts that write the head themselves also names `rebase.sh --caller`.

Docs and comments the change makes untrue, as a rule: every statement that the manager records `rebase.sh`'s pushed SHAs, or routes its exit codes by hand, or that `rebase.sh` prints only the lines its header lists. Search results at the base: `commands/manage.md` Rebases and the Recorded PR head paragraph (above); `commands/manage.md` Auto-merge exit 0 (its pin is the head "Rebases recorded", a tip `rebase.sh` printed or the rebase agent reported; stays true, since the script's record is that tip; unchanged); `agents/rebase.md` (its opening paragraph on what the manager runs first, fixed only if it states the recording or routing; plus the base-behind exit 4 case above); `docs/guide.md` `PR` row and `rebase` row (name the script's role; add the `action:` line and the head record only if the row describes what it prints or who records tips); `scripts/allow.sh` header comment (describes the permission, not the output; unchanged); `scripts/babysit-start.sh` header (names the caller's tips; check, fix only a statement that the manager records them).

Tests: extend `tests/acceptance/test_rebase.py` (`RebaseCase`, `RebaseTest`, `ForkTest`):

- one table row per cell (the behind caller's exit 4 row asserts `action: rebase-agent whole-stack`, which differs from the base's Needs-you handling; script-side it is a line, the launch is manage.md prose) of the mapping above (caller by exit), driving the real exit (0 clean, 3 conflict, 4 mismatch, 1 failure, 2 usage) with the `action:` line asserted as the last stdout line and the only one;
- `--caller behind` fork form exit 4 for each refusal cause: `action: needs-you` last, no push, `checkpoint.json` unchanged; and for a PR stacked on the child: `action: rebase-agent whole-stack`;
- a run without `--caller`: no `action:` line anywhere and `checkpoint.json` byte-identical;
- the head written for each pushed child in a two-child stack, with unrelated keys kept; a partial push (conflict on the second child) writes only the first child's head;
- a pushed child with no graph row, one with an empty `pr` cell, and one whose `pr` cell is not a bare number: stderr line, no write, exit code and `action:` unchanged;
- `--caller behind` with a hex `<old-tip>`, and the fork form with a `--caller` other than `behind`: exit 2, `action: needs-you` as the only stdout line, no `gh` call;
- the `action:` line after a `cleanup:` line (scratch removal fails) and after the signal path;
- a bad `--caller` value: exit 2, empty stdout, no `gh` call.

Existing `test_rebase.py` cases keep their assertions (they run without `--caller`). `tests/acceptance/test_allow_coverage.py` collects the `rebase.sh` call shape from `manage.md`; it must still pass with `--caller` in the call (the existing `rebase.sh *` allow rule matches). Run `bash -n` and `shellcheck -S warning` on the script. No migration and no `stateVersion` bump: no state file format or REPO.md field changes (a head write adds only the existing `openPRs.<PR>.headSha` key).

**Out of scope:** `scripts/state.py` itself and its call-site switches (ENG-246); the reconcile caller's Cases list, `run` step 0, and `reconcile.py` (outline F); `merge.sh qualify` and Auto-merge; any change to the stack check, replay, verify, or push steps; porting `rebase.sh` to Python; `scripts/allow.sh`.

## Diagrams

Changes a control loop's exit handling; path grouped into read, act, record phases, with the new record phase and the `action:` line.

```mermaid
flowchart LR
  subgraph read
    A[parse --caller, args, REPO.md]
    B[scratch checkout, gh pr list, stack check]
  end
  subgraph act
    C[per child: replay, verify, lease push]
    D[print pushed line]
  end
  subgraph record
    E["state.update_checkpoint<br/>openPRs.PR.headSha (graph row gives PR)"]
    F["EXIT trap: cleanup line,<br/>then one action: line"]
  end
  A --> B --> C --> D --> E --> C
  C -->|"stop / success / signal"| F
```

## Acceptance criteria

- [ ] With `--caller`, every (caller, exit) cell of the design table prints its `action:` line (`bookkeeping`, `resync <branch>`, `babysit-start`, `rebase-agent one-pr <branch>`, `rebase-agent from <child>` naming the stopped child, `rebase-agent whole-stack`, `needs-you`), and the line is the last stdout line and the only `action:` line, also when a `cleanup:` line is printed and on a signal exit. A test fails if any cell prints another line, two lines, or the line before the outcome or cleanup line.
- [ ] (respec 1) Exit 1 and a usage error (exit 2 after `--caller` parsed) print `action: needs-you` for every caller, and the exit code is the one the script returns without `--caller`; a `--caller` value outside the six, or one with no value, exits 2 with empty stdout before any checkout or `gh` call. (respec 3) The behind caller's exit 4 prints `action: needs-you` for each refusal cause (one test row per cause: `awaiting_merge`, no row, two rows, CLEAN, unexpected tip, a tip naming no commit), pushing nothing and leaving `checkpoint.json` unchanged, and `action: rebase-agent whole-stack` for another fork-form mismatch (a PR stacked on the child). `--caller behind` without the fork form, and the fork form with any other `--caller`, exit 2 with `action: needs-you` before any checkout or `gh` call; a test fails if either runs the rebase or names a child in a `behind` action line.
- [ ] Each pushed child's `openPRs.<PR>.headSha` equals the SHA on its `pushed` line when the run ends, for a full stack and for a partial one (the children pushed before a conflict, failure, or lease rejection are recorded, the others are not); other keys and other PRs' entries in `checkpoint.json` are unchanged. A test fails if the head is written before the push, or only for the last child, or overwrites other entries.
- [ ] (respec 1) A pushed child with no graph row, with more than one row for its branch, or with a `pr` cell that is not a bare PR number (empty or other text) writes no head and adds no `openPRs` key, prints a stderr line naming the child, and leaves the exit code and `action:` line as they would be otherwise; an unreadable graph or checkpoint does the same.
- [ ] Without `--caller`, stdout, exit code, and `checkpoint.json` (byte for byte) match the base for a clean run, a conflict, a mismatch, and a push rejection; no `action:` line is printed. A test fails if the head is recorded or a line printed without `--caller`.
- [ ] `commands/manage.md` Rebases gives the `--caller` value for each caller, routes exits by one table keyed by the `action:` line, and no longer tells the manager to record the pushed SHAs itself or to route `rebase.sh` exit codes per caller (review reads the prose; the decision lives in the script and the tests above); the reconcile caller's Cases list is untouched. (respec 2) The table's `bookkeeping` row says the Babysitting step still follows for the reconcile caller and not for the Auto-merge caller; the behind caller's exit 4 row launches the rebase agent for the one PR with no old tip, the `behind:` result follows the outcome, and the text states what the agent does for an `awaiting_merge` refusal (pushes nothing, reports failed, row untouched); `agents/rebase.md` carries the matching case. `test_load_budget.py` and `test_allow_coverage.py` pass.
- [ ] (respec 1) Every doc or comment the Scope search names states the changed behavior consistently (the `rebase.sh` header lists `--caller`, the `action:` lines, the head record, and the new exit-path behavior; `agents/rebase.md`, `docs/guide.md`, and `commands/manage.md` Recorded PR head make no statement that the manager records the tips `rebase.sh` pushes, and Recorded PR head names `rebase.sh --caller` among the scripts that write the head).
- [ ] The pre-existing `test_rebase.py` cases pass without an edited assertion; `bash -n` and `shellcheck -S warning` pass on `scripts/rebase.sh`.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-20

- Underspecified: the manage.md Recorded PR head paragraph (outside Rebases) was missed by the docs search; `--caller behind` was not tied to the fork form, leaving `<branch>` undefined for a hex old tip or several children; only an empty `pr` cell counted as no PR.
- Changed: Scope adds the Recorded PR head site (and notes the Auto-merge pin sentence stays true) and Depends on gains ENG-250, which rewrites that paragraph; Scope also makes `--caller behind` and the fork form require each other (usage error, `action: needs-you`), and treats any `pr` cell that is not a bare PR number as no PR; criteria 2, 4, and 7 and the test list follow.
- Branch work: none exists yet (the ticket has not been implemented).

## Re-spec 2 - 2026-12-20

- Underspecified: the behind caller's exit 4 (design row `rebase-agent whole-stack`) had no launch arguments, `behind:` result, or treatment of the script's refusals (`awaiting_merge`, not DIRTY or BEHIND, unexpected tip); the `bookkeeping` row dropped the Babysitting step that the reconcile caller still makes.
- Changed: per owner answer Q218 (B), Scope defines the exit 4 launch (one PR, no old tip, outcomes as exit 3, `behind:` result by outcome), requires the `awaiting_merge` refusal case to be stated in manage.md and `agents/rebase.md`, adds a test row and criterion, and the `bookkeeping` row keeps the Babysitting step for the reconcile caller.
- Branch work: none exists yet (the ticket has not been implemented).

## Re-spec 3 - 2026-12-20

- Owner answer Q219 (A): a refused fork-form PR goes to Needs you and launches no agent; the script decides.
- Changed: the behind exit 4 row splits into refusal (`needs-you`) and other causes (`rebase-agent whole-stack`); criterion 2 and the test list follow; `agents/rebase.md` gains the base-behind mismatch case, which pushes nothing for a refusal.
- Branch work: none; implemented directly on `main` in the owner's session.
