# ENG-187 spec-gate report 2

Ticket-lint (`--graph`, `--spec`, base `origin/main`) printed no errors or warnings. Code read at `origin/main`; ENG-186 read from its ticket, since it is not merged.

## Checks

1. Grounded scope: `scripts/drive-loop.sh`, `commands/manage.md`, `docs/guide.md`, and `tests/acceptance/test_drive_loop.py` exist at base. The new files are marked new. The `--settings` and `CLAUDE_ARGS` plumbing that ENG-186 rewrites is at `drive-loop.sh` lines 193-234.
2. Criteria: testable. The hook is run as a subprocess and the drive-loop tests pin the settings value. No count, line-number, or quoted-code pin. The tests that pin `--settings` or the driver args are covered by Scope's rule (edit those, keep every other assertion).
3. Open questions: none.
4. Invariants: named, and the criteria do not contradict them.
5. Contracts: no design doc (milestone none). The dependency is ENG-186's hook registration, and the ticket builds on it consistently.
6. Size: about 70 LOC, standalone, no new design decision.
7. Diagram: present.
8. Decisions: agrees with the manage.md Files foreground rule.
9. On merge: `none`, which is right.
10. Risk: standard is right. `drive-loop.sh` and the new script are not in `criticalPaths`, and the change touches no `strongModelTriggers` item.
11. Docs: the stale statements are `commands/manage.md` lines 220-229 (the Files paragraph) and `docs/guide.md` line 474. Both are in Scope. The header of `drive-loop.sh` (lines 24 and 73-74, and the line 41 comment on unfinished agents) is covered by "update the header comment".
12. Input validation: only `run_in_background` is read from the stdin JSON, so the validation threshold is not reached.
13. Correct as written: the manage.md and guide statements it calls untrue match the base text. The `issue:` line behavior is as described (`drive-loop.sh` ~355-390).
14. No throwaway work: no overlap with ENG-186 beyond the declared dependency.
15. Unverified assumptions: the list covers the hook payload shape, the deny reason reaching the model, the unset-flag default, and two hooks in one entry.
16. Not applicable (standard risk).
17. No exception clause is added against an existing rule.

## Notes

- `pipelines/milestone.md` line 105 launches the discovery scanner in the background. That is the interactive new-project flow, not a drive pass, so the hook does not reach it. No change is needed.
- The ENG-187 hook registration depends on the shape ENG-186 lands (the `--settings` JSON assembly). The implementer should read ENG-186's branch tip.

## Verdict
verdict: READY
