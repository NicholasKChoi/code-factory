# ENG-056 review 1

- Branch: eng-056-auto-merge-match-head-commit, tip 333fa27
- Base: origin/main a19f696 (merge-base matches)
- Mode: full review (first review)
- Verdict: **REQUEST CHANGES**

## Blocking findings

1. `commands/manage.md:1128-1130` - contract (text) - The Head pin bullet for Batch gate step 5 and
   babysit GREEN uses the recorded `openPRs.<PR>.headSha` with no rule for when it is absent, while
   acceptance criterion 2 says the recorded head is "filled per Recorded PR head when absent, before the
   conditions are judged" for every caller except the open-PR pass with `requireChecks` true. The
   diff puts that fill clause only on the open-PR pass `requireChecks` false bullet (line 1131-1132).
   Recorded PR head (line 1039-1041) fills an absent value only "before step 1 decides" in the Batch
   gate, and Mode `babysit <PR>` (line 1192 on) has no fill step, so a `babysit <PR>` the user starts
   by name on a PR with no recorded head reaches GREEN with an empty pin. `gh pr merge
   --match-head-commit ""` pins nothing (gh sends the expected head only when the value is non-empty)
   or errors; either way the prose does not say which head is pinned, and in the first case the
   original bug (an unpinned merge, with `--admin` skipping protection) returns on that path.
   Direction: replace the bullet text

   > - Batch gate step 5 and babysit GREEN, whatever `requireChecks` is: the recorded
   >   `openPRs.<PR>.headSha` (Recorded PR head, Batch gate). It stays the pin even when `ci-wait.sh`
   >   passed on a newer head; GitHub then refuses the merge, which is a failed merge;

   with

   > - Batch gate step 5 and babysit GREEN, whatever `requireChecks` is: the recorded
   >   `openPRs.<PR>.headSha` (Recorded PR head, Batch gate); babysit fills it per Recorded PR head
   >   when absent, before its first `ci-wait.sh` call. It stays the pin even when `ci-wait.sh`
   >   passed on a newer head; GitHub then refuses the merge, which is a failed merge;

   and the sentence "The pin is never a head read after the qualifying evidence was taken." with

   > The pin is never empty, and never a head read after the qualifying evidence was taken.

   Facts the replacement keeps: the recorded `openPRs.<PR>.headSha` is the pin for both callers;
   whatever `requireChecks` is; the (Recorded PR head, Batch gate) pointer; it stays the pin when
   `ci-wait.sh` passed on a newer head; GitHub refuses the merge, which is a failed merge; the pin is
   never a head read after the evidence. Filling before the first `ci-wait.sh` call keeps the fill
   ahead of the evidence, so it does not conflict with that last rule.

## Spec gaps

None.

## Acceptance criteria

1. Prose-only record (scenario, base prose with file and base SHA, changed prose): **pass**. The
   implementer report quotes `commands/manage.md` at a19f696 ("Merge bottom-up: `gh pr ready <n>`,
   then `gh pr merge <n> --<method>`, adding `--admin` when `admin` is true.") which matches the base
   in the diff and pins nothing, so the base prose does not already give the right behavior; the
   changed prose runs `--match-head-commit <pin>` with `--admin` too, and Failed merge forbids retry.
2. Pin defined once for every caller and both `requireChecks` values: **fail**, finding 1 (no fill
   when absent for Batch gate / babysit GREEN). The rest holds: open-PR pass `requireChecks` true takes
   the `qualified at` SHA from that call's own output (manage.md:1125-1127, step 3 at 837-838, matches
   `scripts/checks-evidence.sh:45,58` output); no caller derives the pin from a later read (1134).
3. Batch gate / babysit GREEN with recorded A, ci-wait passed on B: **pass** (manage.md:1128-1130 pins
   A, refusal is a failed merge, no re-pin; the diagnostic head is never a pin, 1138-1139).
4. After a rebase, the next PR's pin is its newly recorded head: **pass** (manage.md:1116-1118;
   Rebases at 1188-1189 records the rewritten tip as `headSha`).
