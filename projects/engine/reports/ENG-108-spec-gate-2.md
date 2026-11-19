# ENG-108 spec-gate report 2

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-108-checks-evidence-always-waits.md
Base: origin/main (fetched). Read from the base only; no scratch checkout made.
ticket-lint: no errors, no warnings (exit 0).

## Verdict

NEEDS_SPEC

## Gaps

1. **Risk** - `standard` is understated; it should be `high`.
   - What is wrong: the ticket changes the `checks-evidence.sh` argument list and exit set, which `commands/manage.md` (open-PR pass step 3, decline classes) and `scripts/merge.sh` `CLASSES` depend on. That hits the strongModelTriggers item "changes an existing public schema, API, or cross-component contract that current callers depend on". No design doc specifies the new contract, so the exception does not apply. The ticket's own CHANGELOG scope calls it "the contract change".
   - Why it matters: the change also decides when an unattended pass merges a PR. With this repo's `maxMergeRisk: high` and `admin: true`, a merge is an action a revert does not undo. It sits next to "Merging stays gated", and past tickets that changed the Auto-merge decision (ENG-049, ENG-054, ENG-056) were rated `high`.
   - Proposed fix: set `Risk: high`. Item 16 then applies, but the criteria already have a test for each hotspot (below), so this is only a relabel:
     - qualify only on a `ci-wait.sh` exit 0, or on a GREEN at a current head equal to the recorded head: AC1 and AC2;
     - the pin is the judged head, and a declined line never matches it: AC3;
     - a call with the old shape, such as a stale prompt that still passes `<babysit>`, must fail closed with exit 2 and make no gh call. It must not read `true`/`false` as the bound: AC4;
     - the bound and no leftover process: `test_7`, kept by AC7.

2. **Acceptance criteria, AC5** - The criterion "with no mention of `babysit`" forbids something Scope keeps.
   - What is wrong: Scope keeps the logged-GREEN shortcut, and the header has to state the run-log line it accepts, `#<pr> babysit: GREEN at <head>`. That line contains the word `babysit`. The qualified output line also says `(logged babysit GREEN)`.
   - Why an implementer would guess: they must either drop the log-line format from the header, which breaks the header contract the Scripts review checklist reads, or break the criterion.
   - Proposed fix: "The script header lists the arguments and the exit codes it can produce. It names no `babysit` argument and no exit 3. It still states the `#<pr> babysit: GREEN at <head>` run-log line it accepts."

## Checks that passed

- Grounded scope: every file and quoted phrase exists at origin/main and matches:
  - `checks-evidence.sh`: the `$babysit == false` branch and the header `Exit 3`;
  - manage.md lines 1053-1064: "runs `ci-wait.sh` only when `babysit` is true", and "With `babysit` false the pass watches no CI";
  - manage.md line 1419: the `no-green` class;
  - manage.md line 1450: "never watches CI on its own";
  - init.md line 77: "watch CI on the PRs it opens";
  - templates/REPO.md line 61;
  - docs/guide.md line 240;
  - `merge.sh` `CLASSES` and its header list at line 27;
  - the test names `test_decisions`, `test_7_*`, `test_8_*`, the usage cases, and `test_header_lists_arguments_and_exit_codes`.
- Test dependencies: the only tests that depend on the argument shape or exit 3 are in `tests/acceptance/test_checks_evidence.py`, and Scope covers them by rule. No test under `tests/` names `no-green` (test_merge uses `flaky` as its unknown class).
- Decision Q115 option B is recorded in reports/run-20261118-2055.md, and the options are in reports/ENG-104-ticket-1.md. The body agrees with it. There are no open questions.
- No migration is needed, since the `babysit` field keeps its name and type. The `allow.sh` rule `checks-evidence.sh *` is unaffected. Unverified assumptions `none` is fine: `gh pr checks` is already faked and `ci-wait.sh` is unchanged.
- No overlap with open tickets in TASK-GRAPH.md. The ticket is under 400 LOC, has no dependencies, needs no diagram, and On merge `none` is correctly formed.

## Notes (non-blocking)

- A `run-*.md` log from before this change can still hold a `not auto-merged: no-green` decline line. `merge.sh decline` reads the class as `\S*` without checking it against `CLASSES`, so the repeat rule still works: the next class differs, so the decline is logged. No action needed. The implementer could say so in the CHANGELOG entry.
- This repo's state `$FACTORY_DIR/REPO.md` `babysit` comment says "false leaves CI on open PRs entirely to humans", and it goes stale too. The template fix does not reach existing state dirs. Consider an On merge item that updates this repo's REPO.md comment to the new template wording. It is a comment only, so no migration is needed.
- Batch gate step 5 with `babysit` false has no `ci-wait.sh` call, so a fresh PR still cannot meet the `requireChecks` condition in the batch that opened it. It qualifies in a later open-PR pass, which this ticket fixes. That fits Q115 option B, which names only the open-PR checks step, and it is out of scope here. If the owner wants a merge in the same pass, that needs a separate ticket.
- AC6's "merge.sh accepts exactly the classes the manager's decline list names" can only be confirmed by review, because CLAUDE.md forbids tests that read manage.md wording. That is acceptable. Optionally, add a `merge.sh decline ... no-green` exits-2 row to test_merge's usage cases.
