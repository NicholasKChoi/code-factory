# ENG-154 spec gate (report 4)

**Verdict: READY**

Checked at `origin/main` (fetched). `ticket-lint.py --graph ... --spec` printed no errors and no warnings (rc 0). Sibling tickets ENG-150..153, 155, 156 were read as contracts.

Gate 3's one gap is closed. ENG-155 Scope 7 now names the Mode `drive` sentence ("`drive-loop.sh` runs each pass that way", manage.md line 1067 at base) next to the Fresh-session loop, and its criterion (line 201) names the Mode `drive` intro. ENG-154 Scope 9 hands it to ENG-155 consistently, so neither ticket leaves it out.

Rechecked at base:
- `scripts/drive-loop.sh` still has the seams Scope names: `cd "$repo"`, the per-session `9>&-` lock-descriptor close, and `$factory` and the `for ((n...))` pass loop.
- `templates/REPO.md` has `stateVersion: 10` and the highest migration is `010-question-bot-mode.sh`, so 011 and 11 land together.
- Risk `high` and its hotspots each have a failing-test criterion: the exit-10 baseline, the limit wait, the failed-pass counter, the lock descriptor, the env flags, the migration rewrite, and `changed=` taken from the fingerprint.
- Dependencies match TASK-GRAPH (ENG-150, ENG-152, ENG-153). The CLI contract it quotes matches ENG-152.
- The `verdict.py` allow rule is ENG-151's, as decision (g) says.

## Notes (non-blocking)

- Exit 10 with no `reason:` line: the non-pass line has no reason to name. Fall back to the exit code, as the error case does.
- The failure counter is shared with session passes. A test of a driver failure followed by a failed fallback session, and one of a driver failure followed by an ok pass resetting it, would be cheap to add.
- Scope 5 says the exit code decides. One sentence stating that `result:` is not parsed would stop a guess when the two disagree.
- To tell zero, an hour and a day apart in the limit-wait tests, a fake `sleep` on PATH that records its argument works, with `CODE_FACTORY_DRIVE_LIMIT_WAIT` above about 3720.
- ENG-151 edits the same permission lists before this ticket, and ENG-155 after it. Expect rebases, not conflicts of intent.
