# ENG-305 ticket 7 (re-spec 2)

- Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-305-port-question-bot.md`
- Mode: re-spec from `ENG-305-review-6.md` (NEEDS_SPEC). Base `origin/main` `c4a1099`; branch `eng-305-port-question-bot` tip `fe0d2a9`, read in its task checkout.

## Summary

ENG-305, "Port question-bot.sh to question-bot.py, with its model and the systemd unit rewrite". Component scripts, M7, risk high. LOC estimate goes from 380 to 410. It stays one ticket because it is one state machine. Depends on ENG-264, ENG-266, and ENG-268 (unchanged).

**Finding 1 (in-unit start).** I kept the design row. M7 line 217 says the rewrite runs "at every mode start", so a start inside the unit (`INVOCATION_ID` set) now rewrites a stale unit and runs `daemon-reload`.
- Why it matters: `bot/run.py` starts drive loops without `env=`, so every bot-driven pass runs inside the unit.
- Why it is safe: the rewrite restarts nothing, so the `.sh` rule "a unit start must not restart itself" still holds. `service()` and `start`'s `unit` test stay as they are.
- The in-unit mismatch exit 1 keeps its "systemctl --user restart" message. That restart now runs the `.py`.
- Inside the unit, an unreachable manager takes the same exit-4 `normal-shell:` path as outside.
- This follows the design, so there is no `[owner]` gap.

**Finding 2 (model).** Scope 1 adds a bare `start` input (no argument) to the model. The empty-registry state's bare `start` is a transition: exit 1, the no-boards line on stderr, nothing on stdout. Every other state gets a transition or an `impossible` entry for it. Criterion 2 names the break that must fail.

**Review notes folded in** (each one changes scope):
- **Path match (note 2):** "this plugin's `question-bot.sh`" is now matched by resolved path (`os.path.realpath` of the token's directory against the plugin's `scripts/`). A symlinked plugin root is rewritten; a foreign path is still left alone.
- **PATH (note 1):** the shared unit writer takes `PATH` as an input. `install-service` passes the invoking shell's PATH. The rewrite keeps the stale unit's `Environment="PATH=..."` value. This matters more now that bot-started loops trigger the rewrite.
- **Failed reload (note 3):** when `daemon-reload` fails after the rewrite, the old unit bytes are put back and `start` exits 1, so the next start retries.
- **Missing venv python (note 4):** the wrapper treats a launch error as exit 127 (missing) or 126 (not executable). It logs the restart line and keeps looping, as the `.sh` did.
- **Lost lock (note 6):** the model's lost-lock `to` predicate now reads `bot.pid` and `bot.signature` and requires the winner's values.
- **Wrapper kill test (note 5):** criterion 7's test must assert the wrapper is gone before it checks `status`.

**Review notes not folded:**
- Note 7 (`start --bogus` stderr): the `.sh` stderr there came from `realpath`'s option error, which is not a contract. Exit 1 holds and the model does not pin it.
- Note 8: the three `[follow-up ENG-305]` quirks go to BACKLOG.md through the manager.

**Criteria.** Criteria 2, 4, 7, and 8 are re-tagged `(respec 2)`. Three new `(respec 2)` criteria cover the symlinked path, the kept PATH, and the failed reload. One new Unverified assumption: a `daemon-reload` from inside the unit reaches the user manager and restarts nothing.

**Branch work that stands:** the model, the port, the callers, and the tests. The branch test `test_a_start_inside_the_unit_does_not_rewrite` and the unit-test module docstring assert behavior this re-spec reverses. Scope's test rule says they get the new expected value.

## Diagrams

The read/act/record flowchart is updated:
- the start node now covers starts outside and inside the unit;
- the unit check matches by resolved path;
- the rewrite keeps the old PATH;
- a failed reload has its own exit.

## Open questions

none

## Overlap

There are 102 `sibling-overlap` warnings against other M7 ports (ENG-269 to ENG-312) and one `loc` warning:
- **Overlaps:** they name shared prompt, doc, and test files (`commands/upgrade.md`, `docs/guide.md`, `references/manage/*.md`, `tests/acceptance/test_allow_coverage.py`, and so on). Each port edits only its own script's call lines there. These are line-level edits the rebase agent resolves, and they were present before this re-spec. This re-spec adds no file to Scope.
- **LOC 410:** the estimate says why it stays one unit (one state machine).

No other ticket deletes or replaces the code this ticket changes.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>` printed no errors. It printed only the warnings explained above. Spec-gate runs the item self-check for this high-risk ticket.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-305-port-question-bot.md
risk: high
questions: 0
