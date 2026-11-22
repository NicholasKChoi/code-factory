# ENG-137: In a drive pass, babysitting waits on CI in the foreground under a bound

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents (`commands/manage.md` states babysit, the drive-pass launch rule, the Auto-merge checks condition, and the permission-denial rule in several places, and `commands/upgrade.md` states which script rules each config needs; each must read the same); Merging stays gated (`commands/manage.md` matches its `Paths:`; the change adds no PR open, un-draft, or merge step and keeps babysit GREEN merging only through Auto-merge); Plugin paths stay portable (any script path the prose names stays `${CLAUDE_PLUGIN_ROOT}/...`)
- **Unverified assumptions**: none
- **LOC estimate**: 45 (`commands/manage.md` Mode `drive` intro, Batch gate babysit start, Auto-merge checks condition and permission paragraph, Mode `babysit` waits, restarts, and denial, about 35; `commands/upgrade.md` Permissions check, about 6; `CHANGELOG.md` entry)
- **Depends on**: none
- **On merge**: none
- **Source**: follow-up of ENG-122 (the same loss for a shell command); GitHub issue #179

## Context

In a drive pass (`CODE_FACTORY_DRIVE_PASS=1`, which `scripts/drive-loop.sh` sets for each pass) `claude -p` ends the session when the manager's turn ends and kills what still runs in the background, as ENG-122 fixed for agents. `commands/manage.md` Mode `drive` ("start babysitting ... without blocking on it"), the Batch gate step that starts babysitting after a push, and Mode `babysit` ("Wait with a background shell command", `ci-wait.sh` with `run_in_background`) still start the CI wait in the background in such a pass, so the wait dies with the session and no GREEN record or babysitter launch follows. The change is prose only (no script, migration, or code a test can run); the existing foreground bounded wait, `scripts/checks-evidence.sh` (used by the open-PR pass, exit 0 qualified, 124 pending at the bound, other non-zero a failed or missing check), is reused unchanged, which makes babysit a second prompt caller of that script, so its `allow.sh` rule (granted without a flag) and the denied-call path must cover babysit too.

Docs: `docs/guide.md` Delivery (its flow diagram shows the CI wait and the babysitter; it says nothing of drive passes, so it matches the intended behavior)

## Scope

