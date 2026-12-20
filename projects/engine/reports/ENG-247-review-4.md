# ENG-247 review 4

- Branch `eng-247-batch-gate-routing-tables`, tip `ff653878e41c7c6a0d32673ecf47b6034b351107`, base `origin/main` (2489f11). Full review (first review of this ticket), Type Chore.
- Diff: `commands/manage.md` only (+96 / -119).

## Blocking findings

1. `commands/manage.md:1690-1693` - contract (text) - The new text says "Every other member, an update task with no member above it or only new tasks above it included, is trimmed", and the next sentence says "The brief names each `skip` member (step 1 Risk) as not trimmed". The base read "Every other member follows the rest of this step" and "It trims only `trim` members (step 1 Risk)", and the rewrite dropped that sentence. `scripts/batch-risk.sh:10,39` marks every non-high member `skip`, so in any batch with a standard or low member that has no update task above it, the two sentences contradict each other. The new text no longer says the trim/skip mark wins, so a manager writing the brief can follow the first sentence and tell simplify to trim a `skip` member. That breaks the base route (criterion 3) and contradicts `batch-risk.sh` and the `simplify-proof.sh` header (`skip`: simplify did not run `/simplify` on it). Direction: replace the two sentences "Every other member, an update task with no member above it or only new tasks above it included, is trimmed; an update task's trim is a commit on its tip, so tech-lead's plain push of it is a fast-forward. The brief names each `skip` member (step 1 Risk) as not trimmed, but still rebased onto a moved member below it." with exactly:
   "Every other member, an update task with no member above it or only new tasks above it included, is trimmed, except that the brief names each `skip` member (step 1 Risk) as not trimmed but still rebased onto a moved member below it; an update task's trim is a commit on its tip, so tech-lead's plain push of it is a fast-forward."
   Facts that must survive: an update task with no member above it or only new tasks above it is among the members trimmed; `skip` members (step 1 Risk) are named in the brief as not trimmed; a `skip` member is still rebased onto a moved member below it; an update task's trim is a commit on its tip; tech-lead's plain push of it is a fast-forward.

## Acceptance criteria

1. Pre-existing tests keep their assertions; `test_load_budget.py` and `test_allow_coverage.py` pass: **pass**. The diff touches no test. I ran both in the scratch as part of `commands.lint`: 4 OK and 19 OK.
2. About 2.7 KB smaller, with byte counts recorded: **pass, with a note**. The implementer's report records them: steps 2 to 4 went from 13052 to 10906 B, Stale PR body from 1920 to 1679 B (with its trailing head-moved paragraph), and the whole file from 178617 to 176230 B. I measured the same deltas at 2489f11 vs the tip (steps 2 to 4 -2146 B, Stale PR body -241 B, file -2387 B). That is 2.39 KB, 313 B short of 2.7 KB. I count it as "about" but note the shortfall against the design's 14.5 KB Batch gate target (Non-blocking notes).
3. Every base outcome route of steps 2 to 4 has exactly one statement: **fail**, on finding 1 (the trim/skip rule for members with no update task above them). I compared every other route against the base text, one by one, and each holds:
   - simplify-proof exits 0, 3, 4, 2/other: each is in the exit table. Recording the tips on every path is in the Proof check preamble.
   - A failed fetch or rebase stops the batch, in the first run and the relaunch, and this stop wins over `relaunch`: stated once.
   - `simplify: none` and the brief's contents (unchanged lines) hold. So do the fork-point recipe, the rebase abort, the skipped-trim rule for members with an update above, and the base-only branch not being in the brief. The relaunch brief and "never a second relaunch" hold too.
   - Suite: PASS, each `fail:` class, BLOCKER, and `environment: mismatch` are each one table row, and "No PRs on a red suite" is kept.
   - Re-check: no move, the moved top-of-stack whose own-commit check passes, a moved task with members above it or a failed own-commit check, and a non-zero exit including 4 are each a row. Rerunning the suite at most once with no second re-check is kept.
   - Tech-lead: OPENED, NEEDS_HUMAN_REVIEW with and without a push, NEEDS_SPEC, NOT_LINEAR, and EMPTY are each a row. Both NEEDS_HUMAN_REVIEW stops cover batch members only. The update-rewrite-failed case goes to Stale PR body. The two "rebase PRs above, else babysit once per stack" passages merged into **Stack start**, which the OPENED and after-push rows both point to. **Record origin's tip** keeps its rule.
   - Stale PR body: all five call points keep their subcommands.
4. The simplify brief still bars deleting or merging a rule, exception, or pointer sentence in `agents/`, `commands/`, `pipelines/`, or `references/`: **pass**. The sentence is in the unchanged brief lines of step 2 (`commands/manage.md` step 2 first paragraph).
5. No longer restates proof line kinds, `missing`/`rerun`/`rebase` output lines, or `stale-body.sh` per-subcommand behavior, and points to the headers: **pass**.
   - The proof form is now "in the form the header of `simplify-proof.sh` defines", and that header (lines 9-12) defines the three kinds.
   - Exit 4 names "each member the script reports without proof", which matches the header's `missing` definition.
   - `rerun`/`rebase` lines are named only where the manager maps them to `trim`/`skip` in the relaunch call. That is the manager's action, not a restated definition.
   - Stale PR body drops the file path, the "checks every PR with an item" detail, and the log append detail, all of which the `stale-body.sh` header (lines 9-41) carries. "its header is the contract" is kept.
   - "`checkout.sh`'s header explains the replay guard" is true (`scripts/checkout.sh:15-19`, and exit 4 at lines 100-102).
