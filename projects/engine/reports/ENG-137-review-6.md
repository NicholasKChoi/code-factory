# ENG-137 review 6

Branch eng-137-drive-pass-babysit-ci-wait-foreground, tip 1cb56a95521333dd7346a9caa00f1ef53ba6b819, base origin/main (b393358). Full review (first review).

**Verdict: NEEDS_SPEC.** It also has 3 blocking text findings for the same rework.

## Spec gaps (NEEDS_SPEC)

The ticket adds a prompt call (babysit, in a drive pass) to `scripts/checks-evidence.sh`. Before this change, only Auto-merge made that call. LESSONS.md (Paths: commands/**) requires such a ticket to state the `allow.sh` rule group the headless pass needs and what the pass does when the call is denied. The ticket states neither, and the branch leaves two statements false:

- (a) **Permissions lookup.** `commands/upgrade.md:33-34`: "When `REPO.md` `autoMerge.maxMergeRisk` is set, also look up rules for `merge.sh`, `checks-evidence.sh`, and `merge-message.sh`; with `maxMergeRisk` empty those three lookups are skipped". `commands/upgrade.md:46-47`: "without the `checks-evidence.sh` rule the auto-merge's checks-evidence call is denied".
  - With `babysit` true and `maxMergeRisk` empty, a drive pass now calls `checks-evidence.sh`, but upgrade never checks for its rule.
  - A settings file written by `allow.sh` before the rule existed (commit d54c0ce added it) gets the babysit wait denied in every drive-loop pass.
  - The spec must decide whether the lookup also runs when `babysit` is true, and how the cost sentence names babysit's call.
- (b) **Denied call.** The spec must say what babysit does when its `checks-evidence.sh` call is denied in a drive pass.
  - The `manage.md:1446` denial paragraph says "stop merging", which reads as Auto-merge's paragraph.
  - Under the branch's taxonomy, a denial is not exit 0 or 124. So it falls into "Anything else": it launches the babysitter, and on PENDING the same denied call restarts.
  - Suggested rule: handle it as that paragraph does (log an `issue:`, a handoff with plain `allow.sh`), then end babysitting of that PR for the pass with no babysitter launch.
- (c) **Exit 124 coverage.** The ticket says that after an exit 124 "the later open-PR pass re-checks it". The open-PR pass makes no `checks-evidence.sh` call when `maxMergeRisk` is empty (`manage.md:1042`) or when `requireChecks` is false (`manage.md:1073`).
  - In those configurations, a PR whose CI outlasts 300 s in a drive-loop pass is never watched again. A later red CI then gets no babysitter.
  - The spec must decide whether that is accepted and stated, or whether something else re-checks it.

Who decides: the ticket author (re-spec). These are engine wording and permission decisions, not owner questions, unless (c) adds a new re-check mechanism.

## Blocking findings

1. `commands/manage.md:962` - contract (text) - The Mode `drive` intro says "in a `drive once` or `drive-loop.sh` pass the CI wait runs in the foreground". Mode `babysit` (`manage.md:1514`) keys the foreground wait on `CODE_FACTORY_DRIVE_PASS=1`, and only `scripts/drive-loop.sh:276` sets that.
   - So a `drive once` typed in an interactive session still waits in the background under babysit, against what the intro says. The two statements of the rule disagree (Rules agree across agents).
   - Direction: replace the sentence's tail "without blocking on it in an interactive or single-session `drive` (in a `drive once` or `drive-loop.sh` pass the CI wait runs in the foreground, Mode `babysit`)." with: "without blocking on it, except in a drive pass (`CODE_FACTORY_DRIVE_PASS=1`), where the CI wait runs in the foreground (Mode `babysit`)."
   - Facts kept: babysitting starts for each batch that opens or updates PRs; it does not block outside the env-flagged pass; the foreground wait is defined in Mode `babysit`. Dropped as the defect: the `drive once` claim.

2. `commands/manage.md:1356-1357` - contract (text) - The new parenthetical reads "(in a drive pass, the foreground `checks-evidence.sh` call of babysit exited 0, which judges the current head)". It makes babysit's call the checks condition for every caller in a drive pass.
   - The open-PR pass, a caller listed at `manage.md:1342-1344` and the normal path in drive-loop passes, has no babysit call. Its step 3 (`manage.md:1061`) says the condition is "decided only by this call", meaning its own call.
   - Read literally, no open-PR-pass candidate qualifies in a drive pass.
   - Direction: replace the bullet with: "- with `requireChecks` true, `ci-wait.sh` exited 0 on its current head (in a drive pass, babysit's foreground `checks-evidence.sh` call exited 0; the open-PR pass decides it by its own `checks-evidence.sh` call, open-PR pass step 3). Both judge the current head."
   - Facts kept: `ci-wait.sh` exit 0 on the current head; in a drive pass, babysit's foreground `checks-evidence.sh` exit 0 counts; that call judges the current head.

3. `commands/manage.md:1525-1526` and `CHANGELOG.md:5` - contract (text) - These sentences say "a later open-PR pass checks the PR again" and "(the next open-PR pass re-checks it)".
   - Both are untrue when `autoMerge.maxMergeRisk` is empty (the pass skips steps 2-5, `manage.md:1042`) or `requireChecks` is false (`manage.md:1073`).
   - If (c) keeps the ticket's behavior, the direction is below. If (c) adds a re-check, state that instead.
   - manage.md: replace "a later open-PR pass checks the PR again." with "a later open-PR pass checks the PR again when `autoMerge.maxMergeRisk` is set and `requireChecks` is true; otherwise no later pass waits on its CI."
   - CHANGELOG: replace "(the next open-PR pass re-checks it)" with "(a later open-PR pass re-checks it when `autoMerge.maxMergeRisk` is set and `requireChecks` is true)".
   - Facts kept: exit 124 ends babysitting for the pass, with no GREEN and no babysitter; the open-PR pass re-checks the PR.

## Acceptance criteria

- Prose-only Bug record (base `commands/manage.md` at b393358 quoted, changed prose quoted, scenario `drive once` with babysit): **pass**. The implementer report quotes the base ("Wait with a background shell command" plus the `ci-wait.sh ... # run_in_background` block) and the changed foreground `checks-evidence.sh` prose with the 0 / 124 / other exits. The base prose does give the wrong behavior.
- (respec 1) Restart after RERAN or FIXED is the same foreground call, and 124 on a restart ends babysitting: **pass**. `manage.md:1503-1504` says every start is the same call. `:1525` says "on the first wait or any restart". `:1538` reads "start the wait again (the same call as above)". FIXED records the new `headSha` first, so the restart uses the new recorded head. The base and changed restart prose are quoted in the report.
- (respec 1) The bound is named (300 s default, no bound argument, 6-minute Bash timeout): **pass** (`manage.md:1516-1517`, matching `checks-evidence.sh` default `bound=${5:-300}`).
- Outside a drive pass, the background `ci-wait.sh` wait with a notification is unchanged: **pass** (`manage.md:1506-1512`).
- No contradicting babysit-wait statement under commands/, pipelines/, agents/, references/: **fail**. Findings 1 and 2, plus the `commands/upgrade.md` lookup in spec gap (a). `agents/babysitter.md` ("Launched only when the manager's CI wait script exits non-green"), the open-PR pass "Skip in-flight babysitting" step, `pipelines/*`, and `references/*` agree.
- CHANGELOG entry; `commands.lint` and `commands.unit` pass: **pass**. The entry is present, though finding 3 corrects a clause. I ran lint in the scratch and it exited 0 (shellcheck present, no output). Unit: 114 tests OK, 37 skipped.
- No INVARIANTS.md regressions: **fail**. See the invariants below.

## Invariants touched

- **Rules agree across agents**: does not hold. The Mode `drive` intro and Mode `babysit` disagree on which passes wait in the foreground (finding 1). The Auto-merge checks condition and open-PR pass step 3 disagree (finding 2). upgrade.md's lookup premise is stale (gap a).
- **Merging stays gated**: holds. No new open, ready, or merge step. Babysit GREEN still merges only through Auto-merge, with the pin unchanged (the recorded head).
- **Plugin paths stay portable**: holds. The new block uses `${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh`.
- State upgrades: not touched (no REPO.md field or state format change).

## Checklist and conventions

- spec-checklist Engine invariants: "every other statement agrees" fails (above). The no-new-gh-pr-call item and the `${CLAUDE_PLUGIN_ROOT}` item pass.
- REPO.md Review checklist, Every diff: no REPO.md field change; `CHANGELOG.md` has an entry. The rules-consistency grep (`ci-wait.sh`, `checks-evidence`, `run_in_background`, `babysit`, `CODE_FACTORY_DRIVE_PASS` over agents/, commands/, pipelines/, references/, scripts/) found findings 1 and 2 and gap (a).
- Engine prompts: traced the new step.
  - It is run by the manager in the pass session and reads `openPRs.<PR>.headSha` and `$PROJECT_DIR`, both available.
  - It is headless-safe except for the permission gap (a).
  - `checks-evidence.sh`'s logged-GREEN shortcut cannot misfire on a restart, because babysit restarts only when no GREEN was recorded at that head.
- LESSONS.md: the script-call lesson applies and is the source of gaps (a) and (b). The CHANGELOG lesson is applied in finding 3.
- Bug record: the prose-only record is complete (see the first criterion).
- Review bot: REPO.md has no `reviewBot` block, so this section was skipped. No REVIEW.md at the repo root.
- UI inspection: not applicable (`commands.preview` is empty; no browser UI).

## Non-blocking notes

- In a drive pass, `checks-evidence.sh` exit 2 (a usage error, for example a malformed PR number) falls under "any other non-zero exit" and launches the babysitter. The base had no usage exit here. This is harmless, since the call is fixed, but worth a word if (b) rewrites the exit list.
- If the babysitter returns GREEN in a drive pass (for example, no checks), there is no `checks-evidence.sh` exit 0, so the Auto-merge checks condition is not met as literally worded. The base had the same gap with `ci-wait.sh`, so this is not a regression.
- In drive-loop passes, a repo whose CI takes longer than 300 s never gets a babysitter for a red run that comes after the bound. That is the ticket's accepted trade-off; (c) asks whether it holds when the open-PR pass is not re-checking.

## Coverage

- Files reviewed: the full diff (`CHANGELOG.md`, `commands/manage.md`).
- Read for consistency: `commands/manage.md` (drive-pass launch rule at :179, Mode `drive`, open-PR pass, Batch gate push and stop paths, Auto-merge with its conditions, Head pin and denial paragraph, Mode `babysit`), `commands/upgrade.md` Permissions check, `agents/babysitter.md`, `pipelines/*.md`, `references/common.md`, `docs/guide.md` babysit mentions, and the `scripts/checks-evidence.sh`, `scripts/ci-wait.sh`, `scripts/allow.sh` and `scripts/drive-loop.sh` headers.
- No tests in the diff (prose only); no mutation records to check.
- Nothing left unreviewed.