5. Failed merge, class, logging, repeat: **pass**. No retry, no `--admin` retry (1137); `merge-failed`
   class last in the list (1166-1168); lead-in now names it alongside unmet conditions and
   checks-evidence outcomes (1152-1154); detail is stderr first line then `head moved from <pin> to
   <head>`; never-open and repeat rules applied by reference (1141-1142), not restated; the repeat rule
   compares by class (1170), so a second `merge-failed` logs nothing and a `merge-failed` after a
   `checks-pending` line logs a new one. Line form, never-open rule, repeat rule each stated once.
6. Failed-merge PR stays ready and open, not re-drafted, beside the keep-its-state rule: **pass**
   (1118-1121). "move on as for a PR that does not qualify" (1137) and open-PR pass step 5 "keeps its
   current state" do not imply a draft, since the current state after `gh pr ready` is ready.
7. Docs that restate the merge command or conditions agree: **pass**. Read each hit of `gh pr merge`
   and auto-merge in commands/, agents/, pipelines/, references/, README.md, docs/: upgrade.md:25,31
   and init.md:83,171 (allow rules and the `requireChecks` offer), retro.md:12, guide.md:103,119,336
   (mentions). None restates the command or the conditions.
8. CHANGELOG Unreleased entry: **pass**; its sentences match the manage.md changes.
9. Acceptance and lint pass: lint **pass** (ran `commands.lint`, exit 0, shellcheck present and clean).
   Acceptance: **unverified** by me (review runs no acceptance tests); the implementer records 294 run,
   OK, and the diff touches no script or test.
10. No INVARIANTS regression: **pass**; no new gh pr create/ready/merge call outside Auto-merge.

## Invariants touched

- Merging stays gated (Paths: commands/manage.md): holds. The only merge call is still in Auto-merge;
  the change narrows when it merges.
- Rules agree across agents: holds apart from finding 1. Batch gate step 5 (1029-1031), babysit GREEN
  (1220-1222), and open-PR pass step 3 (837-842) each point at Head pin and Decline line rather than
  restating; babysitter.md and rebase.md still say they never merge or un-draft; the manage.md rule
  list at 1254 still says merges happen only under Auto-merge.
- Plugin paths stay portable: no new paths.

## Bot reconciliation

No `reviewBot` block in REPO.md; section skipped.

## Non-blocking notes

- manage.md:1153-1154: "When several apply, the class is the first in this order, which follows the
  conditions above" - `merge-failed` follows no condition above. Harmless, since it can only apply when
  every condition held.
- manage.md:1151-1152: "then any detail (for the open-PR pass, the `checks-evidence.sh` output
  line)" reads as if an open-PR pass `merge-failed` line carried the checks-evidence line; the
  `merge-failed` bullet's own detail rule settles it, so not a contradiction.

## Coverage

- Files reviewed: commands/manage.md (whole Auto-merge, Recorded PR head, Rebases, babysit mode,
  open-PR pass, Handoffs, Final summary decline listing), CHANGELOG.md, scripts/checks-evidence.sh
  (output format), grep of agents/, commands/, pipelines/, references/, templates/, docs/, README.md
  for merge, un-draft, and decline-class statements.
- REPO.md Review checklist: Every diff (no REPO.md field change, no migration needed, CHANGELOG
  present, rule-consistency grep done) and Engine prompts (each new step traced to the manager; the
  `gh pr view` diagnostic and pin need no new input; the only gap found is finding 1) applied.
- spec-checklist items applied: Contracts, Scope, Naming (`merge-failed` names the cause), Engine
  invariants. No Out of scope item implemented; no open question answered.
- Commit message carries no ticket id or factory pointer.
- No UI; inspection not applicable. No REVIEW.md in the repo. LSP not used (prose diff).
- Not verified: GitHub's refusal behavior for `--match-head-commit` with `--admin` (ticket's
  Unverified assumptions).
