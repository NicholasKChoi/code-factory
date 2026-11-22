# ENG-137 spec-gate 8

Verdict: READY

ticket-lint at origin/main: no errors, no warnings.

## Checks
- Grounded: manage.md Mode drive intro, Batch gate, Auto-merge checks bullet (line 1356), permission paragraph (1445), open-PR pass steps 2-3, Mode babysit, and upgrade.md Permissions check (lines 33-47) all exist as the ticket describes. `checks-evidence.sh` takes `<repo> <pr> <recorded-head> <project-dir> [bound]`, default bound 300, exit 0/124/other as stated. `allow.sh` line 45 grants it without a flag.
- upgrade.md line 34 does say the three lookups are skipped with `maxMergeRisk` empty, and line 47 is the cost sentence; the ticket's rework matches them.
- Tests: no test under tests/ or bot/tests pins manage.md or upgrade.md text (only script comments mention them), so "existing tests unaffected" holds.
- Branch 1cb56a9 has not yet had the respec 2 rework (Mode drive intro still says "a `drive once` or `drive-loop.sh` pass"; Auto-merge bullet names only babysit in a drive pass; 124 sentence says "a later open-PR pass checks the PR again"; CHANGELOG says the same). These are exactly the edits Scope lists, so the ticket is buildable as written.
- Risk standard is right: prose only, no criticalPaths symbol touched. Item 16 does not apply.
- Invariants, Depends-on none, On merge none, Unverified assumptions none (no faked external behavior beyond the existing script): fine. Size is well under 400.
- Item 17: the "outside a drive pass" distinction is a mode split whose every statement (Mode drive intro, Batch gate, Mode babysit) Scope lists for editing.

## Gaps
none

## Notes
- Open-PR pass step 2 says "A `drive once` or `drive-loop.sh` pass is a new session, so it skips none." An interactive `drive once` is single-session, the same distinction Scope draws for the babysit wait. Scope's search bullet names this step; the implementer should state the pass as one with `CODE_FACTORY_DRIVE_PASS=1` there, or confirm it is untouched.
- The denial rule says "not retried for any PR above it in the stack", while Out of scope says drive passes never stack. Harmless; the implementer may keep it as a guard.
