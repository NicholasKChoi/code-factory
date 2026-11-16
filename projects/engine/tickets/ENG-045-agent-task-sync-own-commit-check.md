# ENG-045: Give agents that sync a task checkout the own-commit check

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 50 (prompt text: references/common.md Checkouts, agents/implementer.md and agents/docs.md Checkout and branch, commands/manage.md Batch gate steps 1 and 4, CHANGELOG.md)
- **Depends on**: none
- **On merge**: none
- **Source**: line 15 of BACKLOG.md (found by the ENG-036 implementer and spec-gate); discovery follow-up on rework calls: the BACKLOG.md item on a replay inside an agent's own `checkout.sh task` call

## Context

`scripts/checkout.sh task` on an existing checkout now rebases local-only commits onto a moved `origin/<branch>` (dropping ones patch-identical to origin) instead of exiting 4, and it prints `updated <path> <sha>` for a fast-forward and a replay alike. The manager guards its own sync calls with a pre-call record and an own-commit check (commands/manage.md, Batch gate step 1, "Own-commit list" and "Own-commit check"); the agents that call `checkout.sh task` themselves have no such check, so a replay on a rework pass (origin moved by a babysitter fix or rebase cascade) silently rewrites or drops the task's commits. This is a chore: no behavior the owner sees changes except that a replay that altered the task's own commits now stops the agent instead of passing unnoticed.

A replay needs an `origin/<branch>` the checkout held before the call: `guard_replay` in `scripts/checkout.sh` exits 4 when `cmd_task` found none (`prev` empty), so with no prior `origin/<branch>` the call can only fast-forward, reset to origin, or leave the branch alone, none of which rewrites a local commit. Task branches stay off origin until tech-lead pushes them, so an implementer or docs rework pass before the first push meets exactly that case.

## Scope

- Agents that get the rule: `agents/implementer.md` and `agents/docs.md`, section "Checkout and branch" (both run `checkout.sh task` "on the first pass and on rework alike", so the checkout may already exist). Agents that stay unchanged: `agents/acceptance-test.md` (calls `checkout.sh task` only when the task checkout is missing, so nothing exists to replay) and `agents/debugger.md` (makes a new `debug/<id>` branch off `origin/<baseBranch>`). Any other agent the implementer finds calling `checkout.sh task` on a checkout that may already exist gets the rule too.
- `references/common.md` Checkouts holds the one generic definition, which every agent loads:
  - **Pre-call record**, taken in the task checkout before the call when the checkout exists and holds `origin/<branch>`: the branch tip and the own-commit list, against `origin/<branch>` as the checkout holds it before the call fetches.
  - **Own-commit list**: the ordered patch-ids of `origin/<branch>..<branch>`, taken with the `set -o pipefail && git -C <task checkout> log -p --reverse origin/<branch>..<branch> | git patch-id --stable` pipeline that manage.md uses today (moved, not copied).
  - **Own-commit check**: compare the pre-call list with the list taken after the call against the fetched `origin/<branch>`; equal passes, unequal (a commit changed, dropped, or added) fails, and a failed command while taking either list fails.
  - **Generic skips**: no pre-call record and no check when the checkout did not exist before the call, or existed without an `origin/<branch>` ref (no replay can happen then; see Context); no check when the post-call tip equals the pre-call tip.
  - The note that a patch-id hashes context lines, so a rebase onto a base that changed lines next to the task's hunks fails the check without a conflict, and that this stop is expected and fail-safe (moved from manage.md).
- `agents/implementer.md` and `agents/docs.md` "Checkout and branch": point to that definition, and say a failed check ends the run as `blocked`, reported like the non-zero-exit stop beside it (status `blocked` with a message) that names the branch, the pre-call tip, and that the sync changed its own commits.
- `commands/manage.md` Batch gate step 1: replace its own definitions of the pre-call record, own-commit list, and own-commit check with a pointer to `references/common.md` Checkouts, and keep only the manager's additions: the extra skip when the post-sync tip equals the PR's recorded head; a failed check is a human-stop (task stays `tested`, leaves the batch, nothing pushed, Needs you naming the branch and that the sync changed its own commits); its dependents leave the batch as for a stopped sync. Step 4's re-check ("as in step 1") points at the same definition. The manager's behavior does not change.
- `agents/tech-lead.md` push step describes the manager's sync and human-stop; confirm it still reads correctly after the move and change it only if it no longer does.
- `CHANGELOG.md` `## Unreleased`: one entry (merge into an existing entry on the same checkout-sync behavior if one fits).
- Docs check: grep `docs/guide.md`, `README.md`, and `pipelines/` for statements about who checks own commits on a sync; fix any that say only the manager does. Scope names no replacement text.

**Out of scope:** changing `scripts/checkout.sh` or its output (an `updated` line stays one form for ff and replay); the stacked-case replay and `guard_replay` message items in BACKLOG.md; the manager's Batch gate behavior.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/implementer.md` and `agents/docs.md` each tell the agent to take the pre-call record before `checkout.sh task` and run the own-commit check after it, and say a failed check (unequal lists or a failed list command) ends the run as `blocked` naming the branch, the pre-call tip, and that the sync changed its own commits. `agents/acceptance-test.md` and `agents/debugger.md` have no diff. (respec 1)
- [ ] The definition in `references/common.md` says the check is skipped when the checkout did not exist before the call, when it held no `origin/<branch>` before the call, and when the tip did not move; a list command can only fail the check when `origin/<branch>` existed before the call. (respec 1)
- [ ] The own-commit list pipeline (`git log -p --reverse origin/<branch>..<branch>` piped to `git patch-id --stable`) appears in `references/common.md` and in no file under `agents/` or `commands/`; `commands/manage.md` Batch gate steps 1 and 4 refer to the `references/common.md` definition. (respec 1)
- [ ] `commands/manage.md` Batch gate still states the manager-only rules: the skip when the post-sync tip equals the PR's recorded head, the human-stop with Needs you naming the branch, and dependents leaving the batch. (respec 1)
- [ ] The patch-id context-line note is in `references/common.md`. (respec 1)
- [ ] No doc or prompt (`docs/guide.md`, `README.md`, `pipelines/`, `agents/`, `commands/`, `references/`) says that only the manager checks own commits on a sync.
- [ ] `scripts/checkout.sh` and its acceptance tests are unchanged, and pre-existing tests keep their assertions.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: no skip for a checkout without a prior `origin/<branch>` (would block every pre-push rework pass), no split between the generic definition and the manager's additions, criterion 1 open-ended, criterion 3 unverifiable.
- Changed: added the no-origin skip (grounded in `guard_replay`), split common.md (generic definition, skips, patch-id note) from manage.md (recorded-head skip, human-stop, dependents), named the agents that change and the two that stay unchanged, and rewrote criteria 1-3 as checks you can run, plus two new ones.
- Existing branch work: none recorded; nothing to keep or discard.
