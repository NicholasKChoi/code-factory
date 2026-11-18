# ENG-082 implementer report 4

Ticket ENG-082, branch eng-082-graph-rework-guard, tip 75c99dcafa29bbd1c39c7151e9fab02f3bba2269
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-082-graph-rework-guard
Status: needs_review

## Files
- scripts/graph.sh: `history_state` awk (fence-aware) and the `set ... status=rework` guard; usage header states the refusal.
- commands/manage.md: Rework in place step 2 states graph.sh refuses rework until the section exists; babysit ESCALATE sentence now `## Rework N`; re-spec route `set rework` sentence notes it works because the ticket ends in `## Re-spec N`.
- tests/acceptance/test_graph.py: table test over 15 ticket shapes, missing ticket cell/file test, other-sets-unchanged test.
- CHANGELOG.md: one Unreleased entry.

Other bare `## Rework` hits in agents/ (implementer, retro, docs, ticket) read sections; none appends one.

## Tests
- test_graph.py: 13 pass. Full acceptance 370 pass. bot unit 74 pass (21 skipped, discord.py absent).
- Invariants encoded: last numbered history section decides; unticked (indented ok) box needed for Rework; Re-spec passes; fenced headings/boxes ignored (incl. other fence marker inside a fence); bare `## Rework` ignored; box under a later non-history h2 not counted; refusal exits non-zero, names id, graph unchanged; no ticket cell / no file refused with distinct messages.
- Existing graph tests: none set rework; none edited.

## Mutation checks (graph.sh, each undone; git status clean afterward)
- drop `fence { next }`: 4 fence rows fail.
- accept `ticked`: "every box ticked", "unticked earlier then ticked later", fence rows fail.
- drop `respec` acceptance: "re-spec after ticked rework" fails.
- `else inside = inside`: "unticked box under a later non-history section" fails.
- bare-heading regex: "bare Rework heading" fails.
- kind not reset on new Rework heading: "unticked earlier then ticked later" fails.
- remove empty-ticket check: refused-without-ticket T-1 fails (message assertion); first version survived, so message assertions were added.
- remove file-exists check: T-2 fails.
- drop indentation in box regex: "indented unticked item" fails.
- fence closes on any marker: "other fence marker inside a fence" fails (row added after this mutation survived).
- want forced wrong: all refusal rows fail.
- "set of other columns / other statuses" test: not mutation-checked beyond passing; it asserts behavior that is unguarded (guard only triggers on status=rework).

## Lint/build
bash -n, py_compile, shellcheck -S warning clean on changed files (ran directly; run.sh lint string not run verbatim). No codegen/build.

## Doc claims
- graph.sh header: "set refuses status=rework unless the row's ticket ... ends in a "## Rework N" section with an unticked "- [ ]" item, or in a "## Re-spec N" section; headings and boxes inside code fences do not count." True per `history_state`.
- manage.md: "`graph.sh` refuses it until step 1's Rework section, with an unticked Required-fixes item, is appended" true per guard.

## Notes
- Guard uses the last `status=` arg; a `ticket=` set in the same call is ignored (row's existing cell used).
- A non-history h2 after the last history section does not end it, but boxes under it are not counted.
- Not a Bug ticket; no regression scratch.

Unverified assumptions added: none. Out-of-scope findings: none.
