# ENG-137 review 10

Branch eng-137-drive-pass-babysit-ci-wait-foreground, tip 5b3b75b8b28758a0942ac4fc0262502655854de4 (commits 1cb56a9 and 5b3b75b), base origin/main (b393358). This is a full re-review after Re-spec 2 and rework (implementer-9).

**Verdict: REQUEST CHANGES.** There is one blocking finding. It is text only.

All three gaps from review-6 are resolved:
- (a) upgrade lookup: fixed in `commands/upgrade.md`.
- (b) denied call: fixed in Mode `babysit` and the Auto-merge permission paragraph.
- (c) 124 coverage: stated with its condition.

All three review-6 text findings landed:
- Mode `drive` intro keyed on the variable.
- Auto-merge checks bullet names every source.
- The 124 condition appears in manage.md and the CHANGELOG.

## Blocking findings

1. `commands/manage.md:1276`, `:1508`, `:1541` - contract (text) - Three statements of the rule are still keyed on bare "drive pass", not on `CODE_FACTORY_DRIVE_PASS=1`.
   - **Why it matters.** `manage.md:965` defines a **drive pass** as any pass of `drive`, interactive ones included (the Mode `drive` intro: "Repeat drive passes"). So in an interactive `drive once` (no variable), three statements misfire:
     - **Batch gate, `:1276`.** "(in a drive pass, in the foreground, as Mode `babysit` states)" tells that pass to wait in the foreground.
     - **Mode `babysit`, `:1508`.** "Outside a drive pass, wait with a background shell command" does not cover that pass, because it is a drive pass. No sentence in Mode `babysit` then sends it to the background wait.
     - **Mode `babysit`, `:1541`.** "Anything else (in a drive pass, any exit but 0 and 124)" has the same unkeyed condition.
   - **Which spec items fail.**
     - Scope (respec 2): "The drive-pass rule is keyed on `CODE_FACTORY_DRIVE_PASS=1` in every statement of it."
     - Criterion 4: in the interactive `drive once` scenario, every statement (Mode `drive` intro, Batch gate, Mode `babysit`) must direct the background wait, and none may say this pass waits in the foreground.
     - Invariant: Rules agree across agents.
   - **What is already fine.** The keyed statements are correct: `:962`, `:1051`, `:1356`, and `:1516`, which reads "In a drive pass (`CODE_FACTORY_DRIVE_PASS=1`)" and matches the `:179` precedent.
   - **Direction (apply verbatim):**
     - `:1276`: replace "(in a drive pass, in the foreground, as Mode `babysit` states)" with "(in a pass run with `CODE_FACTORY_DRIVE_PASS=1`, in the foreground, as Mode `babysit` states)".
       - Facts kept: the wait in that pass is in the foreground, and Mode `babysit` defines it.
     - `:1508`: replace "Outside a drive pass, wait with a background shell command, which notifies you when it exits:" with "Outside a pass run with `CODE_FACTORY_DRIVE_PASS=1` (an interactive or single-session `drive`, or a `drive once` typed in an interactive session), wait with a background shell command, which notifies you when it exits:".
       - Facts kept: a background shell command, and it notifies on exit.
       - Fact dropped as the defect: the unkeyed "drive pass" condition.
     - `:1541`: replace "Anything else (in a drive pass, any exit but 0 and 124):" with "Anything else (in a pass run with `CODE_FACTORY_DRIVE_PASS=1`, any exit but 0 and 124):".
       - Facts kept: in that pass, any exit but 0 and 124 launches the babysitter.

## Spec gaps

None.

## Acceptance criteria

1. Prose-only Bug record, `drive-loop.sh` pass scenario: **pass**.
   - implementer-9 quotes the base prose from `main`, which is b393358: "Wait with a background shell command" with `ci-wait.sh ... # run_in_background`, and Mode `drive` "without blocking on it".
   - It also quotes the changed prose: foreground `checks-evidence.sh`, exits 0 / 124 / other, and "do not end the pass's turn while it runs".
   - The base prose gives the wrong behavior for this scenario.
2. Restart after RERAN or FIXED: **pass**.
   - `:1505-1506` says every start is the same call. `:1528` says "on the first wait or any restart". `:1548` reads "start the wait again (the same call as above)".
   - FIXED records the new `headSha` first, so the restart passes the new recorded head.
   - The base and changed restart prose are both quoted.
3. Bound is named: **pass**. `:1518-1519` gives "300 s, no bound argument" and a 6-minute Bash timeout. This matches `checks-evidence.sh` `bound=${5:-300}` and open-PR step 3.
4. Interactive `drive once`, every statement directs the background wait: **fail**. See finding 1: Batch gate `:1276` and Mode `babysit` `:1508`. The Mode `drive` intro (`:962`) passes.
5. `maxMergeRisk` empty, or `requireChecks` false, then exit 124: **pass**.
   - `:1528-1532` states the condition and "otherwise no later pass waits on its CI". The CHANGELOG entry states the same condition.
   - No other sentence in manage.md or the CHANGELOG claims an unconditional re-check. Step 3's "a later pass checks it again" is inside the `maxMergeRisk` set and `requireChecks` true path.
6. Open-PR pass step 3 exit 0 counts as meeting the checks condition: **pass**.
   - `:1356-1358` lists `ci-wait.sh` exit 0, babysit's drive-pass foreground exit 0, and the open-PR pass's own step 3 call ("step 3 decides it alone").
   - None of these sources excludes another, so this agrees with step 3's "decided only by this call".
