# ENG-137: In a drive pass, babysitting waits on CI in the foreground under a bound

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents (`commands/manage.md` states babysit and the drive-pass launch rule in several places; each must read the same); Merging stays gated (`commands/manage.md` matches its `Paths:`; the change adds no PR open, un-draft, or merge step and keeps babysit GREEN merging only through Auto-merge); Plugin paths stay portable (any script path the prose names stays `${CLAUDE_PLUGIN_ROOT}/...`)
- **Unverified assumptions**: none
- **LOC estimate**: 30 (`commands/manage.md` Mode `drive` intro, Batch gate babysit start, Mode `babysit` first wait and restarts, about 25; `CHANGELOG.md` entry)
- **Depends on**: none
- **On merge**: none
- **Source**: follow-up of ENG-122 (the same loss for a shell command); GitHub issue #179

## Context

In a drive pass (`CODE_FACTORY_DRIVE_PASS=1`, so each `drive once` and `drive-loop.sh` pass) `claude -p` ends the session when the manager's turn ends and kills what still runs in the background, as ENG-122 fixed for agents. `commands/manage.md` Mode `drive` ("start babysitting ... without blocking on it"), the Batch gate step that starts babysitting after a push, and Mode `babysit` ("Wait with a background shell command", `ci-wait.sh` with `run_in_background`) still start the CI wait in the background in such a pass, so the wait dies with the session and no GREEN record or babysitter launch follows. The change is prose only (no script, migration, or code a test can run); the existing foreground bounded wait, `scripts/checks-evidence.sh` (used by the open-PR pass, exit 0 qualified, 124 pending at the bound, other non-zero a failed or missing check), is reused unchanged.

Docs: `docs/guide.md` Delivery (its flow diagram shows the CI wait and the babysitter; it says nothing of drive passes, so it matches the intended behavior)

## Scope

- `commands/manage.md`, Mode `babysit <PR>` and the places that start babysitting (Mode `drive` intro, "without blocking on it"; Batch gate, the step that starts babysitting after a push and the stop path that also starts it): in a drive pass (`CODE_FACTORY_DRIVE_PASS=1`) the babysit CI wait is not a background shell command. It runs in the foreground, bounded, as the open-PR pass's checks step does it: `checks-evidence.sh` with the project dir and the PR's recorded head, at the script's default bound (300 s, no bound argument), with the Bash tool timeout above it (6 minutes); the pass does not end its turn while it runs. Exit 0 records GREEN as babysit does today. Exit 124 (still pending at the bound) ends babysitting of that PR for this pass with no GREEN record and no babysitter launch; the later open-PR pass re-checks it. Any other non-zero exit launches the babysitter as today (in the foreground, per the ENG-122 rule). The interactive and single-session `drive` behavior (background wait, a notification wakes the session) stays as today.
- (respec 1) The rule covers every start of the CI wait in Mode `babysit`, not only the first: the first wait (the "Wait with a background shell command" sentence and the `ci-wait.sh` block marked `# run_in_background`), the restart after a babysitter PENDING, RERAN, or FIXED verdict ("then start `ci-wait.sh` again"; after FIXED, on the new recorded head), and the restart from a tech-lead update push after an ESCALATE with a scoped defect ("restart babysitting from that push"). Each restart in a drive pass is the same foreground, bounded call with the same exits; a 124 on a restart ends babysitting of that PR for the pass like a 124 on the first wait.
- The `lock.sh --wait` background acquire (Locking section) is left alone: `drive-loop.sh` holds the lock for its passes, so it returns `ACQUIRED` at once.
- Statements of the babysit wait elsewhere stay consistent: search `commands/`, `pipelines/`, `agents/`, and `references/` for `ci-wait.sh`, `run_in_background`, and `babysit` and fix any that contradict the rule. Examples to read: the "Skip in-flight babysitting" step of the open-PR pass, `agents/babysitter.md`, `pipelines/standalone.md`.
- Tests: none exist for prompt wording and none are added; existing tests are unaffected (none pin `commands/manage.md` babysit text).
- `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** `scripts/ci-wait.sh` and `scripts/checks-evidence.sh` behavior; a drive-loop check for unfinished background shell commands; the `lock.sh --wait` background call; interactive and single-session `drive`; milestone stacks (a drive pass picks standalone and docs work, which never stacks).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Prose-only fix, so the implementer's report quotes the base `commands/manage.md` prose (file and base SHA) and the changed prose. Scenario: a `drive once` pass (`CODE_FACTORY_DRIVE_PASS=1`, `babysit` true) pushes a standalone PR. The corrected prose directs a foreground, bounded CI wait (exit 0 records GREEN, 124 ends babysitting for the pass with no GREEN and no babysitter, any other non-zero launches the babysitter) and does not direct a background shell command or ending the turn while it runs; the base prose directs `ci-wait.sh` as a background shell command.
- [ ] (respec 1) Scenario: in a drive pass, the first wait above exits non-zero and the babysitter returns RERAN (and, separately, FIXED with a new SHA). The corrected prose directs the restarted wait as the same foreground call at the script's default bound with the Bash tool timeout above it, and a 124 on that restart ends babysitting of the PR for the pass with no GREEN record and no babysitter launch; the base prose directs "start `ci-wait.sh` again" with no foreground or bound. The implementer's report quotes the base and changed restart prose.
- [ ] (respec 1) The drive-pass wait names its bound: the script's default (300 s) with a Bash tool timeout above it (6 minutes), matching the open-PR pass's checks step.
- [ ] Outside a drive pass, the same prose still directs the background wait with a notification (the interactive path is unchanged).
- [ ] No file under `commands/`, `pipelines/`, `agents/`, or `references/` states a babysit wait rule that contradicts the drive-pass rule (checked by reading, since wording is not tested).
- [ ] `CHANGELOG.md` `## Unreleased` has an entry; `commands.lint` and `commands.unit` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-22

- Underspecified: the drive-pass rule named only the first babysit wait, not the restarts after PENDING/RERAN/FIXED or after an update push, and left the bound to the implementer.
- Changed: Scope covers every `ci-wait.sh` start in Mode `babysit` (exit 124 on any ends babysitting for the pass) and names the bound (script default 300 s, Bash tool timeout 6 minutes); two criteria added.
- No branch work exists yet; nothing to keep or discard.
