# ENG-154 spec gate (report 2)

**Verdict: NEEDS_SPEC**

Checked at `origin/main` (fetched). `ticket-lint.py --graph ... --spec` printed no errors and no warnings. Sibling tickets ENG-150..153, 155 and 156 were read for their contracts. ENG-152's CLI, stdout and exits match what Scope 3 to 5 consume, including `limit:` and `reason: usage-limit`.

## Gaps

1. **Scope 5 / Scope 4 / Acceptance - what a usage-limit driver pass logs and costs is unstated.**
   - Scope 4 covers an "ok or error" driver pass and Scope 5 says only "the existing usage-limit wait".
   - A session's usage-limit pass today writes its pass line (`error`), adds its cost, and then writes the `paused until` line. See `drive-loop.sh` lines 438-481 at base.
   - The implementer must guess whether the driver's `agent:` lines, the `session=driver` pass line, and the driver's `cost:` are written before the wait. If they are skipped, the money spent by agents before the limit never reaches `total=`, and `drive-cost.py` loses the sessions.
   - No criterion covers `agent:` lines on an error pass either: criterion 1 is the ok case only.
   - Fix (unmarked, a behavior decision): state that a usage-limit pass and an error pass each log their `agent:` lines and the driver pass line (with `error=`) and add the cost before the wait or retry decision. Add a criterion for each: the `agent:` lines precede the pass line, and the total includes the cost on a limit pass and on a failed pass.

2. **Acceptance - the exit-10 `changed=` rule is untested (untested hotspot, high risk).**
   - Scope 5 says the session's `changed=` is judged against the fingerprint taken before the driver ran. Criterion 3 checks only the pass number, the log lines, and the costs.
   - A wrong implementation retakes `before` after the driver. A driver that moved rows and then handed off would then yield `changed=no`, and the loop would end silently with work left. No test fails on that.
   - Fix: add a criterion. A driver stub changes the graph or a ticket and exits 10, and the `drive once` session stub changes nothing. The pass line shows `changed=yes` and the loop runs another pass. A variant where neither changes anything shows `changed=no`.

3. **Acceptance 4 - the other `limit:` cases of Scope 5 have no criterion.** `mechanical`
   - Scope 5 specifies an epoch not in the future and a missing `limit:` line. Criterion 4 covers only a future epoch and `unknown`.
   - A past epoch is the case where a negative sleep, or `limit_reset`'s own past-time rule (+1 day), could be copied by mistake.
   - Fix: extend the criterion to a past epoch and a missing `limit:` line. Each waits the unparseable-reset time (an hour from now, capped by `CODE_FACTORY_DRIVE_LIMIT_WAIT`) and does not sleep 0 or a day.

4. **Scope 6 / Acceptance 11 - the migration's insert position is unstated and its behavior is untested (State upgrades hotspot).**
   - The text says "at the template's position". That names no anchor line, and a user's `REPO.md` differs from the template (this repo's has `upgrade:`, `babysit:`, `models: {}` and others in other places).
   - It is a prose `.md` migration, so "insert when absent, keep an existing `passDriver` line, change no other line" is carried out by the upgrade agent and no test can fail on it. Criterion 11 checks only the version listing and the headers.
   - It rewrites every user's `REPO.md`, so this is an untested hotspot.
   - Precedent: `migrations/010-question-bot-mode.sh` is a `.sh` with an anchor chain (after X, else after Y, else before the closing `---`). It carries `# required: no` and `# unattended: yes` in its first lines, and is tested.
   - Fix: make it `migrations/011-pass-driver.sh` (`required: no`, `unattended: yes` in the first five lines, `<state-dir>` argument). State the anchor chain, with a fallback of before the front matter's closing `---`. Add a test on a scratch `REPO.md`:
     - the field is absent, so it is inserted with its comment lines;
     - the field is present with `script`, so the file is byte-identical;
     - a second run changes nothing;
     - every other line is untouched.
   - Keep `stateVersion: 11` and the listing criterion.
   - If it stays `.md`, the ticket must say why a prose migration is safe here. Spec-gate item 16 offers no waiver, though.

5. **Scope 7 - the `verdict.py` allow rule rests on a false premise.** `mechanical` if the fix below is accepted.
   - The text says the plan assigns the rule to ENG-151, and tells the implementer to add it only "when this ticket's base has no such rule".
   - ENG-151's ticket has no `allow.sh` scope. The plan (outline B) says "No allow rule: no prompt calls it in M4".
   - ENG-155 Scope 2 says the lists name "the ones ENG-151 and ENG-154 add", so nobody has actually been given the rule.
   - The conditional makes the implementer branch on the base, and could leave it unadded.
   - Fix: say ENG-154 adds `Bash(python3 $scripts/verdict.py *)` unconditionally, in the base group and the header. Drop the "plan assigns to ENG-151" sentence and the "when the base has none" condition, and update the three list statements. Or drop `verdict.py` from this ticket and from ENG-155's "ENG-151 and ENG-154 add" wording.

6. **Scope 9 - the docs search list is incomplete.** `mechanical`
   - The ticket names only the `drive-loop.sh` header and `docs/guide.md`.
   - Under the opt-in these `commands/manage.md` statements also stop being true:
     - line ~1067: "`drive-loop.sh` runs each pass that way";
     - lines ~1201-1210: the Fresh-session loop paragraph, "runs each pass as a new headless `drive once` session ... logs each pass's session".
   - `docs/guide.md` lines ~442 and ~451 are also stale under the opt-in.
   - ENG-155 Scope 6 already covers the manage.md Fresh-session loop.
   - Fix: name the manage.md lines above as ENG-155's, next to the guide, so the ticket records the full search result.

7. **Acceptance 8 - the criterion quotes an internal function name.** `mechanical`
   - "A test fails if `cap_hit` is read for a driver pass" names a current function. The behavior is already stated just before it (no `cap:` line, capped count not raised).
   - Fix: delete the function-name sentence and keep the behavior.

## Notes (non-blocking)

- Scope 5, "any other exit": a driver crash or exit 2 prints no `reason:` or `headline:`. Say what `error=` shows then (for example the exit code), so the pass line is not left to a guess.
- The Scope 1 wording "as `state-version.sh` reads `stateVersion`" does not match that script, which captures digits with a sed and does not strip comments. The ticket states the stripping rule itself, so it is fine. Consider dropping the "as" reference.
- On an exit-10 fallback the session overwrites `$stream`, so the driver's raw output is gone for inspection. The `agent:` lines are already logged, so this is acceptable; the "stays for inspection" sentence of Scope 3 holds only for non-10 exits.
- ENG-155 edits the same three permission lists in `commands/upgrade.md` and `commands/init.md` after this ticket. Expect a rebase, not a conflict of intent.
- Checked and fine:
  - the scratch `REPO.md` is built from `templates/REPO.md`, so existing drive-loop tests keep `session`;
  - `test_task_clones_migration.py` pins template `stateVersion` equal to the highest migration (011 and 11 together pass);
  - the allow-header tests read the `Always allowed:` list;
  - `test_allow_coverage.py` scans prompt calls only, so it needs no edit;
  - risk `high` is right (core control loop of `scripts/drive-loop.sh`);
  - Depends-on ENG-150/152/153 is consistent with the design, and ENG-151 is transitive via ENG-152;
  - no open ticket removes or rewrites the code this one edits.
