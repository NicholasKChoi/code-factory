# ENG-108 spec-gate report 4

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-108-checks-evidence-always-waits.md (after Re-spec 1)
Base: origin/main 5a7c99b (fetched). Scratch checkout `spec-ENG-108` at origin/main was used to run the existing tests.
ticket-lint: no errors, no warnings (exit 0).

## Verdict

NEEDS_SPEC

Both gaps from spec-gate-2 are fixed: Risk is now `high`, and AC5 now keeps the `#<pr> babysit: GREEN at <head>` header line. One gap is left.

## Gaps

1. **Acceptance criteria, AC6 (second half)**
   - What is missing: "`merge.sh` accepts exactly the classes the manager's decline list names" asks for a code removal (`no-green` out of `scripts/merge.sh` `CLASSES` and out of its header list). It can only be checked by reading the code against manage.md. Item 2 requires a removal to be proven by a test. CLAUDE.md also forbids a test that reads manage.md wording, so no test can ever check this criterion as written.
   - Why an implementer would guess: no test fails if `no-green` stays in `CLASSES`, or if a nearby class is dropped by mistake. Review would then have to diff the two lists by hand on a `high` ticket.
   - Proposed fix: replace that half with "`merge.sh decline <project-dir> <pr> no-green` exits 2 with `unknown class` on stderr and prints nothing on stdout. A usage row in `tests/acceptance/test_merge.py` checks this. The row fails at the base, where the class is accepted and exit is 0. Every other class the manager's list names is still accepted (existing decline tests)." Keep the doc half of AC6 ("No doc under ... says `babysit: false` stops ...") as it is. It is a doc-wording search, which is allowed.

## Checks that passed

- Grounded scope: every file, test name, and quoted phrase exists at origin/main and matches:
  - checks-evidence.sh: the babysit argument, the exit-3 branch, and header line 16;
  - manage.md: lines 1053-1064 (call line, "runs `ci-wait.sh` only when `babysit` is true", the exit list, "With `babysit` false the pass watches no CI"), line 1419 `no-green`, and line 1450 "never watches CI on its own";
  - init.md line 77, templates/REPO.md lines 60-61, docs/guide.md line 240;
  - merge.sh line 27 (header) and line 35 (`CLASSES`).
- A doc grep for `babysit false`, `watch CI on`, `entirely to humans`, and `never watches CI` over the repo finds only the places Scope names. agents/ and pipelines/ have no statement of the old rule. commands/upgrade.md mentions checks-evidence.sh only for its allow rule, which stays unaffected.
- Test dependencies: only tests/acceptance/test_checks_evidence.py depends on the argument shape or exit 3, and Scope covers it by rule. No test names `no-green`.
- Hotspots (item 16), each with a test that fails when the logic breaks:
  - qualify only on a ci-wait.sh exit 0, or on a GREEN at current head == recorded head: AC1 and AC2. The AC1 regression test fails at the base with exit 3.
  - the pin and declined lines: AC3.
  - a stale caller that still passes `<babysit>` fails closed with exit 2 and no gh call: AC4. With the new usage, `true`/`false` in the bound slot fails the bound check. manage.md treats every non-zero exit as "does not qualify".
  - the bound and no leftover process: AC7. test_7 detects both. `gh` sleeps 30 s while the test asserts under 15 s, so it fails if the bound is not applied or if a child holds the pipes.
  - remaining hotspot: the merge.sh class removal (gap 1).
- Ran `python3 -m unittest test_checks_evidence test_merge` in the scratch checkout at the base: 21 tests, OK.
- Decision Q115 is reflected in the body. There are no open questions, and the ticket has no milestone design decision. Invariants named: "Merging stays gated" and "Rules agree across agents". No migration is needed (the field keeps its name and type). The allow rule is unaffected. Unverified assumptions `none` is correct: `gh` is already faked and ci-wait.sh is unchanged.
- On merge has one correctly formed item. Size is about 30 LOC of script. No diagram is needed. No overlap with open tickets (ENG-105, ENG-109, ENG-110).

## Notes (non-blocking)

- AC4 "old five-plus argument shape" would read more clearly as "a call with five arguments whose fifth is `true` or `false`, or with six arguments". The parenthetical already says what is meant.
- manage.md line 1450 also says "PRs stay `in_review` until a human acts", which becomes untrue once the open-PR pass merges with `babysit` false. Scope's "reword so it states ..." covers the intro. The implementer should drop that clause too.
- Carried from gate 2: an old run log may hold a `not auto-merged: no-green` line. `merge.sh decline` reads the class as `\S*` without checking it against `CLASSES`, so the repeat rule still logs the next decline.