- (respec 2) `commands/manage.md`, Mode `babysit <PR>` and the places that start babysitting (Mode `drive` intro, "without blocking on it"; Batch gate, the step that starts babysitting after a push and the stop path that also starts it): in a drive pass (`CODE_FACTORY_DRIVE_PASS=1`) the babysit CI wait is not a background shell command. It runs in the foreground, bounded, as the open-PR pass's checks step does it: `checks-evidence.sh` with the project dir and the PR's recorded head, at the script's default bound (300 s, no bound argument), with the Bash tool timeout above it (6 minutes); the pass does not end its turn while it runs. Exit 0 records GREEN as babysit does today. Exit 124 (still pending at the bound) ends babysitting of that PR for this pass with no GREEN record and no babysitter launch. Any other non-zero exit launches the babysitter as today (in the foreground, per the ENG-122 rule). Outside a drive pass (interactive or single-session `drive`, and a `drive once` typed in an interactive session, which does not set the variable) the background wait with a notification stays as today.
- (respec 2) The drive-pass rule is keyed on `CODE_FACTORY_DRIVE_PASS=1` in every statement of it. The Mode `drive` intro names the same condition as Mode `babysit`, not "a `drive once` or `drive-loop.sh` pass" (an interactive `drive once` does not set the variable and still waits in the background).
- (respec 1) The rule covers every start of the CI wait in Mode `babysit`, not only the first: the first wait (the "Wait with a background shell command" sentence and the `ci-wait.sh` block marked `# run_in_background`), the restart after a babysitter PENDING, RERAN, or FIXED verdict ("then start `ci-wait.sh` again"; after FIXED, on the new recorded head), and the restart from a tech-lead update push after an ESCALATE with a scoped defect ("restart babysitting from that push"). Each restart in a drive pass is the same foreground, bounded call with the same exits; a 124 on a restart ends babysitting of that PR for the pass like a 124 on the first wait.
- (respec 2) After an exit 124 nothing new re-checks the PR; this is accepted and stated, not fixed with a new re-check. A later open-PR pass checks the PR again only when `autoMerge.maxMergeRisk` is set and `requireChecks` is true (open-PR pass, the paragraph that skips steps 2 to 5 when `maxMergeRisk` is empty, and step 3's `requireChecks` false branch). Otherwise no later pass waits on that PR's CI, and a failure after the bound reaches the owner through GitHub, as with `babysit` false. Every sentence that says a later or next open-PR pass re-checks the PR after a 124 (the branch's Mode `babysit` 124 sentence and its `CHANGELOG.md` entry are examples) states that condition.
- (respec 2) Auto-merge's checks condition (the "with `requireChecks` true, `ci-wait.sh` exited 0 on its current head" bullet) names each source that meets it without excluding another: `ci-wait.sh` exit 0, in a drive pass babysit's foreground `checks-evidence.sh` exit 0, and for the open-PR pass its own step 3 `checks-evidence.sh` call (which step 3 says decides it alone); each judges the current head. It must not read as making babysit's call the only source in a drive pass.
- (respec 2) A denied `checks-evidence.sh` call in babysit (the permission checker refuses the call, so it has no exit code): handled as the permission paragraph at the end of Auto-merge handles a denied `checks-evidence.sh` (log an `issue:`, and in a drive pass a handoff item with the plain `allow.sh` command that grants the rule), then babysitting ends for the pass: no GREEN record, no babysitter launch, and the call is not retried for that PR or for any PR above it in the stack in that pass. That paragraph and Mode `babysit` state the babysit case the same way; the paragraph's "stop merging" must not be the only action it names for babysit's call.
- (respec 2) `commands/upgrade.md` Permissions check: the `checks-evidence.sh` lookup runs when `autoMerge.maxMergeRisk` is set or `babysit` is true; `merge.sh` and `merge-message.sh` keep their `maxMergeRisk`-only condition. The sentence that says the three lookups are skipped with `maxMergeRisk` empty becomes untrue and is fixed, and the cost sentence for a missing `checks-evidence.sh` rule also names babysit's drive-pass CI wait. The flag mapping is unchanged (`allow.sh` grants the rule without a flag, so a gap of only that rule still prints plain `allow.sh`).
- The `lock.sh --wait` background acquire (Locking section) is left alone: `drive-loop.sh` holds the lock for its passes, so it returns `ACQUIRED` at once.
- (respec 2) Statements of the babysit wait, the checks condition, and the `checks-evidence.sh` permission elsewhere stay consistent: search `commands/`, `pipelines/`, `agents/`, `references/`, and `docs/` for `ci-wait.sh`, `checks-evidence`, `run_in_background`, `babysit`, and `CODE_FACTORY_DRIVE_PASS` and fix any that contradict the rule. Examples to read: the "Skip in-flight babysitting" step of the open-PR pass, `agents/babysitter.md`, `pipelines/standalone.md`, `commands/init.md` Permissions.
- Tests: none exist for prompt wording and none are added; existing tests are unaffected (none pin `commands/manage.md` or `commands/upgrade.md` text; `tests/acceptance/test_checks_evidence.py` pins the script and the `allow.sh` rule, which do not change).
- `CHANGELOG.md` `## Unreleased`: one entry, covering the upgrade lookup change too.

**Out of scope:** `scripts/ci-wait.sh`, `scripts/checks-evidence.sh`, and `scripts/allow.sh` behavior; a new re-check of a PR left pending at the bound; a drive-loop check for unfinished background shell commands; the `lock.sh --wait` background call; interactive and single-session `drive`; milestone stacks (a drive pass picks standalone and docs work, which never stacks); a babysitter GREEN with no checks not meeting the Auto-merge checks condition (the base has the same gap).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 2) Prose-only fix, so the implementer's report quotes the base `commands/manage.md` prose (file and base SHA) and the changed prose. Scenario: a `drive-loop.sh` pass (`CODE_FACTORY_DRIVE_PASS=1`, `babysit` true) pushes a standalone PR. The corrected prose directs a foreground, bounded CI wait (exit 0 records GREEN, 124 ends babysitting for the pass with no GREEN and no babysitter, any other non-zero launches the babysitter) and does not direct a background shell command or ending the turn while it runs; the base prose directs `ci-wait.sh` as a background shell command.
- [ ] (respec 1) Scenario: in a drive pass, the first wait above exits non-zero and the babysitter returns RERAN (and, separately, FIXED with a new SHA). The corrected prose directs the restarted wait as the same foreground call at the script's default bound with the Bash tool timeout above it, and a 124 on that restart ends babysitting of the PR for the pass with no GREEN record and no babysitter launch; the base prose directs "start `ci-wait.sh` again" with no foreground or bound. The implementer's report quotes the base and changed restart prose.
- [ ] (respec 1) The drive-pass wait names its bound: the script's default (300 s) with a Bash tool timeout above it (6 minutes), matching the open-PR pass's checks step.
- [ ] (respec 2) Scenario: `drive once` typed in an interactive session (no `CODE_FACTORY_DRIVE_PASS`), `babysit` true. Every statement of the rule (Mode `drive` intro, Batch gate, Mode `babysit`) directs the background wait with a notification; none says this pass waits in the foreground.
- [ ] (respec 2) Scenario: a drive pass with `autoMerge.maxMergeRisk` empty, and separately one with `requireChecks` false; babysit's wait exits 124. The prose ends babysitting of the PR for the pass and says no later pass waits on its CI in that configuration; no sentence in `commands/manage.md` or `CHANGELOG.md` says a later open-PR pass re-checks it without the `maxMergeRisk` set and `requireChecks` true condition.
- [ ] (respec 2) Scenario: a drive-loop pass whose open-PR pass has a candidate opened in an earlier pass, with no babysit call in this pass, and its step 3 `checks-evidence.sh` call exits 0. The Auto-merge checks condition, read with step 3, counts that call as meeting it; it also counts babysit's foreground exit 0 in a drive pass, and outside a drive pass `ci-wait.sh` exit 0.
- [ ] (respec 2) Scenario: in a drive pass the babysit `checks-evidence.sh` call is denied by the permission checker. The prose directs an `issue:` and a handoff item with the plain `allow.sh` command, ends babysitting for the pass with no GREEN and no babysitter launch, and makes no further `checks-evidence.sh` call for that PR or a PR above it in that pass; the Auto-merge permission paragraph states the same babysit action. The base prose has no babysit call to deny.
- [ ] (respec 2) Scenario: `/code-factory:upgrade` with `autoMerge.maxMergeRisk` empty, `babysit` true, and no `checks-evidence.sh` rule in either settings file. The corrected `commands/upgrade.md` looks up and names the missing `checks-evidence.sh` rule, prints plain `allow.sh` for it, and its cost sentence names babysit's drive-pass wait; `merge.sh` and `merge-message.sh` are still skipped. With `maxMergeRisk` empty and `babysit` false, all three are skipped. The base prose skips the `checks-evidence.sh` lookup whenever `maxMergeRisk` is empty.
- [ ] Outside a drive pass, the same prose still directs the background wait with a notification (the interactive path is unchanged).
- [ ] (respec 2) No file under `commands/`, `pipelines/`, `agents/`, `references/`, or `docs/` states a babysit wait rule, an Auto-merge checks source, a `checks-evidence.sh` permission condition, or a re-check after the bound that contradicts the rule (checked by reading, since wording is not tested).
- [ ] `CHANGELOG.md` `## Unreleased` has an entry; `commands.lint` and `commands.unit` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-22

- Underspecified: the drive-pass rule named only the first babysit wait, not the restarts after PENDING/RERAN/FIXED or after an update push, and left the bound to the implementer.
- Changed: Scope covers every `ci-wait.sh` start in Mode `babysit` (exit 124 on any ends babysitting for the pass) and names the bound (script default 300 s, Bash tool timeout 6 minutes); two criteria added.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-22

- Underspecified: babysit became a second caller of `checks-evidence.sh` without its `allow.sh` lookup in `commands/upgrade.md` or a denied-call path; the 124 "later pass re-checks" claim ignored `maxMergeRisk` empty and `requireChecks` false; the drive-pass condition and the Auto-merge checks source were not pinned, so the branch keyed the intro on `drive once` and made babysit's call the only drive-pass checks source.
- Changed: Scope adds the upgrade lookup (`maxMergeRisk` set or `babysit` true), the denial rule (issue, plain `allow.sh` handoff, end babysitting for the pass), the accepted no-re-check case stated with its condition, the `CODE_FACTORY_DRIVE_PASS=1` key everywhere, and an Auto-merge checks bullet naming every source; five criteria added, the first scenario now a `drive-loop.sh` pass.
- Branch work at 1cb56a9 stands (Mode `babysit` foreground wait, restarts, bound, exit list, Batch gate pointers, Head pin wording); rework edits the Mode `drive` intro, the Auto-merge checks bullet and permission paragraph, the Mode `babysit` 124 sentence and denial, `commands/upgrade.md`, and the `CHANGELOG.md` entry.

## Rework 1 - 2026-11-22 (review, text)

Gate bounced: review (report reports/ENG-137-review-10.md, tip 5b3b75b8b28758a0942ac4fc0262502655854de4).

### Findings
- `commands/manage.md:1276`, `:1508`, `:1541` (text): three statements still say "drive pass" where Re-spec 2 requires the `CODE_FACTORY_DRIVE_PASS=1` key (Batch gate foreground wait; Mode `babysit` "Outside a drive pass"; "Anything else (in a drive pass, ...)"). `manage.md:965` defines a drive pass as any `drive` pass, interactive ones included.

### Required fixes
- [x] (text) Replace each of the three spots with the exact replacement text given in reports/ENG-137-review-10.md, as written.
