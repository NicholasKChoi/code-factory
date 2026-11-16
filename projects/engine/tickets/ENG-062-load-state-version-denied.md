# ENG-062: Say what a pass does when the first state-version.sh call in Load state is denied

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: high
- **Invariants**: Rules agree across agents; State upgrades are never skipped
- **Unverified assumptions**: none
- **LOC estimate**: 20 (prose in commands/manage.md Load state, the Fallback list, and Handoffs; no script or test code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "The first `state-version.sh` call in manage.md Load state (before the lock) can be denied in a drive pass on a repo that has not re-run `allow.sh`" (ENG-051 implementer report, reports/ENG-051-implementer-2.md, Out-of-scope findings)

## Context

The fix is prose only: no script, migration, or code a test can run changes. The implementer's report
quotes the base prose (file and base SHA) and the changed prose; review treats a missing or
non-discriminating record as a `test` finding.

`commands/manage.md`, Load state, runs `bash "${CLAUDE_PLUGIN_ROOT}/scripts/state-version.sh" "$FACTORY_DIR"`
before any lock. The text that follows starts at "When `state-version.sh` exits 1", so it covers exit 0
and exit 1 only. `scripts/state-version.sh` has three exits: 0 current, 1 behind, 2 with `no REPO.md in
<dir>` printed when `$FACTORY_DIR/REPO.md` is missing; under `set -euo pipefail` any other failure is
some other nonzero exit. The Auto-upgrade (`upgrade-plan.sh` denied, step 2), the post-run re-run (step
5, a denied re-run counts as a `required` migration left), and the Fallback's denied-call bullet all
assume the first call already returned. On a repo that has not re-run `scripts/allow.sh` since the
`state-version.sh` rule was added, a headless drive pass is denied on that first call, and nothing says
what it does: it may read the empty result as "current" and run on unupgraded state, or stall.

The three non-0/1 outcomes need different fixes:

- A denied call is a permission gap: plain `allow.sh` fixes it (the Fallback's denied-call bullet,
  `init.md` Permissions).
- Exit 2 is a missing `REPO.md`: `allow.sh` does not fix it; `/code-factory:init` does. `### New project`
  already says what a missing `REPO.md` means ("tell the user to run `/code-factory:init` and stop. Under
  `claude -p`, end with `blocked: new project needs an interactive session`"), but only when
  `$PROJECT_DIR` does not exist. With exit 2 and an existing `$PROJECT_DIR` nothing is said.
- Any other nonzero exit is a script error; the Fallback's "plan error" bullet already handles the
  analogous `upgrade-plan.sh` case by naming the script's message.

The Fallback is introduced as acting on "what `state-version.sh` last reported pending" and tells a
lock-holding pass to release. A first-call failure reports nothing pending and holds no lock, so the
fail-closed rule lives in Load state, and the Fallback's denied-call bullet is only reworded to cover
the first call. The base prose and the earlier ENG-051 and ENG-061 tickets are integrated (TASK-GRAPH
rows), so the text to change is what `origin/main` shows.

The `blocked:` reasons in manage.md are stated inline where each stop is described (Load state
Fallback, New project, Manager lock); no script or test parses them (`git grep` over `scripts/`,
`tests/`, `agents/`, `commands/`, `pipelines/`, `references/` at the base finds only those three lines).

## Scope

- `commands/manage.md`, Load state, right after the `state-version.sh` call and before the exit-1
  paragraph: state what every mode does when that first call does not return exit 0 or 1. The state
  version is then unknown, so the pass fails closed: it runs no auto-upgrade, does no mode work and no
  New project work, takes no lock, and, since no lock is held yet, has nothing to release. Split the
  outcomes (respec 1):
  - **Denied call**: the item names plain `allow.sh` and says the code repo must re-run it, by pointing
    at the Fallback's denied-call bullet rather than stating the command a second time.
  - **Exit 2 (no `REPO.md`)**: the same outcome as New project's missing-`REPO.md` rule (run
    `/code-factory:init`; under `claude -p`, its existing `blocked:` line), whether or not `$PROJECT_DIR`
    exists. State the precedence so the two rules cannot disagree: either Load state defers to New
    project's rule for exit 2, or New project's rule is reworded to cover both; do not state the rule
    twice with different text.
  - **Any other nonzero exit**: the item names the script's printed message, as the Fallback's plan-error
    bullet does for `upgrade-plan.sh`.
- How the pass ends, for the denied call and the other-nonzero case (respec 1):
  - Under `claude -p` with `questionBoard` true: file the item as a handoff (Mode: `drive`, Handoffs) at
    once before the pass stops, then end with a `blocked:` reason line.
  - Under `claude -p` with `questionBoard` false: file nothing; end with the same `blocked:` reason line
    and put the item in the final output.
  - Interactive session: tell the user the item and stop.
  - The `blocked:` reason names the failed state-version check and is distinct from
    `blocked: state upgrade required` (whose `/code-factory:upgrade` advice does not apply to an unknown
    version). The implementer picks its wording, and may use one reason for both cases or one each.
- `status` mode, which only reports: reports the outcome (the denial with the `allow.sh` command, the
  missing `REPO.md` with `/code-factory:init`, or the script's message) in place of a version, and goes on
  with the rest of its read-only report.
- `commands/manage.md`, Fallback, the bullet that begins "a denied `upgrade-plan.sh` or
  `state-version.sh` call" (respec 1): reword it so it reads as covering a denied `upgrade-plan.sh` or
  `state-version.sh` call including Load state's first call, keeping the command it gives. Do not
  reword the Fallback's intro or its lock-release sentence to cover the first call.
- `commands/manage.md`, Mode: `drive`, Handoffs (respec 1): its list of what is filed "at once before the
  pass stops (Load state)" names only a required upgrade left pending; extend it so a first-call failure
  item is filed at the same point. Every other place in manage.md that lists the `blocked:` reasons or the
  Load-state stops gets the new reason; the base has none beyond the three inline lines (see Context), so
  grep again after the edit.
- Check that `commands/init.md`'s `state-version.sh` line still agrees (it runs in an interactive init and
  says what exit 1 means; it needs no change unless it states a rule this contradicts).

**Out of scope:** a denied `upgrade-plan.sh` call or re-run (already covered); `allow.sh` and
`state-version.sh` themselves; making the first call unnecessary.

## Diagrams

The change adds failure branches to the manager's Load state control flow, ahead of the lock.

```mermaid
flowchart TD
  A[Load state: state-version.sh first call] -->|exit 0| M[mode work]
  A -->|exit 1| U[auto-upgrade or Fallback, existing]
  A -->|denied| D[fail closed: no upgrade, no lock, no mode work; item names allow.sh via Fallback bullet]
  A -->|exit 2, no REPO.md| N[New project's missing REPO.md rule: /code-factory:init]
  A -->|other nonzero| E[fail closed; item names the script's message]
  D --> S{session}
  E --> S
  S -->|claude -p, questionBoard true| H[file handoff item, end blocked: new reason]
  S -->|claude -p, questionBoard false| B[end blocked: new reason, item in output]
  S -->|interactive| I[tell user, stop]
  S -->|status mode| R[report outcome in place of version, continue read-only report]
```

## Acceptance criteria

- [ ] Input scenario: a drive pass (`claude -p`, `questionBoard` true) on a repo whose allow rules lack
      `state-version.sh`, where the Load state `state-version.sh` call is denied. The base prose gives no
      instruction for it. The corrected prose makes the pass run no auto-upgrade and no mode work, file a
      handoff item that names plain `allow.sh`, and end with a `blocked:` reason that names the failed
      state-version check and is not `state upgrade required`; it never lets a denied or empty result read
      as a current state version. (respec 1)
- [ ] Input scenario: the same denial under `claude -p` with `questionBoard` false. The corrected prose
      makes the pass file no board item and end with the same `blocked:` reason, the `allow.sh` item in its
      final output. (respec 1)
- [ ] Input scenario: the first call exits 2 (no `REPO.md`) while `$PROJECT_DIR` exists. The corrected
      prose sends the owner to `/code-factory:init`, not to `allow.sh`, with the same outcome New project
      gives a missing `REPO.md`, and the two rules do not state different outcomes. (respec 1)
- [ ] Input scenario: the first call exits with another nonzero code. The corrected prose makes the pass
      fail closed and its item name the script's printed message. (respec 1)
- [ ] Each first-call failure path states that no lock is held yet, so nothing is released. (respec 1)
- [ ] `status` mode states an outcome for each first-call failure (reports it in place of a version and
      continues its read-only report).
- [ ] The Fallback's denied-call bullet covers Load state's first call, and its intro and lock-release
      sentence are unchanged; Handoffs names the first-call failure item among those filed before the pass
      stops in Load state. (respec 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: exit 2 was lumped with a denial under the `allow.sh` item; the `blocked:` reason, the
  `claude -p` with `questionBoard` false path, and where the rule lives (Load state vs the Fallback) were
  left open; Risk understated a Load state control-flow change.
- Changed: split denied / exit 2 (defers to New project's `/code-factory:init` rule) / other nonzero
  (script's message); require a distinct `blocked:` reason and update Handoffs; rule in Load state, Fallback
  bullet only reworded; Risk `high`; diagram added; report-quote requirement moved to Context.
- No branch work exists for this ticket.