7. Denied babysit call: **pass**.
   - Mode `babysit` (`:1534-1537`) directs an `issue:` and a handoff with plain `allow.sh`, records no GREEN, launches no babysitter, and makes no further call for that PR or any PR above it.
   - The Auto-merge paragraph (`:1447-1448`) adds "(for babysit's call, end babysitting for the pass, Mode `babysit`)". So "stop merging" is not its only action for babysit.
8. Upgrade with `maxMergeRisk` empty and `babysit` true: **pass**.
   - `upgrade.md:33-36` looks up `checks-evidence.sh` alone and skips all three when `babysit` is false.
   - The flag mapping (`:40-42`) still prints plain `allow.sh` for that gap.
   - The cost sentence (`:48`) names babysit's drive-pass CI wait.
9. Outside a drive pass, the background wait with notification is unchanged: **pass** for the content (`ci-wait.sh ... # run_in_background`). Its keying is finding 1.
10. No contradicting statement under commands/, pipelines/, agents/, references/, docs/: **fail** (finding 1). The rest agrees:
    - `agents/babysitter.md` ("launched only when ... exits non-green"; a 124 not launching it is consistent);
    - `commands/init.md` Permissions (`--with-merge` offered only with `maxMergeRisk`, plain `allow.sh` always grants `checks-evidence.sh`);
    - `docs/guide.md` (scripts table, Delivery diagram);
    - `pipelines/retro.md`, `pipelines/debug.md`;
    - `references/common.md`.
11. CHANGELOG entry; `commands.lint` and `commands.unit`: **pass**.
    - Entry present. I reread the whole entry against the whole branch diff (LESSONS) and every clause holds.
    - Lint exit 0 in the scratch, with shellcheck present and no output. Unit: 114 run, OK, 37 skipped.
12. No INVARIANTS.md regressions: **fail** (Rules agree across agents, finding 1).

## Invariants touched

- **Rules agree across agents**: does not hold. Batch gate and Mode `babysit` use the unkeyed "drive pass" (finding 1). Everything else holds:
  - the Auto-merge checks bullet vs step 3;
  - the denial paragraph vs Mode `babysit`;
  - `upgrade.md` vs `allow.sh` (`checks-evidence.sh` is in the always-granted group at `allow.sh:45`);
  - the 124 claim vs open-PR pass `:1041-1043` and step 3's `requireChecks` false branch.
- **Merging stays gated**: holds. No new PR open, ready, or merge step. Babysit GREEN still merges only through Auto-merge, pinned to the recorded head.
- **Plugin paths stay portable**: holds. The new block uses `${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh`.
- **State upgrades are never skipped**: not touched. No REPO.md field or state format changes; `upgrade.md` only reads the existing `babysit`.

## Checklist and conventions

- spec-checklist:
  - Engine invariants "every other statement agrees": fails (finding 1).
  - No new gh pr create, ready, or merge call: passes.
  - `${CLAUDE_PLUGIN_ROOT}`: passes.
  - Scope / Out of scope: nothing in `scripts/` changed, and the `lock.sh --wait` call is untouched.
  - No invented constants: 300 s and 6 minutes come from the script and step 3.
- REPO.md Review checklist:
  - Every diff: no REPO.md field format change, so no migration is needed. CHANGELOG entry present. The rules-consistency grep (`ci-wait`, `checks-evidence`, `run_in_background`, `babysit`, `CODE_FACTORY_DRIVE_PASS`) gave finding 1.
  - Engine prompts: the new step is run by the manager in the pass session. Its inputs are `openPRs.<PR>.headSha` and `$PROJECT_DIR`, both available. It is headless-safe given the `allow.sh` rule (granted with no flag), and the denial path is now stated.
- LESSONS.md: the script-call lesson is now satisfied (exits, per-exit actions, allow rule, denial). The CHANGELOG lesson is applied (criterion 11).
- Review bot: REPO.md has no `reviewBot` block, so this section was skipped. No REVIEW.md at the repo root.
- UI inspection: not applicable (`commands.preview` empty; no browser UI).

## Bot reconciliation

No review bot configured.

## Non-blocking notes

- **Babysit GREEN records the wrong head after an outside push.** `checks-evidence.sh` judges GitHub's current head, but babysit records "GREEN at" the recorded head. If the PR moved outside the factory, the GREEN line names a head the checks did not judge. Merging stays safe: the pin is the recorded head and GitHub refuses a moved head. The base had the same gap with `ci-wait.sh`.
- **The CHANGELOG uses unkeyed "In a drive pass".** Its closing "The interactive path is unchanged" disambiguates it for readers, so I am not requiring a change. If finding 1 is applied, "In a pass run with `CODE_FACTORY_DRIVE_PASS=1` (each `drive-loop.sh` pass)" would match.
- **A drive-pass usage error launches the babysitter.** Exit 2 still falls under "any other non-zero". This is harmless for a fixed call (carried from review-6).

## Coverage

- Files reviewed: the full branch diff (`CHANGELOG.md`, `commands/manage.md`, `commands/upgrade.md`).
- Read for consistency:
  - `commands/manage.md`: the `:179` launch rule, Mode `drive` and the drive-pass definition, the open-PR pass, Batch gate, Auto-merge with Head pin and the permission paragraph, Mode `babysit`;
  - `commands/upgrade.md` Permissions check and `commands/init.md` Permissions;
  - `agents/babysitter.md`, `pipelines/*`, `references/common.md`, `docs/guide.md`;
  - the script headers of `ci-wait.sh`, `checks-evidence.sh`, `allow.sh`, `drive-loop.sh`, and `lock.sh`.
- No tests in the diff (prose only), so there are no mutation records to check. Nothing left unreviewed.