6. No INVARIANTS.md regressions: **fail**, on "Rules agree across agents" (finding 1).

Chore check: no behavior the owner sees changes, apart from the finding-1 contradiction, which the fix removes. No pre-existing test assertion changes, and no script or test changes.

## Invariants touched

- Rules agree across agents: does not hold, until finding 1 is fixed (the contradiction with `batch-risk.sh` and the `simplify-proof.sh` header). Every other reader stays true:
  - `agents/tech-lead.md:116` ("manage.md Batch gate, Stale PR body")
  - the `scripts/stale-body.sh:2` and `scripts/simplify-proof.sh:2` headers
  - `commands/manage.md:1979` ("the no-blockers path and the non-fast-forward path", which the OPENED row and the after-push row still state)
  - the headings `Batch gate`, `Proof check`, `Record origin's tip`, and `Stale PR body`, which are kept in place.
- Merging stays gated: holds. The diff adds no `gh pr create`, `ready`, or `merge` call.
- Plugin paths stay portable: holds. Every script path in the changed text is `${CLAUDE_PLUGIN_ROOT}/...`.

## Spec checklist

- Key surfaces: the `batch-risk.sh` output (simplify run/none, trim/skip) is read the same way, apart from finding 1. Pass otherwise.
- Out of scope: no change to step 1, step 5, Recorded PR head, any script, or any test. Pass.
- Open questions: none answered. Pass.
- Engine invariants: as above.

## Bot reconciliation

`REPO.md` has no `reviewBot` block. No bot ran.

## Lint

I ran `commands.lint` in full in the scratch through `run.sh`: `bash -n`, `py_compile`, shellcheck (or its skip note), allow coverage, load budget, and `migration-check.sh`. It exited clean with no issues.

## Mutation record

I ran `mutation-items.sh check <task checkout> main ENG-247-implementer-3.md`. It printed nothing and exited 0: there are no items (prose only) and the hash is current. No implementer test exists to check.

## UI inspection

Not run. The diff changes no UI, and `commands.preview` is empty.

## Non-blocking notes

- `commands/manage.md:1804-1807` (Stale PR body): with the saved path dropped, "Never delete such a file" relies on "it saves the body" for its antecedent. The header names the file (`reports/pr-<n>-stale-body-<k>.md`), so it is readable. Adding "a saved-body file" would make it explicit.
- `commands/manage.md:1782` (Record origin's tip): "on either path" lost its gloss "(no blockers, or a non-fast-forward stop)". The two table rows that record pushed heads make it inferable.
- These base facts were dropped. None changes a route, and each follows from the script or the surrounding text:
  - "the member above [a base-only branch] is simplified with nothing to rebase onto";
  - "The rebase then rewrites only new tasks' branches", and an update trim "still descends from `origin/<branch>`";
  - "reported with its message" for a failed simplify `checkout.sh fetch`;
  - the relaunch's "A cause under Needs you is filed on the board". Handoffs at `commands/manage.md:1415` still files every Needs you item in a drive pass, and exit 4/2 stops now say only "under Needs you".
- Byte target: the cut is 313 B short of the ticket's 2.7 KB. The design's Batch gate target (14.5 KB, design/M6.md line 249) now leans on the step 1 ticket or headroom to cover it. Note it for the M6 budget owner. Finding 1's replacement is about the same length as the text it replaces (one sentence absorbs another).

## Coverage

- Files reviewed: `commands/manage.md` in full for steps 2 to 4, Recorded PR head, Stale PR body, and every in-file pointer to them; the `scripts/simplify-proof.sh`, `scripts/stale-body.sh`, `scripts/checkout.sh`, and `scripts/batch-risk.sh` headers; `agents/tech-lead.md` pointers; design/M6.md byte targets.
- I could not review: nothing.
- REPO.md Review checklist:
  - Every diff: no REPO.md field or state format change, plugin paths hold, and rule consistency is checked above.
  - Engine prompts: each step keeps its runner and its inputs.
  - Scripts, Bot, and Hook: not touched.

## Required fixes

- [ ] commands/manage.md:1690 - (text) Replace "Every other member, an update task with no member above it or only new tasks above it included, is trimmed; an update task's trim is a commit on its tip, so tech-lead's plain push of it is a fast-forward. The brief names each `skip` member (step 1 Risk) as not trimmed, but still rebased onto a moved member below it." with exactly:
  "Every other member, an update task with no member above it or only new tasks above it included, is trimmed, except that the brief names each `skip` member (step 1 Risk) as not trimmed but still rebased onto a moved member below it; an update task's trim is a commit on its tip, so tech-lead's plain push of it is a fast-forward."

## Verdict
verdict: REQUEST_CHANGES
tip: ff653878e41c7c6a0d32673ecf47b6034b351107
text-only: yes
