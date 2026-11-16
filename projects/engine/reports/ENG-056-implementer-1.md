# ENG-056 implementer report 1

- Ticket: ENG-056 (Bug, prose only)
- Branch: eng-056-auto-merge-match-head-commit
- Tip: 333fa27d33e0736e6bcf2af6147ffe6861aac1fd
- Base: origin/main at a19f696 (ENG-053 and ENG-054 integrated)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-056-auto-merge-match-head-commit (new; no own-commit check needed)

## Files touched

- commands/manage.md: Auto-merge merge command gains `--match-head-commit <pin>`; new **Head pin** and **Failed merge** paragraphs; failed-merge PR state sentence; rebase pin sentence; `merge-failed` reason class (last) and adjusted class-list lead-in; Batch gate step 5, babysit GREEN, open-PR pass step 3 point at Head pin.
- CHANGELOG.md: Unreleased entry.

## Prose-only Bug record

Scenario: PR qualified at head A (checks-evidence printed `qualified at A`, or recorded head A); a push moved it to B before the merge.

Base prose, commands/manage.md at a19f696 (Auto-merge):

> Merge bottom-up: `gh pr ready <n>`, then `gh pr merge <n> --<method>`, adding `--admin` when `admin`
> is true.

No head is pinned, so the merge lands B unchecked (with `--admin` also bypassing protection). No rule for a non-permission merge failure.

Changed prose:

> Merge bottom-up: `gh pr ready <n>`, then `gh pr merge <n> --<method> --match-head-commit <pin>`,
> adding `--admin` when `admin` is true; the pin stays with `--admin` too. ... its pin is the
> `openPRs.<PR>.headSha` Rebases recorded for its rewritten branch, not the head recorded before the rebase.
> ... A PR whose merge failed (Failed merge) already ran `gh pr ready`, so it is ready for review and
> open; the manager does not re-draft it.

> **Head pin**: `<pin>` is the head the qualifying evidence judged:
> - open-PR pass with `requireChecks` true: the SHA after `qualified at` on the one output line of the
>   `checks-evidence.sh` call that qualified the PR in this pass, taken from that call's own output,
>   never from another call or a later read;
> - Batch gate step 5 and babysit GREEN, whatever `requireChecks` is: the recorded
>   `openPRs.<PR>.headSha` (Recorded PR head, Batch gate). It stays the pin even when `ci-wait.sh`
>   passed on a newer head; GitHub then refuses the merge, which is a failed merge;
> - open-PR pass with `requireChecks` false: the recorded `openPRs.<PR>.headSha`, filled per Recorded
>   PR head when absent, read before the conditions are judged.
>
> The pin is never a head read after the qualifying evidence was taken.

> **Failed merge**: a non-zero exit of `gh pr merge` other than a permission denial (below) means the
> PR is not auto-merged this call. Do not retry it, with or without `--admin`; move on as for a PR that
> does not qualify. After the failure you may read `gh pr view <n> --json headRefOid` once, as a
> diagnostic only: that head is never a pin and is never written to `openPRs.<PR>.headSha`, so a later
> merge of the PR needs fresh qualifying evidence, from a later pass or the next gate. The failure is
> logged under Decline line with the `merge-failed` class; the never-open and repeat rules apply to it as
> to any decline line.

Class list lead-in (was "When several conditions fail, the class is the first that applies in this order, which follows the conditions above:"):

> There is one class per unmet condition or checks-evidence outcome,
> plus `merge-failed`, last, for a merge that ran after every condition held and failed. When several
> apply, the class is the first in this order, which follows the conditions above:

New last class:

> - `merge-failed`: `gh pr merge` exited non-zero for a reason other than a permission denial (Failed
>   merge). The detail is the first line of its stderr, then, when the diagnostic head differs from the
>   pin, `head moved from <pin> to <head>`.

With the changed prose the scenario runs `gh pr merge <n> --squash --match-head-commit A --admin`; GitHub refuses (B != A), the call is a failed merge, not retried, and B is not merged. Same-class repeat scenario: the existing repeat rule compares by class only, so a second `merge-failed` with different stderr/moved head logs no new line; after a `checks-pending` line, a `merge-failed` logs a new one. Line form, never-open rule, and repeat rule are not restated (each still stated once).

Callers: Batch gate step 5 ("each pinned per Auto-merge (Head pin), and log each one that does not, or whose merge fails, per Auto-merge (Decline line)"), babysit GREEN ("merge the PR, pinned per Auto-merge (Head pin), ... or log its decline ... if it does not or its merge fails"), open-PR pass step 3 ("on exit 0, the SHA after `qualified at` in that line is the merge pin (Auto-merge, Head pin)"; "With `requireChecks` false the pass does not call the script, and the pin is the recorded head (Auto-merge, Head pin)"). Open-PR pass step 5 not reworded.

## Doc claims

- `qualified at` SHA: scripts/checks-evidence.sh lines 45 and 58 print `#$pr: qualified at $head (...)` on exit 0.
- `--match-head-commit` exists: `gh pr merge --help` (gh 2.45.0) lists `--match-head-commit SHA`.
- Rebases records the rewritten branch's tip as `openPRs.<PR>.headSha`: manage.md Rebases.
- CHANGELOG sentences restate the manage.md changes above.

## Tests

No unit tests: prose-only change (no code). Mutation checks: n/a.
- lint (commands.lint): pass.
- commands.unit: 71 run, OK (18 skipped, discord.py absent).
- commands.acceptance: 294 run, OK.
- codegen, build: not set.

## Doc grep

`gh pr merge` / auto-merge hits in commands/, agents/, pipelines/, references/, docs/, README: init.md:83, init.md:171, upgrade.md:25/31 (allow rules; `gh pr merge *` covers the flag), retro.md:12, guide.md:103/119/336 (mentions only). None restate the merge command or conditions; no change needed.

## Invariant check

- Merging stays gated: only Auto-merge merges; the change narrows when it merges.
- Rules agree across agents: callers refer to Head pin / Decline line instead of restating.

## Unverified assumptions added

None beyond those the ticket lists.

## Out-of-scope findings

None.

## Status

needs_review
