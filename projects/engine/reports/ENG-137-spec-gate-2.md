# ENG-137 spec gate (2)

**Verdict: NEEDS_SPEC**

ticket-lint: no errors or warnings. Base read at origin/main.

## Gaps

1. Scope / criteria (Mode `babysit`, restart after a babysitter verdict) - the ticket specifies the first wait in a drive pass
   (foreground, bounded; exit 0, 124, other). `commands/manage.md` Mode `babysit` has two more places that
   start `ci-wait.sh` again: PENDING/RERAN/FIXED ("then start `ci-wait.sh` again") and ESCALATE with a scoped
   defect ("restart babysitting from that push"). RERAN is a common path. The ticket does not say whether the
   re-wait in a drive pass is also foreground and bounded, nor what a 124 on the re-wait does (the same
   "end babysitting for this pass, no GREEN" is the obvious answer, but also a stale PR would then wait for
   the open-PR pass). An implementer would guess, or leave a background restart that dies with the session.
   Fix: add to Scope that every `ci-wait.sh` start in Mode `babysit` (first wait, restart after
   PENDING/RERAN/FIXED, restart after an update push) follows the drive-pass rule, with exit 124 ending
   babysitting of that PR for the pass.
2. Scope (bound value) - "bounded, as the open-PR pass does" leaves the bound unstated. The open-PR pass
   uses the script's default 300 s with Bash timeout 6 min (manage.md ~line 1061). State "the script's default
   bound, Bash timeout above it (6 minutes)", or the implementer must pick one. Small, but it is the value
   the foreground call depends on.

## Notes (non-blocking)

- The Mode `babysit` code block comment `# run_in_background` (manage.md ~1506) and the Mode `drive` intro
  ("without blocking on it", ~962), Batch gate (~1274, ~1282) and open-PR step 2 (~1048, already says a
  drive-once pass skips none) are the statements to keep consistent; the Scope search instruction covers
  them. Naming them in Scope would be safer. `agents/babysitter.md`, `pipelines/*`, and `docs/guide.md` have
  no babysit-wait statement that contradicts the rule (checked by grep for `ci-wait`, `background`).
- Exit 1 of `checks-evidence.sh` includes "gh pr view failed, no current head", which the ticket sends to the
  babysitter ("any other non-zero"). Acceptable; the babysitter re-reads the PR.
- Risk `standard` is right: prose in `commands/manage.md`, no criticalPaths entry. Invariants named match
  (Rules agree, Merging stays gated, Plugin paths portable). Item 17: the drive-pass exception to the
  background-wait rule is listed by place; fine once gap 1 lists the restarts.
- Facts quoted from checks-evidence.sh (0 qualified, 124 pending, other non-zero failed/missing) match the
  script header.
