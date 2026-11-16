# ENG-056: Pin Auto-merge's `gh pr merge` to the head its checks evidence judged

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: standard
- **Risk**: high
- **Invariants**: Merging stays gated; Rules agree across agents
- **Unverified assumptions**: `gh pr merge --match-head-commit <sha>` refuses the merge, with a non-zero exit, when the PR head differs from `<sha>`, also together with `--admin` (gh 2.45 lists the flag; the refusal is GitHub's merge API behavior, which no test here exercises); a refused or otherwise failed `gh pr merge` leaves the PR open and unmerged
- **LOC estimate**: 30 (prose in commands/manage.md Auto-merge, Batch gate step 5, babysit GREEN, open-PR pass step 3; CHANGELOG entry)
- **Depends on**: ENG-054
- **On merge**: none
- **Source**: $FACTORY_DIR/BACKLOG.md standalone bug "gh pr merge without --match-head-commit" (found by ENG-049 tech-lead; the entry is no longer in BACKLOG.md)

## Context

Auto-merge in `commands/manage.md` (section Auto-merge) runs `gh pr ready <n>`, then `gh pr merge <n> --<method>`, plus `--admin` when `admin` is true, and pins no head. Its qualifying conditions are judged at one head: the open-PR pass takes it from `scripts/checks-evidence.sh` (whose one output line reads `#<pr>: qualified at <sha> (...)`), while Batch gate step 5 and babysit GREEN rely on `ci-wait.sh` and the recorded `openPRs.<PR>.headSha` (Recorded PR head). A push between that judgment and the merge lands unchecked, and `--admin` also skips branch protection. The cause is that the Auto-merge prose never names which head the merge must match, and it has no rule for a failed merge other than a permission denial. This change is prose only (no script, migration, or code a test can run), which is also why no test or gate caught it. The same defect reaches every Auto-merge caller: Batch gate step 5, babysit GREEN, and the open-PR pass step 3 (all share the one merge sentence in Auto-merge; `grep` of `gh pr merge` finds no other merge command in commands, agents, pipelines, or scripts).

(respec 2) ENG-053 and ENG-054 (Depends on) rewrite the same Auto-merge, Batch gate step 5, babysit GREEN, and open-PR pass sentences first. This ticket is written against the prose as they leave it:

- ENG-053: Auto-merge says a PR that does not qualify keeps its current state (a draft stays a draft, a PR already ready for review stays ready) and is listed under Needs you with the reason; open-PR pass step 5 states the same keep-its-state rule.
- ENG-054: Auto-merge states once, for all three callers, that a declined PR is logged as `needs-you: #<n> not auto-merged: <reason>`, that such a line is never open (every later Auto-merge consideration re-checks the conditions), and the repeat rule (a new line only when no project run log already holds a decline line for that PR with the same reason as its latest one). The Final summary lists only a PR's latest decline line, once, while the PR is open. Batch gate step 5, babysit GREEN, and open-PR pass steps 3 and 5 point at that rule instead of restating it.

## Scope

- `commands/manage.md` Auto-merge: the merge command carries `--match-head-commit <pin>`, also when `--admin` is added. Define `<pin>` once there, for every caller (respec 1):
  - open-PR pass with `requireChecks` true: the SHA after `qualified at` on the one output line of the `checks-evidence.sh` call that qualified the PR in this pass, taken from that same call's output, never from another call or a later read;
  - Batch gate step 5 and babysit GREEN, whatever `requireChecks` is: the recorded `openPRs.<PR>.headSha`. It stays the pin even when `ci-wait.sh` passed on a newer head; the merge then fails closed (GitHub refuses it) and is handled as a failed merge below;
  - open-PR pass with `requireChecks` false: the recorded `openPRs.<PR>.headSha`, filled per Recorded PR head when absent, read before the qualifying conditions are judged. The pass still pins it.
  - Never a head read after the qualifying evidence was taken, which would defeat the pin.
- Same section, failed merge (respec 1): any non-zero exit of `gh pr merge` other than the permission denial the section already handles means the PR is not auto-merged this call. The manager does not retry, does not add `--admin`, and moves on as for a PR that does not qualify. After the failure it may read `gh pr view <n> --json headRefOid` once as a diagnostic: when that head differs from the pin, the reason says the head moved from the pin to the new head. The diagnostic head is never a pin and is never written to `openPRs.<PR>.headSha`, so a later merge of that PR needs fresh qualifying evidence. A later pass or the next gate re-judges it.
- Same section, logging a failed merge (respec 2): a failed merge is a not-auto-merged outcome logged under ENG-054's Auto-merge rule, not a new line form. Its `<reason>` is the `gh pr merge` stderr first line, plus the head-moved wording when the diagnostic head differs from the pin. ENG-054's never-open rule applies, so the line does not block a later Auto-merge of that PR, which re-checks the conditions with fresh evidence. ENG-054's repeat rule applies unchanged: when the latest decline line for that PR in the project's run logs already has the same reason, the caller logs no new line. Add only what ENG-054 lacks (that a failed merge is such an outcome and what its reason holds); do not restate the line form, the never-open rule, the repeat rule, or the Final summary listing, and do not reword open-PR pass step 5.
- Same section, PR state (respec 2): next to ENG-053's keep-its-state rule for a PR that does not qualify, add the failed-merge case: `gh pr ready` ran before the merge, so a PR whose merge fails is ready for review and open, and the manager does not re-draft it. Leave ENG-053's sentence for a PR that failed a qualifying condition as it is; no sentence may imply a PR whose merge failed is a draft.
- Make Batch gate step 5, babysit GREEN, and the open-PR pass step 3 agree with Auto-merge (Rules agree across agents) on the pin, as they read after ENG-054, including the bottom-up case: after a Rebases rewrite, the next PR's pin is its newly recorded `openPRs.<PR>.headSha`, not the head recorded before the rebase. Each caller refers to the Auto-merge rule rather than restating it.
- Docs that restate the merge command or its conditions: grep `commands/`, `agents/`, `pipelines/`, `references/`, README for `gh pr merge` and "Auto-merge" and fix each statement that omits the head pin or the failed-merge rule. `commands/init.md` and `scripts/allow.sh` allow `gh pr merge *`, which already covers the added flag; no change there. `CHANGELOG.md` Unreleased gets an entry.

**Out of scope:** changing `checks-evidence.sh` or `ci-wait.sh`; ci-wait cost with empty `maxMergeRisk` (ENG-055); the allow.sh upgrade check; a head check for `gh pr ready`; re-drafting a PR whose merge failed; the `not auto-merged:` line form, never-open rule, repeat rule, and Final summary listing (ENG-054); the keep-its-state wording for a PR that does not qualify (ENG-053).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 2) Prose only: Context says so, so this criterion replaces a regression test. Scenario: a PR qualified at head A (checks-evidence printed `qualified at A`, or the recorded head is A) and a push moved it to B before the merge. The corrected prose must make the manager run `gh pr merge` with `--match-head-commit A` (with `--admin` too when `admin` is true), treat GitHub's refusal as not auto-merged this call with no retry, and not merge B. The base prose runs the merge with no pin and lands B. The implementer's report quotes the base prose (file and base SHA, the base being `origin/main` with ENG-053 and ENG-054 integrated) and the changed prose.
- [ ] (respec 1) Auto-merge defines the pin once, for every caller and both `requireChecks` values: the SHA after `qualified at` in the qualifying `checks-evidence.sh` output for the open-PR pass with `requireChecks` true, and the recorded `openPRs.<PR>.headSha` otherwise (filled per Recorded PR head when absent, before the conditions are judged). No caller's prose lets the pin come from a head read after the evidence.
- [ ] (respec 1) Scenario: Batch gate step 5 or babysit GREEN, recorded head A, `ci-wait.sh` passed on a newer head B. The prose makes the merge pin A, so it fails closed and is reported as not auto-merged; it does not re-pin to B.
- [ ] After a rebase of the next PR up the stack, its merge pins its newly recorded head.
- [ ] (respec 2) Any non-permission `gh pr merge` failure is not retried and gets no `--admin` retry in that call. The prose states it is a not-auto-merged outcome logged under the Auto-merge decline-line rule with a reason that carries the stderr first line and, when the diagnostic head differs from the pin, says the head moved from the pin to the new head; that the decline line's never-open and repeat rules apply to it (a second failure with the same reason as the PR's latest decline line logs no new line); and it forbids using the diagnostic head as a pin or recording it as `openPRs.<PR>.headSha`. The line form, never-open rule, and repeat rule are each still stated once in manage.md.
- [ ] (respec 2) The prose states that a PR whose merge failed stays ready for review and open and is not re-drafted, beside the keep-its-state rule for a PR that does not qualify, and no sentence implies a PR whose merge failed is a draft.
- [ ] Every doc that restates the merge command or conditions agrees with Auto-merge; checked by reading each hit of the grep named in Scope, no match count.
- [ ] `CHANGELOG.md` Unreleased records the change.
- [ ] `python3 -m unittest discover -s tests/acceptance` and the lint command still pass.
- [ ] No INVARIANTS.md regressions: no path other than tech-lead and Auto-merge opens, un-drafts, or merges a PR.

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: the pin with `requireChecks` false and for Batch gate step 5 / babysit GREEN when ci-wait judged a newer head; how to read the printed head; detection and handling of a failed merge; the PR's state after `gh pr ready` when the merge fails; whether babysit logs a failed merge.
- Changed: Scope defines the pin per caller and `requireChecks` value, treats every non-permission merge failure alike with a diagnostic-only head read, states a failed-merge PR stays ready and open, and has every caller log `not auto-merged: <reason>`; criteria 2, 3, 5, 6 tagged.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-16

- Underspecified: the ticket ignored ENG-053 and ENG-054, which rewrite the same Auto-merge and caller sentences first; it re-stated ENG-054's decline line form and targeted ENG-053's "stays draft" wording, which no longer exists after them.
- Changed: `Depends on: ENG-054`; Context describes the prose as ENG-053 and ENG-054 leave it; the Logging bullet becomes "a failed merge is logged under the decline-line rule" with the stderr first line and head-moved wording as `<reason>`, never-open and repeat rules applying; the PR-state bullet only adds the failed-merge case beside the keep-its-state rule; criteria 1, 5, 6 tagged.
- No branch work exists yet; nothing to keep or discard.
