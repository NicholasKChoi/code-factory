# ENG-292 spec-gate report 2

Read at `origin/main` after `git fetch`. Ticket lint exited with 0 errors and only `sibling-overlap` warnings. I made no scratch checkout.

## Checks

1. Grounded scope: the files the ticket names all exist at the base, apart from `agent-foreground-guard.py` and the ENG-291 call-line edit. The ticket marks both as dependency end states (ENG-271, ENG-291).
   - `scripts/agent-cap-guard.sh`, `usage-cap.py`, `plugin.py` (`script_cmd` raises `FileNotFoundError`, as the ticket assumes), and `test_agent_cap_guard.py` (`GuardCase`, `SCRIPT`, `bash` call) all match the ticket.
   - `test_drive_loop.py` `session_hooks` is at line 1055.
   - Today's `.sh` still calls `bash pass-context.sh`. The ticket says ENG-291 changes that, and ENG-291's Scope confirms it edits that call line.
2. Testable criteria: every criterion is met by a test, a model, or comment text.
   - The eight-agent set is fixed in Scope and the design.
   - Criterion 8 is a search over comment and prompt wording, which is allowed.
   - A repo-wide grep of `origin/main` for `agent-cap-guard` finds only the sites Scope lists, plus two that need no edit. `tests/acceptance/modelcheck.py` `BASE_NAMES` holds the name without an extension. `test_drive_loop.py:1989` (`GUARDS`) also holds it without an extension. The ticket's "no other test names it" holds.
3. Open questions: none.
4. Invariants: the three listed fit.
5. Contracts: `plugin.script_cmd`, the model JSON, and the `ModelCase` shape match design M7 and ENG-264/266.
6. Size: LOC 70 is well under the limit.
8. Decisions: the body agrees with the design.
9. On merge: `none`.
10. Risk: `standard` is right. `criticalPaths` has no entry for these files and no strong-model trigger applies.
11. Docs: the stale-name sites are `commands/manage.md:253`, `scripts/drive-loop.sh:133`, `scripts/usage-cap.py:22`, and the `agent-foreground-guard` header (`.sh` today, `.py` after ENG-271). All are in Scope. `drive-loop.sh:29` names the guard without an extension.
12. Input validation: the only input is a one-field hook payload, so the rule does not apply.
13. Correct as written: the guard's behavior the ticket quotes (the eight agents, the `code-factory:` prefix, usage before context, `.cap` marker, fail-open) matches the `.sh`. It is a Feature, so changing the call lines and comments is fine.
14. Throwaway work: none. ENG-309 depends on this ticket.
15. Unverified assumptions: the Claude Code hook behavior is listed.
16. Not applicable (`standard` risk).
17. No exception clauses added.

## Notes (non-blocking)

- The fail-open wording "any exit or output other than an `over` result" is looser than the `.sh`.
  - The `.sh` denies on usage only when `usage-cap.py` exits 1 and prints `over …`.
  - It denies on context only when `pass-context` exits non-zero and prints `over …`. Exit 0 with `over` output is allowed.
  - "The port keeps every quirk" and the model passing against the live `.sh` cover this. The implementer should add model inputs for exit 0 with `over` output.
- Sibling-overlap warnings, with ENG-269, 270, 289, 290, 293, 307 and others, come from shared comment-only hunks in `commands/manage.md`, `commands/upgrade.md` and `drive-loop.sh`. The shared `session_hooks` list line in `test_drive_loop.py` can also conflict. The hunks are disjoint and mechanical (the upgrade.md edit is conditional), so the rebase agent can resolve them. No `Depends on` change is needed.
- ENG-290 (agent-phase) will edit the same `session_hooks` list line. Whichever merges second rebases onto it.

## Verdict

verdict: READY
